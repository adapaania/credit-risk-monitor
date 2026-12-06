# Team tasks

Updated December 1, 2026. This tracks the FE513 10-company pilot and the reviewed Intel filing extension.

| Owner | Area | Team follow-up |
| --- | --- | --- |
| Aania Adap | Financial data and checks | Confirm the final sample and review the new filing's source mapping. |
| Halima Younus | Loans, covenants, ratings, and triggers | Review the proposed thresholds and interpretation of the monitoring results. |
| Khush Mehta | Setup, reports, and access control | Repeat setup and role checks with the team's database accounts. |

The pilot importer, incremental reviewed CSV import, simulated terms, monitoring, reports, database roles, performance comparison, and final report are implemented. A local PostgreSQL run passed the test suite, imported Intel's SEC filing, and verified retry behavior. See the [final report](final_report.md) for the measured results.

Before submitting, confirm the sample and policy with the team and verify setup independently on each teammate's computer. Debt covenants, wider sample coverage, and unattended SEC ingestion are extensions beyond the validated pilot.
