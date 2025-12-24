import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from mlxtend.frequent_patterns import apriori, association_rules
from tkinter import messagebox 

# Настройка для корректного отображения кириллицы в Matplotlib
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial']


def run_apriori_analysis(db_name, min_support, min_confidence):
    """
    Основная логика анализа: Загрузка -> Pivot -> Apriori -> Правила.
    """
    try:
        conn = sqlite3.connect(db_name)
        
        # Фильтрация: оставляем только явные покупки/высокие оценки
        query = """
        SELECT r.User_ID, b.Book_Title
        FROM Ratings r
        JOIN Books b ON r.ISBN = b.ISBN
        WHERE r.Book_Rating > 0
        """ 
        
        df = pd.read_sql(query, conn)
        conn.close()

        if df.empty:
            return pd.DataFrame(), "Нет данных (или слишком мало) для анализа после фильтрации."

        # Создание матрицы корзины (One-Hot Encoding)
        basket = (df.groupby(['User_ID', 'Book_Title'])['Book_Title']
                  .count().unstack().reset_index().fillna(0)
                  .set_index('User_ID'))

        def encode_units(x):
            return 1 if x >= 1 else 0
        
        basket_sets = basket.applymap(encode_units)

        # Алгоритм Apriori
        frequent_itemsets = apriori(basket_sets, min_support=min_support, use_colnames=True)

        if frequent_itemsets.empty:
            return pd.DataFrame(), f"Не найдено частых наборов с Support > {min_support}."

        # Генерация правил
        rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=min_confidence)
        
        rules = rules.sort_values('lift', ascending=False)

        return rules, f"Найдено {len(rules)} правил, удовлетворяющих заданным метрикам."
        
    except sqlite3.Error as e:
        return pd.DataFrame(), f"Ошибка SQL: {e}"
    except Exception as e:
        return pd.DataFrame(), f"Ошибка анализа данных: {e}"


def plot_scatter(rules):
    """Строит улучшенный Scatter Plot (Поддержка vs Достоверность) с акцентом на Lift."""
    if rules.empty:
        messagebox.showwarning("Визуализация", "Сначала запустите анализ, чтобы получить правила.")
        return
    
    rules_copy = rules.copy() 
    # Создание строкового представления правила для аннотаций
    rules_copy['rule'] = rules_copy.apply(
        lambda row: f"{', '.join(list(row['antecedents']))} -> {', '.join(list(row['consequents']))}", 
        axis=1
    )
    
    plt.figure(figsize=(12, 8))
    
    sns.scatterplot(x="support", y="confidence", 
                              hue="lift", 
                              size="lift", 
                              data=rules_copy, 
                              palette="viridis",
                              alpha=0.7,
                              sizes=(50, 500))

    # Добавление линии, где Lift = 1
    # Расчет гипотетической линии Lift=1 (Confidence = 1 / Support)
    if rules_copy['support'].max() > 0:
        plt.plot(rules_copy['support'], rules_copy['support'].apply(lambda s: 1/s), 
                 color='red', linestyle=':', alpha=0.6, label='Lift = 1')
    
    plt.title('Диаграмма рассеяния: Поддержка vs Достоверность')
    plt.xlabel('Поддержка (Support)')
    plt.ylabel('Достоверность (Confidence)')
    
    # Аннотация самого сильного правила
    if not rules_copy.empty:
        strongest_rule = rules_copy.loc[rules_copy['lift'].idxmax()]
        plt.annotate(
            f"MAX LIFT: {strongest_rule['lift']:.2f}\n{strongest_rule['rule']}",
            (strongest_rule['support'], strongest_rule['confidence']),
            textcoords="offset points", 
            xytext=(15, -45),
            ha='center', 
            bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.5), # Фон для читаемости
            arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color='black')
        )
    
    plt.legend(bbox_to_anchor=(1.05, 1), loc=2, borderaxespad=0., title="Lift", fontsize='small')

    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout(rect=(0, 0, 0.85, 1))
    plt.show() 
    
    # 


def plot_graph(rules):
    """Строит граф связей NetworkX для топ-15 правил с улучшенной читаемостью."""
    if rules.empty:
        messagebox.showwarning("Визуализация", "Сначала запустите анализ, чтобы получить правила.")
        return

    # Уменьшаем до топ-15, чтобы улучшить читаемость
    rules_top = rules.sort_values('lift', ascending=False).head(15).copy()

    G = nx.DiGraph()
    for index, row in rules_top.iterrows():
        ante = ', '.join(list(row['antecedents']))
        cons = ', '.join(list(row['consequents']))
        lift = row['lift']
        # Используем confidence для цвета, lift для толщины
        G.add_edge(ante, cons, weight=lift, confidence=row['confidence'])

    # Увеличение размера полотна для лучшего распределения
    plt.figure(figsize=(14, 12)) 
    # Увеличение k и итераций для большего расстояния между узлами
    pos = nx.spring_layout(G, k=0.5, iterations=50) 

    # Получение весов для установки толщины линий
    weights = [G[u][v]['weight'] * 0.4 for u, v in G.edges()] 
    
    nx.draw_networkx(
        G, pos, 
        edge_color='gray', 
        width=weights, 
        node_size=2500, # Уменьшение размера узлов
        node_color='#B0E0E6', 
        font_size=8,
        font_weight='bold',
        with_labels=True,
        alpha=0.8,
        arrows=True,
        arrowsize=15
    )
    plt.title('Граф ассоциативных правил (Топ-15 по Lift)', fontsize=14)
    plt.axis('off')
    plt.show()


def plot_top_rules_bar(rules):
    """Строит горизонтальную гистограмму для топ-10 правил по Lift."""
    if rules.empty:
        messagebox.showwarning("Визуализация", "Сначала запустите анализ, чтобы получить правила.")
        return

    rules_top10 = rules.sort_values('lift', ascending=False).head(10).copy()
    
    # Создание строкового представления правила
    rules_top10['rule'] = rules_top10.apply(
        lambda row: f"{', '.join(list(row['antecedents']))} -> {', '.join(list(row['consequents']))}", 
        axis=1
    )
    
    plt.figure(figsize=(10, 8))
    # Построение гистограммы по метрике Lift
    sns.barplot(x='lift', y='rule', data=rules_top10, palette='RdYlBu')
    
    plt.title('Топ-10 ассоциативных правил по метрике Lift', fontsize=14)
    plt.xlabel('Lift')
    plt.ylabel('Правило')
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.show()
    
    #
