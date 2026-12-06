"""Shared validation and psql transport for the local Week 2 pilot (stdlib only)."""

import csv
import hashlib
import io
import json
import os
import re
import subprocess
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PILOT = Path(os.environ.get("PILOT_CSV", ROOT / "data/processed/pilot_10_financials.csv"))
POLICY_VERSION = "pilot-v1"
QUARTER_METRICS = ("revenue", "operating_income", "interest_expense")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def number(value, label):
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{label}: required finite number") from exc
    if not result.is_finite():
        raise ValueError(f"{label}: required finite number")
    return result


# Check that each row is a usable company-quarter record before other scripts rely on it.
def read_pilot(path):
    path = Path(path)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        required = {
            "cik",
            "company",
            "period_end",
            "source_fy",
            "source_fp",
            "inferred_period",
            "fiscal_start",
            "duration_days",
            "accession",
            "filed",
            "source_quarter",
            "interest_scope",
            "assets",
            "current_assets",
            "current_liabilities",
            "six_metrics_ready",
            "quarter_metrics_ready",
        }
        for metric in ("assets", "current_assets", "current_liabilities") + QUARTER_METRICS:
            required.update((metric, metric + "_tag", metric + "_status"))
        for metric in QUARTER_METRICS:
            required.update(
                metric + suffix
                for suffix in (
                    "_quarter",
                    "_quarter_status",
                    "_quarter_method",
                    "_previous_accession",
                )
            )
        if len(fields) != len(set(fields)) or not required.issubset(fields):
            raise ValueError("Pilot CSV has duplicate headers or missing required columns")
        rows = list(reader)
    if not rows:
        raise ValueError("Pilot CSV is empty")
    keys, names = set(), {}
    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError("CSV row width does not match its header")
        cik = int(row["cik"])
        if cik <= 0 or not row["company"].strip():
            raise ValueError("Invalid company identity")
        if cik in names and names[cik] != row["company"]:
            raise ValueError(f"Conflicting company names for CIK {cik}")
        names[cik] = row["company"]
        end = date.fromisoformat(row["period_end"])
        start = date.fromisoformat(row["fiscal_start"])
        filed = datetime.strptime(row["filed"], "%Y%m%d").date()
        key = (cik, end)
        if key in keys:
            raise ValueError(f"Duplicate company/reporting date: {key}")
        keys.add(key)
        if filed < end or (end - start).days + 1 != int(row["duration_days"]):
            raise ValueError(f"Invalid dates/duration: {key}")
        if not 60 <= int(row["duration_days"]) <= 380:
            raise ValueError(f"Unsupported source duration: {key}")
        if not 1900 <= int(row["source_fy"]) <= 2100:
            raise ValueError(f"Invalid source fiscal year: {key}")
        if row["inferred_period"] not in ("Q1", "Q2", "Q3", "FY"):
            raise ValueError(f"Unsupported fiscal period: {key}")
        if not re.fullmatch(r"\d{10}-\d{2}-\d{6}", row["accession"]):
            raise ValueError(f"Invalid SEC accession: {key}")
        if not re.fullmatch(r"20\d{2}q[1-4]", row["source_quarter"]):
            raise ValueError(f"Invalid source filing batch: {key}")
        if any(row[flag] != "True" for flag in ("six_metrics_ready", "quarter_metrics_ready")):
            raise ValueError(f"Pilot core inputs are not ready: {key}")
        for metric in ("assets", "current_assets", "current_liabilities") + QUARTER_METRICS:
            number(row[metric], f"{key} {metric}")
            if row[metric + "_status"] != "present" or not row[metric + "_tag"]:
                raise ValueError(f"Missing source mapping: {key} {metric}")
        for metric in QUARTER_METRICS:
            number(row[metric + "_quarter"], f"{key} {metric}_quarter")
            status = row[metric + "_quarter_status"]
            if status not in ("reported", "derived") or not row[metric + "_quarter_method"]:
                raise ValueError(f"Invalid quarter provenance: {key} {metric}")
            if status == "derived" and not row[metric + "_previous_accession"]:
                raise ValueError(f"Derived metric lacks prior accession: {key} {metric}")
        if (
            number(row["assets"], "assets") <= 0
            or number(row["current_assets"], "current_assets") < 0
            or number(row["current_liabilities"], "current_liabilities") <= 0
            or number(row["interest_expense_quarter"], "interest_expense_quarter") <= 0
        ):
            raise ValueError(f"Invalid pilot balance or denominator: {key}")
    return sorted(rows, key=lambda row: (int(row["cik"]), row["period_end"]))


# Keep the original pilot separate from reviewed updates so loan terms still use the baseline.
def reviewed_inputs(pilot, updates=()):
    """Return the baseline and reviewed batches with their original file hashes."""
    baseline = read_pilot(pilot)
    batches = [(baseline, digest(pilot))]
    latest = {}
    names = {}
    filing_dates = set()
    keys = set()
    for row in baseline:
        latest[row["cik"]] = row["period_end"]
        names[row["cik"]] = row["company"]
        filing_dates.add((row["cik"], row["filed"]))
        keys.add((row["cik"], row["period_end"]))
    for path in updates:
        batch = read_pilot(path)
        for row in batch:
            cik = row["cik"]
            period = row["period_end"]
            filed = row["filed"]
            if cik not in latest or names[cik] != row["company"]:
                raise ValueError(f"Update does not match an existing pilot borrower: {cik}")
            if period <= latest[cik] or (cik, period) in keys or (cik, filed) in filing_dates:
                raise ValueError(
                    f"Update must use a new quarter and distinct filing date: {cik}, {period}"
                )
            filing_date = datetime.strptime(filed, "%Y%m%d").date()
            if filing_date > date.today():
                raise ValueError(f"Update filing date is in the future: {cik}, {period}")
            if (
                row.get("reporting_year") != period[:4]
                or row["source_quarter"] != f"{filing_date.year}q{(filing_date.month - 1) // 3 + 1}"
            ):
                raise ValueError(
                    f"Update reporting year or filing batch disagrees with its dates: {cik}, {period}"
                )
            for metric in QUARTER_METRICS:
                if row[metric + "_quarter_status"] == "reported" and number(
                    row[metric], metric
                ) != number(row[metric + "_quarter"], metric):
                    raise ValueError(
                        f"Reported quarter differs from source value: {cik}, {period}, {metric}"
                    )
            keys.add((cik, period))
            filing_dates.add((cik, filed))
        batches.append((batch, digest(path)))
    if updates:
        by_accession = {
            (row["cik"], row["accession"]): row for batch, _ in batches for row in batch
        }
        preceding_period = {"Q2": "Q1", "Q3": "Q2", "FY": "Q3"}
        for batch, _ in batches[1:]:
            for row in batch:
                for metric in QUARTER_METRICS:
                    if row[metric + "_quarter_status"] != "derived":
                        continue
                    previous = by_accession.get((row["cik"], row[metric + "_previous_accession"]))
                    if (
                        previous is None
                        or previous["filed"] > row["filed"]
                        or previous["period_end"] >= row["period_end"]
                        or previous["fiscal_start"] != row["fiscal_start"]
                        or previous["inferred_period"]
                        != preceding_period.get(row["inferred_period"])
                        or previous[metric + "_tag"] != row[metric + "_tag"]
                        or number(row[metric], metric) - number(previous[metric], metric)
                        != number(row[metric + "_quarter"], metric)
                    ):
                        raise ValueError(
                            f"Derived quarter lacks matching source evidence: {row['accession']}, {metric}"
                        )
    return batches


def json_copy(table, records):
    """Data uses CSV COPY, never SQL string interpolation; quote every field."""
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, quoting=csv.QUOTE_ALL, lineterminator="\n")
    for record in records:
        writer.writerow([json.dumps(record, sort_keys=True, separators=(",", ":"))])
    return f"COPY {table} (payload) FROM STDIN WITH (FORMAT csv);\n{buf.getvalue()}\\.\n"


# Send SQL to psql and raise an error if PostgreSQL rejects the command.
def run_sql(sql, database_url=None):
    env = os.environ.copy()
    target = database_url or env.get("DATABASE_URL")
    if not target:
        raise ValueError("Set DATABASE_URL to the project PostgreSQL database")
    try:
        result = subprocess.run(
            [
                env.get("PSQL", "psql"),
                "--dbname",
                target,
                "-X",
                "-q",
                "-v",
                "ON_ERROR_STOP=1",
                "-A",
                "-t",
            ],
            input=sql,
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "psql not found; install PostgreSQL and add its bin directory to PATH"
        ) from exc
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout.strip()


def apply_sql_files(filenames, database_url=None):
    """Apply SQL files together; a failure rolls back the whole group."""
    statements = [(ROOT / "sql" / name).read_text() for name in filenames]
    run_sql(
        "BEGIN;\nSELECT pg_advisory_xact_lock(51303);\n" + "\n".join(statements) + "\nCOMMIT;",
        database_url,
    )
