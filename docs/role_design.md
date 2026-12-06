# Database permissions

| Group role | Allowed work |
| --- | --- |
| `credit_analyst` | Read borrower financials and covenant results, and run an approved covenant test. |
| `credit_manager` | Review borrower ratings and watchlist history, and close a watchlist event with a date and reason. |
| `credit_executive` | Read monthly portfolio totals and weekly maturity summaries. |
| `credit_auditor` | Read credit and reporting records, including source rows, generation inputs, and audit history. |

The four groups have no login. The database administrator grants membership to named login accounts as appropriate. Keep the setup and update account separate from these groups. It needs the object ownership used by the existing batch scripts. Role grants apply in the project database. The role names themselves are shared within the PostgreSQL cluster.

Install the grants as the project database object owner with authority to create and manage these groups. Use a database administrator for the rollback-only checks. The checks expect a populated pilot with Intel active at the report cutoff and an open watchlist event. The manager check uses the connection login as the recorded closure actor, including when the administrator switches roles for testing.

```sh
psql "$DATABASE_URL" -X -v ON_ERROR_STOP=1 -1 -f sql/06_permissions.sql
psql "$DATABASE_URL" -X -v ON_ERROR_STOP=1 -f sql/check_permissions.sql
```

The two approved actions use owner-executed wrappers with a fixed search path and explicit execute grants. The checks exercise each role's permitted access and assert that sensitive privileges are absent. Keep the grants current when introducing new project objects and functions.

## Setup for three teammates

Each person gets one login. The group roles above describe what that login can do. Suggested assignments follow the team's existing responsibilities.

| Teammate | Suggested login | Group | Typical demo task |
| --- | --- | --- | --- |
| Aania | `aania` | `credit_analyst` | Inspect a filing and run a covenant test. |
| Halima | `halima` | `credit_manager` | Review the rating and close a watchlist event with a reason. |
| Khush | `khush` | `credit_auditor` | Trace the results to the original filings and audit records. |

The auditor already has access to the executive summaries. To demonstrate the narrower executive view, the administrator can use `SET ROLE credit_executive` and then `RESET ROLE`. A fourth teammate login is unnecessary.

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

As Aania, try `SELECT * FROM reporting.v_daily_monitoring LIMIT 3;`. As Halima, use `SELECT * FROM reporting.v_watchlist LIMIT 3;`. As Khush, use `SELECT * FROM credit.rating_audit LIMIT 3;`. Create these logins in the database where the team will demonstrate permissions.
