# Credit Risk Monitor final report

FE513 project by Aania Adap, Halima Younus, and Khush Mehta.

## What we built

We used **120 real SEC statements from 10 companies** to show how a lender could monitor borrowers. The loans, rules, and grades are simulated. Each eligible quarterly filing produces covenant checks and a risk grade. A failed check opens a watchlist event for review.

## How it works

1. **Clean the filings.** We checked six figures in U.S. dollars and kept the original filing IDs. When the source only gave year-to-date values, we calculated the quarter by subtracting the earlier total. [Data fields and checks](data_mapping.md)
2. **Generate one loan per company.** The first filing sets the baseline. Loan size starts at **0.05% to 0.20% of assets**, capped at **$250 million**. The same seed reproduces the same terms. [Loan amounts](loan_amounts.md)
3. **Check two loan rules.** Current assets divided by current liabilities measures short-term liquidity. Quarterly operating income divided by quarterly interest expense measures the ability to cover interest. Each loan has its own minimums. [Risk rules](risk_policy.md)
4. **Grade and review.** The risk grade runs from 1 to 10 and uses the weaker ratio. A manager can close a watchlist event with a reason. An auditor can trace it back to the filing. [Team roles](role_design.md)

## What we demonstrated

| Example | What happened |
| --- | --- |
| **Campbell filing replay** | The filing became available on December 9, 2025. Interest coverage was **4.15×**, below its **4.67×** minimum. A new watchlist event opened while the risk grade improved from **8 to 7**. The grade and loan rule measure different things. |
| **Intel filing import** | We added one new quarter to the existing database on the April 24, 2026 reporting cutoff. The current ratio passed. Interest coverage was **−11.88×**, so the system recorded a breach, grade **10**, and one new event. [Try the example](examples/README.md) |

Repeating either demo created no duplicate monitoring records.

| Run | Statements | Covenant checks | Passes | Breaches | Grades |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original pilot | 120 | 240 | 205 | 35 | 120 |
| After Intel import | 121 | 242 | 206 | 36 | 121 |

## What we verified

All **35 tests** passed, including **25 PostgreSQL tests**. We checked that the four database roles have the expected access and that the live and saved monthly reports returned the same 38 rows. In one local run, the live report took **2.268 ms** and the saved report took **0.016 ms** to read. The saved report also takes time to refresh. [Benchmark](../sql/benchmark_reports.sql)

## What remains

The pilot uses reviewed filing files and classroom risk rules. The team still needs to agree on how to share the baseline CSV and rehearse the demo. Automated SEC imports and debt-based covenants are future work. [Team checklist](IMPLEMENTATION_PLAN.md)
