# RFM Methodology

## 1. Clean transaction records

The Python pipeline standardizes column names, removes rows without a `CustomerID`, removes exact duplicates, parses `InvoiceDate`, and converts `Quantity` and `UnitPrice` to numeric values.

Line revenue is calculated as:

`Revenue = Quantity × UnitPrice`

## 2. Separate purchases and refunds

A transaction line is treated as a refund/cancellation when either:

- `Quantity < 0`, or
- `InvoiceNo` starts with `C`.

Purchase and refund lines are aggregated separately per customer. Refund totals are represented as positive amounts in the customer summary, then subtracted from gross purchases to calculate net monetary value.

## 3. Calculate R, F, and M

The snapshot date is one day after the maximum transaction date in the cleaned data.

- **Recency:** days from the effective last transaction date to the snapshot date. The last purchase date is preferred; for a refund-only customer, the last refund date is used.
- **Frequency:** number of distinct purchase invoices.
- **Monetary:** gross purchases minus refunds.

## 4. Assign quintile scores

The Python implementation uses `rank(method="first")` before `pandas.qcut` so tied values can be assigned across five groups without duplicate-bin errors.

- Recency is reversed: fewer days since purchase receives the higher score.
- Frequency and Monetary are ascending: larger values receive the higher score.
- Each score ranges from 1 to 5.

## 5. Map scores to business segments

The project maps the R and F score combination into ten customer segments:

- Champions
- Loyal
- Potential Loyalists
- New Customers
- Promising
- Need Attention
- At Risk
- Can't Lose Them
- Hibernating
- Lost

The exact mapping is maintained in `SEGMENT_MAP` in `python/rfm_scoring.py`; the SQL model independently expresses the mapping with a CASE expression.

## 6. Interpret SQL/Python differences

The SQL validator uses `NTILE(5)` with a deterministic customer-ID tie-breaker. Python uses rank followed by `qcut`. These approaches can split tied values differently at quintile boundaries, especially for discrete frequency values. The repository records the differences in `validation/sql_python_mismatches.csv` rather than hiding them.

The README's reported concordance is a result for the documented dataset snapshot, not a guarantee for every input dataset.
