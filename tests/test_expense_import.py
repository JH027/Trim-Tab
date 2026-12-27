import unittest
from io import BytesIO

from expense_import import parse_upload


def fake_csv(text):
    upload = BytesIO(text.encode("utf-8"))
    upload.name = "expenses.csv"
    return upload


class TestParseUpload(unittest.TestCase):
    def test_reads_valid_csv(self):
        upload = fake_csv(
            "Date,Category,Place,Amount\n"
            "2026-12-01,Food,Campus Cafe,12.50\n"
        )

        result = parse_upload(upload)

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["Date"], "2026-12-01")
        self.assertEqual(result.iloc[0]["Category"], "Food")
        self.assertEqual(result.iloc[0]["Amount"], 12.50)

    def test_rejects_missing_amount_column(self):
        upload = fake_csv(
            "Date,Category,Place\n"
            "2026-12-01,Food,Campus Cafe\n"
        )

        with self.assertRaisesRegex(ValueError, "Missing columns: Amount"):
            parse_upload(upload)