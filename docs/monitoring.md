# Monitoring and reports

Setup runs monitoring automatically. Run `python3 scripts/project.py monitor` to check the loaded data, process eligible filings, and refresh reports again. Run `python3 scripts/project.py reports` to read the reports.

## What the system records

The loan must be active on the chosen date and the filing must already be available. The system uses the latest available filing for each reporting period. Each covenant test saves the observed ratio, required threshold, date, and result. Missing inputs return **unavailable**. Repeating a test reuses the saved result.

A breach opens one watchlist event. A later pass leaves that event open for review. When a manager closes it, the database saves the date, reviewer, and reason. A separate audit trail records changes to risk grades. [Role setup](role_design.md)

## Report date

Reports answer what was known **as of** the chosen date. An event can be closed in the current database and still appear open in an earlier report. A database owner can change the shared report date and refresh saved summaries:

```sql
SELECT reporting.refresh_reports(DATE '2026-02-28');
```

The monitoring command also accepts `--as-of YYYY-MM-DD`. Without it, monitoring uses the month-end of the latest filing, capped at today. [Report list](report_queries.md)

## Incremental updates

Use a reviewed CSV for a new quarter and an existing borrower. Keep the same columns and U.S. dollar units as the baseline. If a quarter value was calculated from an earlier filing, include that filing in the baseline or update files. The importer checks the dates and original source.

```sh
python3 scripts/project.py update --update-csv docs/examples/intel-2026-q1.csv --as-of 2026-04-24
```

Keep each original update CSV. Supply each previously loaded file with a separate `--update-csv` flag when using `update`, `monitor`, or `check`. Reusing the same file creates no duplicates. If the import succeeds and monitoring fails, fix the cause and rerun the update. [Intel example](examples/README.md)

## Optional local PostgreSQL server

```sh
sh scripts/local_db.sh start
export DATABASE_URL="$(sh scripts/local_db.sh url)"
python3 scripts/project.py setup
```

Use setup only on an empty database. Stop the server with `sh scripts/local_db.sh stop`. If the PostgreSQL tools are missing from your path, set `PG_BIN` to their directory.
