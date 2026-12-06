# Pilot import check

The original **120-row pilot passed 14 checks** for dates, source records, financial values, ratios, and generated loan terms.

We recalculated **83 of 86** derived quarter values using an earlier row in the same CSV. The other three point to source filings outside the pilot. The check kept all source values unchanged.

For a current check against the loaded database, set `DATABASE_URL` and run `python3 scripts/project.py check`. [Data fields](../data_mapping.md)
