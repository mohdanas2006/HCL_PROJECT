# RFM Data Dictionary

This reference describes the fields used by the Python RFM pipeline and the principal columns produced for analysis.

## Required source fields

The pipeline reads the retail transaction file at `data/online_retail_raw.csv`. The fields below are referenced directly by `python/rfm_scoring.py`.

| Field | Meaning in this project | Use |
| --- | --- | --- |
| `CustomerID` | Customer identifier | Null IDs are excluded; remaining IDs are normalized to strings and used for customer grouping |
| `InvoiceNo` | Invoice identifier | Distinct purchase invoices determine frequency; values beginning with `C` identify cancellations/refunds |
| `InvoiceDate` | Transaction timestamp | Parsed as a date/time and used to calculate the analysis snapshot and recency |
| `Quantity` | Units on the transaction line | Negative quantities are treated as refund/cancellation lines |
| `UnitPrice` | Price per unit | Multiplied by quantity to calculate line revenue |
| `Country` | Customer transaction country | Used to select a representative country for each customer |

The source may contain additional retail fields; the RFM calculation specifically references the fields above.

## Transaction-level derived field

| Field | Definition |
| --- | --- |
| `Revenue` | `Quantity × UnitPrice`; negative values are retained for refund accounting |

## Customer-level financial fields

| Field | Definition |
| --- | --- |
| `Gross_Purchases` | Sum of purchase-line revenue |
| `Total_Refunds` | Absolute value of summed refund-line revenue |
| `Purchase_Invoices` | Number of distinct purchase invoices |
| `Refund_Invoices` | Number of distinct refund invoices |
| `Net_Monetary` | `Gross_Purchases - Total_Refunds` |
| `Refund_Exceeds_Purchases` | True when total refunds exceed gross purchases |
| `Net_Negative_Or_Zero` | True when net monetary value is less than or equal to zero |

A line is treated as a refund/cancellation when `Quantity < 0` or `InvoiceNo` starts with `C`.

## RFM output fields

| Field | Definition |
| --- | --- |
| `Recency` | Days between the snapshot date and the customer's effective last transaction date |
| `Frequency` | Count of distinct purchase invoices |
| `Monetary` | Net monetary value after refunds |
| `R_Score`, `F_Score`, `M_Score` | Quintile scores from 1 (lower) to 5 (higher); recency is reversed so fewer days gets a higher score |
| `RFM_Score` | Concatenation of the three score digits in the SQL model |
| `Segment` | Business segment assigned from recency and frequency scores |
| `Country` | Most frequent country value for the customer, with a first-value fallback |

For customers without a purchase date, the scoring pipeline uses the last refund date as the effective date for recency.
