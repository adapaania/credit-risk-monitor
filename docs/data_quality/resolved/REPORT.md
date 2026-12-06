# Follow-up SEC data check

We rechecked **50 companies** and found **599 reporting dates** in 2023–2025. We added 2022 filings for earlier figures and early 2026 filings for late 2025 reports. We grouped the results by the dates the statements cover. For example, Flowers Foods had 11 dates in the window because its next year-end fell in January 2026.

## How we filled gaps

1. We checked SEC Company Facts for missing figures from the same original filing, in U.S. dollars and for the same period.
2. We preferred figures for a single quarter. If the filing only gave a year-to-date amount, we subtracted the earlier amount using the same accounting tag and fiscal-year start. For Q4, we subtracted the first nine months from the full year.
3. We kept separate labels for interest expense that covered debt only. We left unsupported amounts blank and kept the original fiscal labels for review.

## What was ready

| Result | Count |
| --- | ---: |
| Dates with all figures usable as quarterly inputs | 415 |
| Of those dates, dates with an explicit debt amount | 74 |
| Companies with all six figures across 12 quarters | 28 |
| Companies selected for the pilot | 10 |

All 599 dates had assets, current assets, current liabilities, and revenue. We found operating income on 543 dates and interest expense on 469. Finding an amount was one step. It still had to pass the quarter checks.

The pilot contains **120 rows** for Adobe, Alphabet, Campbell, General Mills, Intel, Kimberly-Clark, McCormick, Microsoft, NVIDIA, and PepsiCo. Debt covenants stay out of the pilot until debt and lease treatment can be compared across companies.

## Check the evidence

- [Sample decisions](sample_decisions.csv) · [Company and filing results](company_resolution.csv) · [Date and fiscal label differences](metadata_discrepancies.csv)
- [Accounting tags](mapping_definitions.csv) · [SEC financial statement data](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) · [SEC Company Facts documentation](https://www.sec.gov/search-filings/sec-edgar-application-programming-interfaces)

```sh
python3 scripts/download_sec_data.py --quarters 2022q1 2022q2 2022q3 2022q4 2026q1
python3 scripts/fetch_companyfacts.py
python3 scripts/resolve_completeness.py
```
