# Database permissions

| Group role | Allowed work |
| --- | --- |
| `credit_analyst` | Read borrower financials and covenant results, and run an approved covenant test. |
| `credit_manager` | Review borrower ratings and watchlist history, and close a watchlist event with a date and reason. |
| `credit_executive` | Read monthly portfolio totals and weekly maturity summaries. |
| `credit_auditor` | Read credit and reporting records, including source rows, generation inputs, and audit history. |

These are permission groups. Each person signs in with their own login. The owner uses a separate account to set up the project and import data.

## Setup for three teammates

Each person gets one login. The group roles above describe what that login can do. Suggested assignments follow the team's existing responsibilities.

| Teammate | Suggested login | Group | Typical demo task |
| --- | --- | --- | --- |
| Aania | `aania` | `credit_analyst` | Inspect a filing and run a covenant test. |
| Halima | `halima` | `credit_manager` | Review the rating and close a watchlist event with a reason. |
| Khush | `khush` | `credit_auditor` | Trace the results to the original filings and audit records. |

The auditor can read executive summaries too, so the team only needs three logins.

After setting up the pilot, set DATABASE_URL to the project database and run these commands as its owner.

```sh
psql "$DATABASE_URL" -X -v ON_ERROR_STOP=1 -1 -f sql/06_permissions.sql
psql "$DATABASE_URL" -X
```

Run the following once in the PostgreSQL admin session. Each `\password` command prompts for a password without putting it in the SQL file.

```sql
CREATE ROLE aania LOGIN;
CREATE ROLE halima LOGIN;
CREATE ROLE khush LOGIN;

GRANT credit_analyst TO aania;
GRANT credit_manager TO halima;
GRANT credit_auditor TO khush;

\password aania
\password halima
\password khush
\q
```

Use pgAdmin or psql to connect as a teammate. In the example below, replace the host, port, and database name with your installation details, and use the teammate’s login.

```sh
psql -h localhost -p 5432 -d credit_risk -U aania -W
```

As Aania, open the daily monitoring view. As Halima, open the watchlist. As Khush, open the rating audit. On a test pilot with Intel active and an open watchlist event, the admin can check all four groups using:

```sh
psql "$DATABASE_URL" -X -v ON_ERROR_STOP=1 -f sql/check_permissions.sql
```

The check rolls back its practice closure.
