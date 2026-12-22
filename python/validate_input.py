"""Validate the source retail file before running the RFM pipeline.

Usage:
    python python/validate_input.py data/online_retail_raw.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "CustomerID",
    "InvoiceNo",
    "InvoiceDate",
    "Quantity",
    "UnitPrice",
    "Country",
}


def inspect_input(file_path: Path) -> tuple[dict, list[str]]:
    """Return a compact quality report and blocking validation errors."""
    if not file_path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {file_path}")

    suffix = file_path.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        frame = pd.read_excel(file_path)
    elif suffix == ".csv":
        frame = pd.read_csv(file_path)
    else:
        raise ValueError("Supported input formats are CSV, XLSX, and XLS.")

    frame.columns = [str(column).strip() for column in frame.columns]
    missing_columns = sorted(REQUIRED_COLUMNS.difference(frame.columns))
    if missing_columns:
        return {
            "file": str(file_path),
            "rows": int(len(frame)),
            "columns": list(frame.columns),
            "missing_columns": missing_columns,
        }, [f"Missing required columns: {', '.join(missing_columns)}"]

    date_values = pd.to_datetime(frame["InvoiceDate"], errors="coerce")
    quantity_values = pd.to_numeric(frame["Quantity"], errors="coerce")
    price_values = pd.to_numeric(frame["UnitPrice"], errors="coerce")

    report = {
        "file": str(file_path),
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "missing_customer_ids": int(frame["CustomerID"].isna().sum()),
        "invalid_dates": int(date_values.isna().sum()),
        "invalid_quantities": int(quantity_values.isna().sum()),
        "invalid_unit_prices": int(price_values.isna().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "negative_quantity_rows": int((quantity_values < 0).sum()),
        "cancellation_invoices": int(
            frame["InvoiceNo"].astype(str).str.startswith("C", na=False).sum()
        ),
    }

    errors = []
    if frame.empty:
        errors.append("The input file contains no transaction rows.")
    if report["invalid_dates"]:
        errors.append(f"{report['invalid_dates']} rows have invalid InvoiceDate values.")
    if report["invalid_quantities"]:
        errors.append(f"{report['invalid_quantities']} rows have invalid Quantity values.")
    if report["invalid_unit_prices"]:
        errors.append(f"{report['invalid_unit_prices']} rows have invalid UnitPrice values.")

    return report, errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check required columns and common data-quality issues."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        default="data/online_retail_raw.csv",
        help="Path to the source retail CSV or Excel file.",
    )
    args = parser.parse_args()

    try:
        report, errors = inspect_input(Path(args.input_file))
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print("RFM input validation")
    print("-" * 32)
    for key, value in report.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    if errors:
        print("\nValidation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("\nInput structure and core fields look valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
