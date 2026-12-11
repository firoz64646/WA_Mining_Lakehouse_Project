# WA Mining Cyber Resilience Analytics

**A reproducible security data engineering portfolio for the Western Australian resources sector.**

[Open demo dashboard](evidence/demo/dashboard.html) · [Data provenance](docs/data_sources.md) · [Risk methodology](docs/security.md) · [Databricks / Power BI](docs/cloud.md)

> Independent educational project. Public WA commodity statistics and CISA threat intelligence are real. All lab sites, assets, vulnerability observations, identities and events are synthetic. No mining operator's actual exposure, incident or security posture is inferred. No scanning, exploitation, or connection to operational networks.

## Business problem

A fictional mining operator needs one auditable workflow to consolidate vulnerability observations, prioritise patch reviews, detect suspicious authentication patterns and present management with meaningful security metrics. WA economic data is a separate contextual dataset, not an input to vulnerability scoring.

## Architecture

```mermaid
flowchart LR
    WA[WA DMPE public mineral sales] --> B[Bronze: input snapshots]
    KEV[CISA public KEV] --> B
    LAB[Fictional IT / DMZ / OT assets and events] --> B
    B --> S[Silver: validation and typed SQL tables]
    S --> G1[Gold: commodity context]
    S --> G2[Gold: lab risk queue and alerts]
    G1 --> D[HTML / Power BI]
    G2 --> D
    B --> M[SHA-256 input manifest]
    S --> T[Automated tests]
```

## Reproduce in under a minute locally

Requires Python 3.10+ only; no paid subscriptions, packages or cloud credentials. Run from the repository root (Mac, Linux or Windows).

```bash
python3 -m unittest discover -s tests -v
python3 -m src.pipeline
```

Open `output/dashboard.html` in a browser. `output/analytics.sqlite` contains the typed tables and SQL views. On Windows, substitute `python` for `python3` if needed.

### Refresh the full CISA public catalog

```bash
python3 -m src.fetch_kev
python3 -m src.pipeline --kev data/downloads/kev.csv --as-of 2026-12-11
```

Use a later ISO date for a later analysis. The generator and lab findings remain fixed at December 2026 for reproducibility. A current KEV file filtered by added date is not an exact historical snapshot (records can be revised); retain the downloaded file and manifest for audit. Downloads require internet. The WA input is a curated 12-row extract, not the full government workbook; see provenance for the original download and attribution.

## Demonstrated results

Executed locally with the bundled data; counts below are not real mining security outcomes.

| Measure | Result | Provenance |
|---|---:|---|
| Selected WA mineral sales rows | 12 | Real public extract |
| CISA KEV records | 8 | Real public extract |
| Lab assets | 6 | Synthetic |
| Security events | 250 | Synthetic |
| Rule alerts | 4 | Synthetic |
| Open vulnerability observations | 5 | Synthetic |
| High-priority findings | 3 | Synthetic + public KEV enrichment |

Four alerts: failed-login burst, success after failures, privileged change, and backup failure. See the actual generated evidence in `evidence/demo/`. The alert count is not a count of verified attacks; rules require analyst review.

## Technologies

- Python: deterministic event generation, validation, ingestion, SHA-256 provenance, HTML reporting.
- SQL / SQLite: constraints, joins, window functions, analytical views and risk queue.
- PySpark / Delta Lake: optional Databricks notebook to publish the validated outputs to a governed catalog.
- Power BI: import-ready gold CSVs and DAX examples (no PBIX included).
- GitHub Actions: repeatable unit tests and pipeline artifact publishing (workflow included, not yet run on GitHub).

## Repository guide

```text
src/                       Python ETL, detection and reporting
sql/                       SQL schema and gold views
data/public/               Attributed public extracts
data/lab/                  Clearly fictional inventory and observations
notebooks/                 Databricks PySpark + Delta publishing notebook
tests/                     Unit and integration tests
.github/workflows/         CI workflow
docs/                      Data dictionary, methods, deployment and interview guide
evidence/                  Local run outputs, validation log
```

## Next steps for production (not implemented)

Approved SIEM connectors, authenticated inventory, version-aware vulnerability validation, streaming ingestion, access review, retention policy, alert tuning, OT safety approval, and independently tested cloud access controls. Risk scoring is a transparent heuristic, not CVSS, EPSS, or a compliance assessment.

## Attribution

Based on Department of Mines, Petroleum and Exploration material. © State of Western Australia (Department of Mines, Petroleum and Exploration) 2026. WA source terms and CISA CC0 terms are documented in [data sources](docs/data_sources.md). Code and synthetic data: MIT licence; third-party data retains its own licence.
