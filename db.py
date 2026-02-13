import sqlite3
from datetime import datetime, timezone
from config import Config

def get_db_connection():
    config = Config()
    if not config.DB_PATH:
        raise ValueError("DB_PATH environment variable is not set.")
    return sqlite3.connect(config.DB_PATH, timeout=5)

def insert_test(data: dict):
   """
   insert a new test record.
   Returns:
        ("success", None) if the insertion is successful.
        (duplicate, None) 
        ("error", error_message) if there is an error during insertion.
   """
   conn =None

   try:
       conn = get_db_connection()
       cursor = conn.cursor()
       cursor.execute("BEGIN")
       cursor.execute("""
                        INSERT INTO tests (test_id, patient_id, clinic_id, test_type, result, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)""",(
                         data["test_id"], 
                         data["patient_id"], 
                         data["clinic_id"], 
                         data["test_type"], 
                         data["result"], 
                         datetime.now(timezone.utc).isoformat()))
       conn.commit()
       return ("success", None)
   except sqlite3.IntegrityError as e:
        # duplicate primary key error
        conn.rollback()
        return ("duplicate", None)
   except Exception as e:
        if conn:
            conn.rollback()
        return ("error", str(e))
   finally:
        if conn:
            conn.close()

def get_test_by_clinic(clinic_id: str):
    """
    Retrieve all test records for a given clinic_id.
    Returns:
       ("success", list_of_tests)
        ("error", error_message)
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT test_id, patient_id, clinic_id, test_type, result, created_at
        FROM tests
        WHERE clinic_id = ?
        """, (clinic_id,))
        rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "test_id": row[0],
                "patient_id": row[1],
                "clinic_id": row[2],
                "test_type": row[3],
                "result": row[4],
                "created_at": row[5]
            })
        return ("success", results)
    except Exception as e:
        return ("error", str(e))
    finally:
        if conn:
            conn.close()