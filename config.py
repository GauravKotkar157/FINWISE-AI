import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'finai-secret-key-mit-aoe-group19-2026')
    
    # Database configuration: defaults to SQLite for zero-config local run
    # To switch to MySQL (as documented in the Report):
    # Set DB_TYPE = 'mysql' and configure MySQL credentials below
    DB_TYPE = os.environ.get('DB_TYPE', 'sqlite')  # 'sqlite' or 'mysql'
    
    # SQLite settings
    SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finance_advisor.db')
    
    # MySQL settings (used if DB_TYPE == 'mysql')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'finance_advisor')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))

    CURRENCY_SYMBOL = "₹"
