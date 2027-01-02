from contextlib import closing
import sqlite3
from expense_import import COLUMNS
import pandas as pd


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

def save_expenses(db_path, df, replace=False):
    rows = df[COLUMNS].itertuples(index=False, name=None)

    with closing(sqlite3.connect(db_path)) as conn, conn:
        if replace:
            conn.execute("DELETE FROM expenses")

        conn.executemany(
            "INSERT INTO expenses (date, category, place, amount) VALUES (?, ?, ?, ?)",
            rows,
        )

def load_expenses(db_path):
    with closing(sqlite3.connect(db_path)) as conn:
        return pd.read_sql_query("""
            SELECT date AS Date,
                   category AS Category,
                   place AS Place,
                   amount AS Amount
            FROM expenses
            ORDER BY date DESC, id DESC
        """, conn)