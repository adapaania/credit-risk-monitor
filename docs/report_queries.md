# Reports

Run `python3 scripts/project.py reports` after setup. In pgAdmin, find these views under **Schemas → reporting → Views**.

| View | Purpose |
| --- | --- |
| `v_daily_monitoring` | Active loans, latest available financials, ratings, and test status |
| `v_weekly_maturities` | Loans maturing within 90 days, grouped by week |
| `v_monthly_portfolio` | Month-end loan amounts, rates, and watchlist borrower counts |
| `v_quarterly_covenant_results` | Recorded covenant tests and their evidence |
| `v_annual_financials` | Quarterly income totals grouped by calendar reporting year |
| `v_watchlist` | Open and closed breach events at the selected date |
| `v_rating_history` | Rating assessments and previous grades |

The **report date** controls which filings and events appear. Annual income totals use calendar reporting years and the latest available filing for each quarter. The quarter count shows whether a year is partial.

The saved monthly and covenant summaries update when you refresh monitoring. Monthly totals count each active loan and each watchlisted company once. [Reporting dates](monitoring.md#report-date)
