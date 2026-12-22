import tempfile
import unittest
from pathlib import Path

import pandas as pd

from python.validate_input import REQUIRED_COLUMNS, inspect_input


class InspectInputTests(unittest.TestCase):
    def write_csv(self, frame: pd.DataFrame, directory: str) -> Path:
        path = Path(directory) / "transactions.csv"
        frame.to_csv(path, index=False)
        return path

    def valid_frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "CustomerID": [1001, 1002],
                "InvoiceNo": ["A100", "C101"],
                "InvoiceDate": ["2011-01-01", "2011-01-02"],
                "Quantity": [2, -1],
                "UnitPrice": [5.0, 5.0],
                "Country": ["United Kingdom", "United Kingdom"],
            }
        )

    def test_required_columns_cover_pipeline_inputs(self):
        self.assertEqual(
            REQUIRED_COLUMNS,
            {"CustomerID", "InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice", "Country"},
        )

    def test_valid_csv_reports_refund_and_cancellation_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(self.valid_frame(), directory)
            report, errors = inspect_input(path)

        self.assertEqual(errors, [])
        self.assertEqual(report["rows"], 2)
        self.assertEqual(report["negative_quantity_rows"], 1)
        self.assertEqual(report["cancellation_invoices"], 1)

    def test_missing_columns_are_reported_without_crashing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(pd.DataFrame({"InvoiceNo": ["A100"]}), directory)
            report, errors = inspect_input(path)

        self.assertIn("CustomerID", report["missing_columns"])
        self.assertEqual(len(errors), 1)
        self.assertIn("Missing required columns", errors[0])

    def test_invalid_numeric_and_date_values_are_reported(self):
        frame = self.valid_frame()
        frame.loc[0, "InvoiceDate"] = "not-a-date"
        frame.loc[0, "Quantity"] = "unknown"
        frame.loc[1, "UnitPrice"] = "unknown"

        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(frame, directory)
            report, errors = inspect_input(path)

        self.assertEqual(report["invalid_dates"], 1)
        self.assertEqual(report["invalid_quantities"], 1)
        self.assertEqual(report["invalid_unit_prices"], 1)
        self.assertEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()

def test_empty_input_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(self.valid_frame().iloc[0:0], directory)
            report, errors = inspect_input(path)

        self.assertEqual(report["rows"], 0)
        self.assertTrue(any("no transaction rows" in error for error in errors))

def test_duplicate_rows_are_counted_in_quality_report(self):
        frame = self.valid_frame()
        frame = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)

        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(frame, directory)
            report, errors = inspect_input(path)

        self.assertEqual(errors, [])
        self.assertEqual(report["duplicate_rows"], 1)

def test_missing_customer_ids_are_counted(self):
        frame = self.valid_frame()
        frame.loc[0, "CustomerID"] = None

        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(frame, directory)
            report, errors = inspect_input(path)

        self.assertEqual(errors, [])
        self.assertEqual(report["missing_customer_ids"], 1)

def test_unsupported_file_extension_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "transactions.txt"
            path.write_text("not a supported data file", encoding="utf-8")
            with self.assertRaises(ValueError):
                inspect_input(path)

def test_cancellation_invoice_prefix_is_case_sensitive(self):
        frame = self.valid_frame()
        frame.loc[0, "InvoiceNo"] = "c102"

        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(frame, directory)
            report, errors = inspect_input(path)

        self.assertEqual(errors, [])
        self.assertEqual(report["cancellation_invoices"], 1)
