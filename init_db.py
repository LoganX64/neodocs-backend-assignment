# tests(
#   test_id TEXT PRIMARY KEY,
#   patient_id TEXT NOT NULL,
#   clinic_id TEXT NOT NULL,
#   test_type TEXT NOT NULL,
#   result TEXT NOT NULL,
#   created_at TEXT NOT NULL
# )

import sqlite3
import os
import sys

def get_db_path():
    db_path = os.environ.get('DB_PATH')
    if not db_path:
        print("Error: DB_PATH environment variable is not set.")
        sys.exit(1) 
    return db_path

def init_db():
    db_path = get_db_path()
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tests (
                test_id TEXT PRIMARY KEY,
                patient_id TEXT NOT NULL,
                clinic_id TEXT NOT NULL,
                test_type TEXT NOT NULL,
                result TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        ''')

        conn.commit()
        print("Database initialized successfully.")
    except Exception as e:
        if conn:  
            conn.rollback()
        print(f"An error occurred while initializing the database: {e}")
    finally:
        if conn:  
            conn.close()
if __name__ == "__main__":
    init_db()
