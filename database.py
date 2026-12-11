import sqlite3
import os
from config import Config

def get_connection():
    """
    Returns a database connection based on Config.DB_TYPE.
    Defaults to SQLite for seamless portability.
    """
    if Config.DB_TYPE == 'mysql':
        try:
            import pymysql
            conn = pymysql.connect(
                host=Config.MYSQL_HOST,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DB,
                port=Config.MYSQL_PORT,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
            return conn
        except Exception as e:
            print(f"[Database Warning] MySQL connection failed ({e}). Falling back to SQLite.")

    # SQLite Connection
    conn = sqlite3.connect(Config.SQLITE_PATH)
    conn.row_factory = sqlite3.Row  # Enables access by column name
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def execute_query(query, params=(), fetchone=False, fetchall=False, commit=False):
    """
    Unified query runner that handles both SQLite and MySQL differences.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        if commit:
            conn.commit()
            last_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return last_id
        
        if fetchone:
            row = cursor.fetchone()
            res = dict(row) if row else None
            cursor.close()
            conn.close()
            return res
        
        if fetchall:
            rows = cursor.fetchall()
            res = [dict(r) for r in rows]
            cursor.close()
            conn.close()
            return res
        
        cursor.close()
        conn.close()
        return None
    except Exception as e:
        conn.close()
        raise e

def init_db():
    """
    Initializes tables from schema.sql and seeds default categories.
    """
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn = get_connection()
    cursor = conn.cursor()
    # SQLite supports executescript
    cursor.executescript(schema_sql)
    conn.commit()
    conn.close()

    # Seed initial categories if not already present
    seed_default_categories()

def seed_default_categories():
    """
    Seeds initial categories with explicit flexibility weights w_j for the AI Engine.
    """
    existing = execute_query("SELECT COUNT(*) as count FROM categories", fetchone=True)
    if existing and existing['count'] > 0:
        return

    categories = [
        # Income Categories
        ("Salary", "Income", 0.00),
        ("Freelance", "Income", 0.00),
        ("Investments", "Income", 0.00),
        ("Allowance", "Income", 0.00),
        ("Side Business", "Income", 0.00),
        
        # Expense Categories (with flexibility weights w_j from 0.0 to 1.0)
        # Low weight = Non-negotiable / Committed essentials (Rent, Utilities, Medical)
        # High weight = Highly flexible / Discretionary (Dining, Entertainment, Shopping)
        ("Rent & Housing", "Expense", 0.05),
        ("Utilities & Bills", "Expense", 0.10),
        ("Groceries & Essentials", "Expense", 0.20),
        ("Healthcare & Medical", "Expense", 0.10),
        ("Transportation", "Expense", 0.35),
        ("Education & Courses", "Expense", 0.25),
        ("Dining & Food Delivery", "Expense", 0.85),
        ("Entertainment & Streaming", "Expense", 0.90),
        ("Shopping & Lifestyle", "Expense", 0.80),
        ("Travel & Leisure", "Expense", 0.75),
        ("Miscellaneous", "Expense", 0.50)
    ]

    for name, cat_type, weight in categories:
        execute_query(
            "INSERT INTO categories (category_name, category_type, flexibility_weight) VALUES (?, ?, ?)",
            (name, cat_type, weight),
            commit=True
        )
