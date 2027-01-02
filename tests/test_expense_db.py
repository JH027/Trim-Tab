from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
import pandas as pd

from expense_db import init_db, load_expenses, save_expenses

class TestInitDb(unittest.TestCase):
    def test_creates_expenses_table(self):
        with TemporaryDirectory() as folder:
            db_path = Path(folder) / "test.db"

            init_db(db_path)

            with closing(sqlite3.connect(db_path)) as conn:
                result = conn.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type = 'table' AND name = 'expenses'"
                ).fetchone()

            self.assertEqual(result, ("expenses",))

class TestSaveExpenses(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db_path = Path(folder.name) / "test.db"
        init_db(self.db_path)

    def test_appends_without_removing_existing_rows(self):
        first = pd.DataFrame([{
            "Date": "2026-12-01",
            "Category": "Food",
            "Place": "Campus Cafe",
            "Amount": 12.50,
        }])
        second = pd.DataFrame([{
            "Date": "2026-12-02",
            "Category": "Transport",
            "Place": "Bus",
            "Amount": 2.50,
        }])

        save_expenses(self.db_path, first)
        save_expenses(self.db_path, second)

        with closing(sqlite3.connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT date, category, place, amount FROM expenses ORDER BY id"
            ).fetchall()

        self.assertEqual(rows, [
            ("2026-12-01", "Food", "Campus Cafe", 12.50),
            ("2026-12-02", "Transport", "Bus", 2.50),
        ])

    def test_replace_removes_existing_rows(self):
        old = pd.DataFrame([{
            "Date": "2026-12-01",
            "Category": "Food",
            "Place": "Campus Cafe",
            "Amount": 12.50,
        }])
        new = pd.DataFrame([{
            "Date": "2026-12-02",
            "Category": "Transport",
            "Place": "Bus",
            "Amount": 2.50,
        }])

        save_expenses(self.db_path, old)
        save_expenses(self.db_path, new, replace=True)

        with closing(sqlite3.connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT date, category, place, amount FROM expenses"
            ).fetchall()

        self.assertEqual(rows, [
            ("2026-12-02", "Transport", "Bus", 2.50),
        ])

class TestLoadExpenses(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db_path = Path(folder.name) / "test.db"
        init_db(self.db_path)

    def test_returns_rows_newest_first(self):
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.executemany(
                "INSERT INTO expenses (date, category, place, amount) "
                "VALUES (?, ?, ?, ?)",
                [
                    ("2026-12-03", "Food", "Campus Cafe", 12.50),
                    ("2026-12-01", "Transport", "Bus", 2.50),
                    ("2026-12-03", "Food", "Grocery Store", 25.00),
                ],
            )

        result = load_expenses(self.db_path)

        self.assertEqual(list(result.columns), ["Date", "Category", "Place", "Amount"])
        self.assertEqual(
            list(result.itertuples(index=False, name=None)),
            [
                ("2026-12-03", "Food", "Grocery Store", 25.00),
                ("2026-12-03", "Food", "Campus Cafe", 12.50),
                ("2026-12-01", "Transport", "Bus", 2.50),
            ],
        )

    def test_returns_empty_dataframe_with_expected_columns(self):
        result = load_expenses(self.db_path)

        self.assertTrue(result.empty)
        self.assertEqual(list(result.columns), ["Date", "Category", "Place", "Amount"])