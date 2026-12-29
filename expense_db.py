from contextlib import closing
import sqlite3


def init_db(db_path):
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                place TEXT NOT NULL,
                amount REAL NOT NULL
            )
        """)