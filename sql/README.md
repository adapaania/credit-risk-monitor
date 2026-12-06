# SQL files

Use the [project setup command](../README.md) to build an empty PostgreSQL 14+ database.

| File | Purpose |
| --- | --- |
| `01_schema.sql` | Borrowers, financials, loans, covenants, ratings, and watchlist tables |
| `02_staging.sql` | Raw SEC staging tables; not populated by the pilot loader |
| `02_pilot_support.sql` | Original CSV rows and loan-generation details |
| `03_ratio_views.sql` | Current ratio and interest coverage |
| `04_risk_monitoring.sql` | Covenant tests, watchlist handling, and rating audits |
| `05_reporting.sql` | Report views and stored summaries |
| `06_permissions.sql` | Optional database role grants and approved actions |
| `check_permissions.sql` | Rollback-only role checks for a populated test database |
| `benchmark_reports.sql` | Compare live and stored monthly reports at the same cutoff |
| `reports/run_reports.sql` | Display the reports |
| `check_schema.sql` | Optional checks whose fixtures are rolled back |

For a walkthrough, start with **01** for tables, **03** for ratios, **04** for tests and watchlist events, and **05** for reports. Permissions in **06** are a separate step after setup. [Role setup](../docs/role_design.md)
