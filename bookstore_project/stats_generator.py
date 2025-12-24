import sqlite3
import pandas as pd

def generate_stats(db_name="BookStore.db"):
    """Извлекает и печатает статистику по очищенным данным."""
    try:
        conn = sqlite3.connect(db_name)
        
        # 1. Запрос на получение очищенных данных (как в apriori_algo.py)
        query = """
        SELECT r.User_ID, b.Book_Title
        FROM Ratings r
        JOIN Books b ON r.ISBN = b.ISBN
        WHERE r.Book_Rating > 0 -- Исключаем оценки 0
        """ 
        df_clean = pd.read_sql(query, conn)
        conn.close()

        if df_clean.empty:
            print("Ошибка: Нет данных после фильтрации (Rating > 0).")
            return

        # 2. Расчет ключевых метрик
        total_rows = len(df_clean)
        unique_users = df_clean['User_ID'].nunique()
        unique_books = df_clean['Book_Title'].nunique()
        
        # 3. Пример структуры данных (первые 5 строк)
        print("\n" + "="*50)
        print("СТАТИСТИЧЕСКАЯ ИНФОРМАЦИЯ О ПОДГОТОВЛЕННОМ ДАТАФРЕЙМЕ")
        print("="*50)
        
        print("\n1. Основные метрики подготовленного датасета:")
        print(f"- Общее количество транзакций (записей): {total_rows}")
        print(f"- Количество уникальных пользователей: {unique_users}")
        print(f"- Количество уникальных книг (продуктов): {unique_books}")
        
        print("\n2. Пример первых 5 строк (Транзакционная структура):")
        print(df_clean.head().to_string(index=False))
        
        print("\n" + "="*50)

    except sqlite3.Error as e:
        print(f"Ошибка SQL: {e}")
    except Exception as e:
        print(f"Общая ошибка: {e}")

if __name__ == "__main__":
    generate_stats()
