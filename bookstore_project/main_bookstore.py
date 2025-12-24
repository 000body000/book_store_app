import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import os # Добавляем для проверки существования файла БД
from database_gen import generate_db
from apriori_algo import run_apriori_analysis, plot_graph, plot_scatter, plot_top_rules_bar

# Глобальные переменные
df_dict = {}
global_rules = pd.DataFrame()


def load_csv(name):
    """ Обработчик загрузки CSV файлов. """
    file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            # Использование UTF-8 и on_bad_lines='skip' для надежной обработки данных
            df = pd.read_csv(file_path, sep=';', encoding='utf-8', on_bad_lines='skip')
            
            if df.empty:
                messagebox.showwarning("Внимание", f"Файл {name} пуст или не содержит данных.")
                return

            df_dict[name] = df
            messagebox.showinfo("Успех", f"Файл {name} успешно загружен! Строк: {len(df)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось прочитать файл: {e}")


def start_generation():
    """ Запуск генерации БД. Проверяет наличие всех трех файлов. """
    required_keys = ['books', 'users', 'ratings']
    if len(df_dict) < 3 or not all(key in df_dict for key in required_keys):
        messagebox.showwarning("Внимание", "Загрузите все 3 файла перед генерацией!")
        return
    try:
        generate_db("BookStore.db", df_dict)
        messagebox.showinfo("Готово", "База данных успешно создана и наполнена.")
    except Exception as e:
        messagebox.showerror("Ошибка БД", f"Не удалось сгенерировать базу данных: {e}")


def run_analysis(supp, conf, text_widget):
    """ Обертка для запуска алгоритма Apriori и сохранения правил. """
    global global_rules
    text_widget.delete(1.0, tk.END)
    
    if not os.path.exists('BookStore.db'):
        text_widget.insert(tk.END, "Ошибка: Файл 'BookStore.db' не найден. Сначала сгенерируйте БД.")
        return

    try:
        supp_val = float(supp)
        conf_val = float(conf)
        text_widget.insert(tk.END, "Запуск анализа данных...\n")
        
        rules, msg = run_apriori_analysis("BookStore.db", supp_val, conf_val)
        global_rules = rules # Сохраняем правила для визуализации

        text_widget.insert(tk.END, msg + "\n\n")
        if not rules.empty:
            # Форматирование вывода
            rules_to_display = rules[['antecedents', 'consequents', 'support', 'confidence', 'lift']].copy()
            rules_to_display['support'] = rules_to_display['support'].round(4)
            rules_to_display['confidence'] = rules_to_display['confidence'].round(4)
            rules_to_display['lift'] = rules_to_display['lift'].round(4)
            
            text_widget.insert(tk.END, rules_to_display.to_string())
        
    except ValueError:
        messagebox.showerror("Ошибка", "Параметры должны быть числами!")
    except Exception as e:
        messagebox.showerror("Ошибка анализа", f"Неизвестная ошибка при анализе: {e}")


def setup_GUI(root):
    """ Функция инициализации графического интерфейса. """
    
    tab_control = ttk.Notebook(root)
    tab1 = ttk.Frame(tab_control)
    tab2 = ttk.Frame(tab_control)
    tab_control.add(tab1, text='Инициализация БД')
    tab_control.add(tab2, text='Интеллектуальный анализ')
    tab_control.pack(expand=1, fill='both')

    # --- Наполнение Вкладки 1 (Инициализация) ---
    lbl_frame_load = tk.LabelFrame(tab1, text="Загрузка данных (CSV)")
    lbl_frame_load.pack(fill="x", padx=10, pady=5)

    # Три кнопки загрузки, каждая с уникальным ключом
    btn_books = tk.Button(lbl_frame_load, text="Загрузить BX-Books.csv", 
                          command=lambda: load_csv('books'))
    btn_books.pack(side="left", padx=10, pady=10)
    
    btn_users = tk.Button(lbl_frame_load, text="Загрузить BX-Users.csv", 
                          command=lambda: load_csv('users'))
    btn_users.pack(side="left", padx=10, pady=10)
    
    btn_ratings = tk.Button(lbl_frame_load, text="Загрузить BX-Book-Ratings.csv", 
                            command=lambda: load_csv('ratings'))
    btn_ratings.pack(side="left", padx=10, pady=10)

    btn_generate = tk.Button(tab1, text="Сгенерировать БД SQLite", 
                             bg="#d9d9d9", command=start_generation)
    btn_generate.pack(pady=20)

    log_text = tk.Text(tab1, height=10) 
    log_text.pack(fill="both", padx=10, pady=10)

    # --- Наполнение Вкладки 2 (Анализ) ---
    lbl_frame_params = tk.LabelFrame(tab2, text="Параметры алгоритма Apriori")
    lbl_frame_params.pack(fill="x", padx=10, pady=5)

    tk.Label(lbl_frame_params, text="Min Support:").pack(side="left", padx=5)
    ent_supp = tk.Entry(lbl_frame_params, width=10)
    ent_supp.insert(0, "0.02") 
    ent_supp.pack(side="left", padx=5)

    tk.Label(lbl_frame_params, text="Min Confidence:").pack(side="left", padx=5)
    ent_conf = tk.Entry(lbl_frame_params, width=10)
    ent_conf.insert(0, "0.3")
    ent_conf.pack(side="left", padx=5)

    btn_run = tk.Button(tab2, text="Запуск анализа", 
                        command=lambda: run_analysis(ent_supp.get(), ent_conf.get(), result_text))
    btn_run.pack(pady=10)

    result_text = tk.Text(tab2, height=18)
    result_text.pack(fill="both", padx=10)

    # Кнопки графиков: передача global_rules
    btn_frame_graph = tk.Frame(tab2)
    btn_frame_graph.pack(fill="x", padx=10, pady=10)
    
    tk.Button(btn_frame_graph, text="Граф связей", 
              command=lambda: plot_graph(global_rules)).pack(side="left", padx=5)
              
    tk.Button(btn_frame_graph, text="Scatter Plot", 
              command=lambda: plot_scatter(global_rules)).pack(side="left", padx=5)
              
    tk.Button(btn_frame_graph, text="Топ-10 Lift", 
              command=lambda: plot_top_rules_bar(global_rules)).pack(side="left", padx=5)


if __name__ == "__main__":
    import os
    if os.name == 'nt':
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass
            
    root = tk.Tk()
    root.title("BookStore Recommender System")
    root.geometry("1100x700")
    setup_GUI(root)
    root.mainloop()
