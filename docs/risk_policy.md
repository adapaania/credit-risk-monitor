# Proposed risk rules

These are the rules for the simulated loans. They help compare borrowers in class.

## Ratios

- **Current ratio** = current assets ÷ current liabilities.
- **Interest coverage** = quarterly operating income ÷ quarterly interest expense.

The ratio is unavailable if an input is missing or invalid, or the bottom number is zero or less. Negative operating income stays negative.

## Loans and covenants

Each borrower receives one three-year U.S. dollar loan. It starts the day after the first available filing. The generator uses seed `5132026` and the company ID to pick an amount and rate that can be reproduced. The amount is 0.05%–0.20% of starting assets, up to $250 million. The annual rate is 4.50%–8.50%. The principal stays fixed until maturity. [Loan amounts](loan_amounts.md)

| Loan rule | Minimum |
| --- | --- |
| Current ratio | 80% of the starting ratio, with a floor of 0.10 |
| Interest coverage | 60% of starting coverage, between 1.00× and 5.00× |

The minimums stay fixed, are rounded down to six decimal places, and are met when a ratio equals the threshold. Debt covenants are disabled pending more data checks.

## Ratings

Grade each ratio separately and use the worse grade. A higher number means higher modeled risk.

| Grade | Current ratio lower bound | Interest coverage lower bound |
| --- | ---: | ---: |
| 1 | 2.00 | 20.00 |
| 2 | 1.75 | 12.00 |
| 3 | 1.50 | 8.00 |
| 4 | 1.25 | 5.00 |
| 5 | 1.00 | 3.00 |
| 6 | 0.90 | 2.00 |
| 7 | 0.80 | 1.50 |
| 8 | 0.70 | 1.00 |
| 9 | 0.60 | 0.00 |
| 10 | Below 0.60 | Below 0.00 |

Use the first row each ratio meets, then take the worse grade. For example, current ratio **0.85** earns **7** and coverage **25×** earns **1**, giving an overall grade of **7**. The grade is a rule-based score. If either ratio is unavailable, the filing needs manual review.
