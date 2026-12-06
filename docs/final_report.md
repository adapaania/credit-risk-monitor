# Credit Risk Monitor final report

FE513 project by Aania Adap, Halima Younus, and Khush Mehta.

## What we built

We built a classroom pilot that shows how a lender could monitor companies after making loans. The financial figures come from real SEC filings. The loans, covenant thresholds, and risk grades are created for the project. We started with **120 quarterly statements from 10 companies**, then tested adding one more Intel statement to the existing database.

The workflow is **SEC filings → reviewed quarterly data → PostgreSQL → covenant tests and risk grades → watchlist and reports**. Campbell shows what happens when a stored filing becomes available. Intel shows how a separate filing is added and evaluated without rebuilding the database.

## How we cleaned the SEC data

The pilot covers Adobe, Alphabet, Campbell, General Mills, Intel, Kimberly-Clark, McCormick, Microsoft, NVIDIA, and PepsiCo. Each company starts with 12 quarters, with reporting dates in 2023–2025.

We matched financial figures to the company, original filing ID, reporting date, period covered, and U.S. dollar units. Where a figure was absent from the quarterly source files, we checked SEC Company Facts for the same filing. The reporting date tells us which quarter the numbers describe. The filing date tells us when those numbers can first be used.

| Figure | Use in the project |
| --- | --- |
| Total assets | Set the size of the simulated loan from the first filing. |
| Current assets | Top number in the current ratio. |
| Current liabilities | Bottom number in the current ratio. |
| Quarterly revenue | Summarize financial performance in reports. |
| Quarterly operating income | Top number in interest coverage. |
| Quarterly interest expense | Bottom number in interest coverage. |

Balance-sheet figures are measured at quarter end. Revenue, operating income, and interest expense describe activity over a period. We used standalone quarter figures where available. For a year-to-date amount, we subtracted the previous year-to-date amount when the accounting tag and fiscal-year start matched. For example, fourth-quarter revenue equals full-year revenue minus revenue for the first nine months.

We kept genuine operating losses as negative numbers and marked unsupported values as unavailable. The pilot importer checks for duplicates, inconsistent dates, missing required figures, and invalid denominators. It retains the original source row and filing ID so the team can trace each result. The original audit checked 83 of 86 calculated quarter values against an earlier row in the same CSV. The other three retain references to filings outside the pilot. [Data mapping](data_mapping.md) · [Pilot import validation](data_quality/pilot_import_validation.md)

## How we sized the simulated loans

Each company gets one three-year U.S. dollar loan. The first available filing sets the baseline. The loan starts the day after that filing, and the terms stay fixed when later statements arrive. A fixed random seed makes the choices repeatable. The generator selects **0.05% to 0.20% of baseline assets**, caps principal at **$250 million**, and selects an annual rate between **4.50% and 8.50%**. Principal stays constant until maturity in the pilot.

| Company | Simulated loan | Baseline assets | Loan as share of assets |
| --- | ---: | ---: | ---: |
| Campbell | $23.93M | $11.97B | 0.200% |
| General Mills | $59.28M | $31.20B | 0.190% |
| Intel | $222.36M | $185.30B | 0.120% |
| Kimberly-Clark | $10.91M | $18.18B | 0.060% |
| McCormick | $14.53M | $13.21B | 0.110% |
| PepsiCo | $176.78M | $93.04B | 0.190% |
| Microsoft | $250.00M | $380.09B | 0.066% |
| Adobe | $48.00M | $26.67B | 0.180% |
| NVIDIA | $49.42M | $41.18B | 0.120% |
| Alphabet | $250.00M | $369.49B | 0.068% |

The amounts are reasonable **for a size-based classroom simulation**. All ten are small relative to their companies’ assets. Microsoft and Alphabet hit the cap, which keeps the largest companies from dominating the sample. The amount for each company depends on asset size and the seeded percentage, so a larger company can receive a smaller loan than a smaller company. A real lending decision would also assess cash flow, existing debt, repayment capacity, and the purpose of the loan. The pilot keeps several borrowers with weak starting ratios so it can demonstrate how monitoring responds to deterioration and breaches. [Loan sizing and policy](risk_policy.md)

## How the system monitors a borrower

1. **Find the eligible filing.** The system uses statements available by the report’s cutoff date. It evaluates covenants only when the loan is active.
2. **Calculate two ratios.** Current assets divided by current liabilities measures short-term liquidity. Quarterly operating income divided by reported quarterly interest expense measures interest coverage. The interest expense comes from the company’s filing.
3. **Test the loan’s covenants.** A covenant is a condition in the loan terms. The current ratio minimum is 80% of the starting ratio, with a floor of 0.10. The interest coverage minimum is 60% of starting coverage, bounded between 1.00× and 5.00×. Meeting the exact threshold passes. The system records the observed ratio, threshold, date, and result.
4. **Assign a risk grade.** Each ratio receives a grade from 1 to 10 on a common scale. The weaker ratio determines the overall grade. A missing ratio leaves the overall grade unavailable for automatic assessment. The grades rank risk according to the pilot’s rules.
5. **Flag breaches for review.** A database trigger opens a watchlist event for each breach. An analyst can trace it to the filing and compare earlier quarters. A manager can close it with a date and reason. A later pass leaves an existing event open for that review. A separate audit trail records rating changes. [Risk grading rules](risk_policy.md) · [Monitoring and watchlist](monitoring.md)

## What the two demonstrations proved

### Campbell filing replay

Campbell’s filing for the quarter ended November 2, 2025 was already stored in the database. On **December 8** the report still showed the previous filing and grade **8**. On **December 9** the new filing became eligible. Interest coverage improved from **3.164706× to 4.148148×**, but it remained below the loan minimum of **4.666666×**, so it triggered a new watchlist event. The overall grade improved to **7** because covenant thresholds and risk grade bands serve different purposes. The December 9 retry preserved the result IDs and added no duplicate tests, ratings, or watchlist events.

### Intel filing import

Intel was already one of the ten borrowers. We added one separate reviewed row from its Form 10-Q for the quarter ended **March 28, 2026**. The filing date was **April 24**, five days before its simulated loan matured. We imported it into the existing pilot and ran monitoring at the filing date.

| Intel measure | Observed | Minimum | Result |
| --- | ---: | ---: | --- |
| Current ratio | 2.311958 | 1.410988 | Pass |
| Interest coverage | −11.878788× | 1.000000× | Breach |

Intel’s negative coverage came from a **$3.136 billion operating loss** divided by **$264 million of reported interest expense**. The filing reports interest expense after excluding capitalized interest. We retained that reported scope. Intel received **grade 10** and one new watchlist event. Re-importing the same row created no duplicates and preserved the original loans. [SEC filing index](https://www.sec.gov/Archives/edgar/data/50863/000005086326000079/0000050863-26-000079-index.htm) · [Intel Form 10-Q](https://www.sec.gov/Archives/edgar/data/50863/000005086326000079/intc-20260328.htm) · [Reviewed CSV row](examples/intel-2026-q1.csv)

| Verified run | Statements | Covenant tests | Passes | Breaches | Risk assessments |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original pilot, February 28, 2026 cutoff | 120 | 240 | 205 | 35 | 120 |
| Pilot plus Intel, April 24, 2026 cutoff | 121 | 242 | 206 | 36 | 121 |

The baseline daily report showed nine active loans at its cutoff. Historical results cover all ten companies.

## How the code, database, and reports fit together

Python validates the CSVs, generates loans, loads records, runs monitoring, and verifies the results. PostgreSQL stores the data and enforces the rules. SQL functions calculate or write specific results. Triggers run automatically when related records change. For example, a recorded breach causes the database to open a watchlist event.

The reporting views show daily monitoring, weekly maturities, monthly balances and watchlist counts, quarterly covenant tests, annual financial totals, and rating history. We compared a live monthly query with a stored summary and got the same **38 rows**. One local run measured **2.268 ms** for the live view and **0.016 ms** for the stored report. That comparison covers reading the results. The stored summary also takes time to refresh.

The baseline setup, all **35 automated tests** including **25 database tests**, the Intel import, and the permissions checks passed against PostgreSQL 14 in an isolated test database. The reviewed baseline CSV is supplied separately. [Run instructions](../README.md) · [SQL walkthrough](../sql/README.md) · [Benchmark](../sql/benchmark_reports.sql)

## How three teammates can use the roles

Each teammate can have a named database login. The administrator creates the permission groups and grants access according to what each person needs.

| Suggested assignment | What the person does |
| --- | --- |
| Aania as analyst | Inspect a filing and run a covenant test. |
| Halima as manager | Review ratings and close watchlist events with a reason. |
| Khush as auditor | Trace results to the original statements and inspect audit history. |

The project also defines an executive group limited to approved summaries. The team can demonstrate it with a role switch, so a fourth teammate login is unnecessary. We verified the four permission groups in a test database and rolled back the test closure. [Three-person role setup](role_design.md)

## What remains before submission

The team needs to confirm the final company sample and risk rules, run the setup on each teammate’s computer, and agree on how to share the validated baseline CSV. The project currently accepts reviewed filing files. Unattended SEC ingestion, coverage beyond the ten-company pilot, and debt-based covenants remain extensions. Debt and lease treatment need additional validation before debt ratios can be compared across companies. [Team plan](IMPLEMENTATION_PLAN.md)
