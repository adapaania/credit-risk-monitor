# What goes into the database

The pilot starts with a reviewed CSV of **120 financial statements**. Each row is one company and one reporting quarter.

| CSV field | What it means |
| --- | --- |
| `cik`, `company` | SEC company ID and company name |
| `accession` | ID of the original SEC filing |
| `period_end` | Date the reporting quarter ended |
| `filed` | Date the filing became available |
| `source_quarter`, `source_fy` | Filing batch and original fiscal-year label |
| `inferred_period` | Fiscal quarter used in the pilot. A full-year filing supplies Q4. |
| `assets`, `current_assets`, `current_liabilities` | Balance-sheet amounts at quarter end |
| `revenue_quarter`, `operating_income_quarter`, `interest_expense_quarter` | Amounts for one quarter |

All financial amounts are in U.S. dollars. The quarter flag `is_derived` shows when we calculated a quarter from year-to-date figures. Reports use the actual reporting dates. A company may file a 2025 quarter in 2026.

**What we keep for checking.** The database saves the original row, filing date, source filename, and a file fingerprint. It also keeps the tag and method used for each calculated quarter. The loan setup records the starting filing and the seed used to generate loan terms.

**What we check at import.** We check for duplicates, invalid dates, missing required values, and invalid denominators. An operating loss stays negative. We leave unverified debt and other optional fields blank. Re-importing the same file leaves the records intact. Conflicting records are rejected. [Pilot validation results](data_quality/pilot_import_validation.md)
