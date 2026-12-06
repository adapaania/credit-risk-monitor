# First SEC data check

We started with **50 companies and 573 reporting dates** from the SEC's 2023–2025 filing batches. On **227 dates**, we found standard accounting tags for all six figures we wanted. Interest expense was the hardest figure to match.

| Figure | Dates matched | Dates without a standard match |
| --- | ---: | ---: |
| Total assets | 572 | 1 |
| Current assets | 572 | 1 |
| Current liabilities | 572 | 1 |
| Revenue | 571 | 2 |
| Operating income | 510 | 63 |
| Interest expense | 259 | 314 |

A missing match meant we had more checking to do. It did not mean the amount was zero. Some 2025 reports were also filed in 2026, after the batches we had downloaded. This was a first pass at finding the numbers. We still had to check which amounts described a single quarter.

See the [company breakdown](company_completeness.csv), [filing breakdown](filing_completeness.csv), or [tag inventory](candidate_tag_inventory.csv). Run `python3 scripts/check_completeness.py` to repeat the check. The [follow-up report](resolved/REPORT.md) explains how we picked the final sample.
