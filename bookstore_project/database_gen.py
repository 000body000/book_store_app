import sqlite3
import pandas as pd

def generate_db(db_name, df_dict):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # DDL запросы создания таблиц
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Books (
            ISBN TEXT PRIMARY KEY,
            Book_Title TEXT,
            Book_Author TEXT,
            Year_Of_Publication INTEGER,
            Publisher TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            User_ID INTEGER PRIMARY KEY,
            Location TEXT,
            Age INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Ratings (
            User_ID INTEGER,
            ISBN TEXT,
            Book_Rating INTEGER,
            FOREIGN KEY(User_ID) REFERENCES Users(User_ID),
            FOREIGN KEY(ISBN) REFERENCES Books(ISBN)
        )
    ''')
    
    conn.commit()
    
    # Заполнение данными (Seeding)
    
    # 1. Books
    if 'books' in df_dict:
        books = df_dict['books'].copy()
        books.columns = ['ISBN', 'Book_Title', 'Book_Author', 'Year_Of_Publication', 'Publisher']
        books.drop_duplicates(subset=['ISBN'], keep='first', inplace=True)
        books.to_sql('Books', conn, if_exists='replace', index=False)
        
    # 2. Users
    if 'users' in df_dict:
        users = df_dict['users'].copy()
        users.columns = ['User_ID', 'Location', 'Age']
        users.drop_duplicates(subset=['User_ID'], keep='first', inplace=True)
        users.to_sql('Users', conn, if_exists='replace', index=False)
        
    # 3. Ratings
    if 'ratings' in df_dict:
        ratings = df_dict['ratings'].copy()
        ratings.columns = ['User_ID', 'ISBN', 'Book_Rating']
        ratings.to_sql('Ratings', conn, if_exists='replace', index=False)
        
    conn.close()
