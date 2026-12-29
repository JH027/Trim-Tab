from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from expense_db import init_db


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