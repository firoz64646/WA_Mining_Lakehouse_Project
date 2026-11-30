# WA Mining Cybersecurity Data Engineering Platform
Independent public-data portfolio, not a mining company deployment.

## Reproduce the executed local pipeline
Python 3.10+; `python -m pip install -r requirements.txt`; `python pipeline.py`.
Inspect outputs/execution.txt, run_report.json, analytics.db and the two PNG charts.
The raw mining extract has 16 selected commodity rows from Table 6, printed pages 50–51 of the WA 2024–25 digest. It is not the full industry total. nfp means not for publication; retained as null, never zero. Quantities have different units and must not be summed across commodities. The 20% absolute year-on-year threshold is a chosen review rule, not a statistical anomaly or evidence of a cyber incident. Two annual observations cannot establish a time-series baseline.

## Data provenance
WA source: https://www.wa.gov.au/system/files/2026-05/statistics_digest-2024-2025.pdf (Table 6). Attribution: State of Western Australia, Department of Mines, Petroleum and Exploration. Manually transcribed and checked against the displayed source pages.
CISA: https://github.com/cisagov/kev-data ; raw CSV https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.csv . Included excerpt is nine records and seven fields observed in the official mirror; not representative of the full catalog. No fake events. Unknown ransomware use does not mean No. CISA deadlines are not local Australian legal obligations. No mining exposure can be inferred without authorised asset/version inventory.
MINEDEX optional future source: https://catalogue.data.wa.gov.au/dataset/minedex-dmirs-001 . Not ingested in this release.

## Full KEV refresh
On your internet-connected machine run `python download_kev.py` then `python pipeline.py --kev data/kev.csv`. The downloaded snapshot has a UTC retrieval time and SHA256. Retain dated copies yourself for history. Network unavailable in build environment; downloader not live-tested.

## Databricks deployment (not executed here)
1. Create a Databricks Free Edition workspace. Locate an existing writable catalog in Catalog Explorer. Import notebooks/01_lakehouse.py as a source notebook. Set catalog widget to that catalog.
2. Run setup cell; upload data/mining.csv and downloaded data/kev.csv into landing.raw volume. If using only excerpt, upload it renamed kev.csv and label all results excerpt-only.
3. Run remaining cells in order. Bronze reads raw strings; Silver casts and validates; Gold uses Spark SQL. Tables are managed Delta tables. This is full snapshot overwrite, not incremental ingestion. Failure stops the notebook; there is no multi-table atomic transaction.
4. Verify row counts, DESCRIBE HISTORY and Catalog Explorer lineage; capture your own screenshots. Configure a notebook job in Jobs if available; upload a refreshed snapshot before each run. Free Edition has limits; see https://docs.databricks.com/aws/en/getting-started/free-edition-limitations .
5. Governance: use notebooks/02_governance.sql after replacing principals/catalog; requires appropriate admin rights and test users. Check inherited privileges. No real permissions changed here.

## Power BI Desktop (not executed here)
Import outputs/gold_variance.csv and outputs/silver_kev.csv as separate tables (no relationship). Set sales and quantities numeric, dates date, review_flag whole number. Page 1: clustered bars commodity vs sales_2024 and sales_2025, bar quantity_change_pct, card SUM(review_flag), table commodity/unit/changes. Page 2: bar vendorProject vs distinct count cveID; slicer dateAdded; table CVE/product/dueDate/ransomware status. DAX measures below. Clearly label excerpt if used. For live Databricks connection use the Azure Databricks connector with your workspace server hostname and SQL warehouse HTTP path, subject to account/network availability. Select only authorised Gold tables. No PBIX created or Power BI screenshot claimed.

```dax
Review Flags = SUM(gold_variance[review_flag])
KEV Records = DISTINCTCOUNT(silver_kev[cveID])
Known Ransomware CVEs = CALCULATE([KEV Records], silver_kev[knownRansomwareCampaignUse] = "Known")
```

## Evidence checklist
Actual local run log + hashes + generated PNGs are included. Capture your own Databricks volume, notebook run, Delta history, catalog lineage, grants and allowed/denied test, and Power BI report screenshots. Do not present local plots as Power BI. Code AI-assisted; review and run yourself before claiming skills. No private operational telemetry, mining cyber incidents, live asset exposure, or commercial deployment claimed.
