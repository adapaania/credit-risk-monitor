# Credit Risk Monitor

FE513 project by Aania Adap, Halima Younus, and Khush Mehta.

We use **120 quarterly SEC statements from 10 companies** to show how a lender could track borrowers. Each company gets a simulated loan. The database checks two loan rules, assigns a risk grade, and flags any breach for review.

- **Campbell** shows when a filing becomes available for monitoring.
- **Intel** shows how to add a new quarter and check it without rebuilding the database.

[See both results](docs/final_report.md) · [Try the Intel example](docs/examples/README.md)

## Run the pilot

1. Install Python 3.11+ and PostgreSQL 14+. Make sure `psql` is available.
2. Get the validated `pilot_10_financials.csv` from Aania and put it in `data/processed/`.
3. Create an empty database named `credit_risk` in pgAdmin, or run `createdb credit_risk`. From the project folder, run:

   ```sh
   export DATABASE_URL=postgresql:///credit_risk
   python3 scripts/project.py setup
   python3 scripts/project.py reports
   ```

Use your own connection address if it differs. Run setup on an empty database. To verify the baseline, use `python3 scripts/project.py check` and `python3 -m unittest discover -s tests -v`. If your CSV is elsewhere, pass `--csv /path/to/file.csv` to the project command and set `PILOT_CSV` for tests.

## Project guides

- [Data fields and cleaning](docs/data_mapping.md) · [SEC data checks](docs/data_quality/REPORT.md)
- [Loan and rating rules](docs/risk_policy.md) · [Reports and updates](docs/monitoring.md)
- [Team logins](docs/role_design.md) · [Team checklist](docs/IMPLEMENTATION_PLAN.md)
- [Database diagram](docs/er_diagram.md) · [SQL files](sql/README.md)
