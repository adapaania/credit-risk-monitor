# Intel filing example

[The Intel CSV](intel-2026-q1.csv) contains **one new quarter** for a company already in the pilot. The quarter ended **March 28, 2026**, and the SEC filing became available **April 24, 2026**. Intel's simulated loan was active then.

| Measure | What the system found |
| --- | --- |
| Current ratio | **2.31** against a minimum of **1.41**. Pass. |
| Interest coverage | **−11.88×** against a minimum of **1.00×**. Breach. |
| Overall grade | **10**, with one new watchlist event. |

Intel reported a **$3.136 billion operating loss** and **$264 million in interest expense**. Dividing those figures gives the negative interest coverage. The CSV stores the exact dollar values and where they came from. [Intel Form 10-Q](https://www.sec.gov/Archives/edgar/data/50863/000005086326000079/intc-20260328.htm)

## Try it

Start with a loaded [pilot database](../../README.md#run-the-pilot). Keep `DATABASE_URL` set and run:

```sh
python3 scripts/project.py update --update-csv docs/examples/intel-2026-q1.csv --as-of 2026-04-24
python3 scripts/project.py reports
```

The statement count should go from **120 to 121**. Run the same update again. The counts should stay the same. See [incremental updates](../monitoring.md#incremental-updates) if your database already has other update files.
