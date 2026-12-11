# Optional Databricks / Delta / Power BI deployment

Local pipeline is the tested reference implementation. Cloud deployment has not been executed. Requires a Databricks workspace with Unity Catalog, a catalog/schema/volume and permission to read/write them. Workspace billing may apply.

1. Run the local pipeline and upload output CSVs to an approved Unity Catalog volume, e.g. `/Volumes/main/mining_portfolio/input/demo`. Only this public/synthetic demo data should be uploaded.
2. Import `notebooks/publish_delta.py` as a Databricks Python notebook. Set widget values for your actual catalog, schema and path. The notebook uses explicit types, validation and Delta table writes. It assumes the schema exists and that you have CREATE TABLE and MODIFY permissions. It writes demo-prefixed tables, replacing the same named demo tables on rerun. Do not target production.
3. Run the cells. Verify table counts against the local metrics. The bronze inputs and validation pipeline run locally; the notebook publishes validated silver and gold outputs to Delta. This is not a full native Spark ETL implementation.
4. For Unity Catalog, grant analysts only SELECT on gold tables plus USE CATALOG/SCHEMA. Avoid broad write grants. Example (replace principal):

```sql
GRANT USE CATALOG ON CATALOG main TO `portfolio_analysts`;
GRANT USE SCHEMA ON SCHEMA main.mining_portfolio TO `portfolio_analysts`;
GRANT SELECT ON TABLE main.mining_portfolio.demo_gold_risk_queue TO `portfolio_analysts`;
GRANT SELECT ON TABLE main.mining_portfolio.demo_gold_commodity_summary TO `portfolio_analysts`;
GRANT SELECT ON TABLE main.mining_portfolio.demo_gold_alert_summary TO `portfolio_analysts`;
```

## Power BI

Import `commodity_summary.csv`, `risk_queue.csv`, `alert_summary.csv` from `output/` into Power BI Desktop, or connect to the approved Databricks SQL warehouse. Keep economic context and lab security visuals on separate pages. No relationship between real commodities and fictional sites. Measures:

```dax
Open Lab Findings = COUNTROWS(risk_queue)
High Priority = CALCULATE(COUNTROWS(risk_queue), risk_queue[priority] = "High")
Lab Alerts = SUM(alert_summary[alert_count])
Selected Mineral Sales AUD M = SUM(commodity_summary[sales_aud_million])
```

Build a bar chart by commodity, a finding table with score/priority, a zone filter for the lab risk page and a rule bar chart. Label real vs synthetic on every page. Power BI Desktop is Windows software; on Apple Silicon use a supported Windows environment or the local HTML dashboard. No PBIX or live cloud deployment is included.
