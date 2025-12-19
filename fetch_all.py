import psycopg2
from psycopg2 import Error
from config import db_password
from tkinter import messagebox

def fetch_all(query, params=None):
    """Run a SELECT query and return all rows"""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password,
            host="localhost",
            port="5432"
        )
        cur = conn.cursor()
        cur.execute(query, params or ())
        rows = cur.fetchall()
        cur.close()
        return rows

    except Error as e:
        messagebox.showerror("Query Error", f"Database query failed:\n{e}")
        return []
    
    finally:
        if conn:
            conn.close()           
            
            conn = psycopg2.connect(dbname="studentdb", user="postgres", password=db_password, host="localhost", port="5432")
            cur = conn.cursor()
            cur.execute("SELECT username, password FROM users WHERE username=%s", ("admin",))
            print(cur.fetchone())
            cur.close()
            conn.close()