# Reproducibility Guide

## Environment

- Python 3.10 or newer is recommended.
- Install the project dependencies from `requirements.txt`.
- Run commands from the repository root so the relative data/output paths resolve correctly.

## Rebuild the analysis

```bash
python -m pip install -r requirements.txt
python python/rfm_scoring.py
python python/verify_sql.py
python python/generate_validation_excel.py
```

The main scoring script expects `data/online_retail_raw.csv`. The SQL validation script expects the SQLite database created by the scoring pipeline. The Excel generator uses the pipeline's exported data and creates the manual audit workbook.

## Key outputs

| Output | Purpose |
| --- | --- |
| `data/online_retail_cleaned.csv` | Cleaned transaction-level data |
| `data/refunds_report.csv` | Refund/cancellation line audit |
| `data/rfm_results.csv` | Customer-level RFM metrics, scores, and segments |
| `data/retail_rfm.db` | SQLite database used by the SQL comparison |
| `validation/sql_python_mismatches.csv` | Customer-level SQL/Python segment mismatch audit |
| `validation/manual_rfm_20_customers.xlsx` | Formula-based manual validation workbook |
| `docs/images/` | Generated high-resolution charts |
| `powerbi/images/` | Chart copies for dashboard use |

## Reproducibility notes

- The analysis snapshot is derived from the maximum parsed `InvoiceDate` plus one day; it is not the computer's current date.
- Refunds are excluded from purchase frequency and are subtracted from gross purchases for Monetary.
- Python quintile scoring uses `rank(method="first")` before `qcut`.
- SQL quintile scoring uses `NTILE(5)` with `CustomerID` as a stable secondary sort key.
- Tie handling can produce different bucket assignments across engines; inspect the mismatch audit instead of assuming the two methods must match row for row.

## Validation before sharing

1. Run the pipeline from a clean working tree.
2. Confirm the generated outputs are present.
3. Run the SQL/Python concordance validator.
4. Review the mismatch CSV and the edge-case discussion.
5. Open the validation workbook and verify the sample formulas in Excel 365.
6. Rebuild Power BI visuals from the segment export when the data snapshot changes.
