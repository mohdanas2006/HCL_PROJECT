# Practical Data Validation Examples

This note records repeatable checks for the project dataset before analysis.

## 1. Required-column check
- Confirm every column used by the analysis is present.
- Report missing columns explicitly rather than silently creating substitutes.
- Keep the expected column list alongside the analysis code.

## 2. Missing-value review
- Calculate missing counts and percentages for important fields.
- Distinguish expected missing values from unexpected gaps.
- Document any imputation or row-exclusion decision and its reason.

## 3. Type and range checks
- Parse dates with an explicit format where possible.
- Confirm numeric measures are numeric after import.
- Check quantities and monetary values for impossible negative or extreme values.
- Review category values for spelling variants and inconsistent casing.

## 4. Duplicate checks
- Identify the business key used to define a duplicate.
- Inspect duplicate groups before removing records.
- Preserve a record of the number of rows removed and the rule applied.

## 5. Reconciliation
- Compare row counts before and after cleaning.
- Reconcile totals for key numeric measures.
- Investigate differences instead of assuming that every change is harmless.

## 6. Validation log template

| Check | Expected result | Observed result | Action |
|---|---|---|---|
| Required columns | All present | Record result | Fix or document |
| Missing values | Within accepted limits | Record result | Review |
| Data types | Match analysis needs | Record result | Convert or reject |
| Duplicate keys | Explained | Record result | Investigate |
| Totals | Reconciled | Record result | Explain variance |

## Release rule
Do not publish analysis until critical validation failures are resolved or clearly disclosed in the project report.
