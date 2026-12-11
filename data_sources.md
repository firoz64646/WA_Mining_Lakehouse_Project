# Data provenance and dictionary

## Real public inputs

| File | Publisher | Scope | Source |
|---|---|---|---|
| `wa_commodity_sales.csv` | WA DMPE / Geological Survey | 12 selected mineral sales values for FY 2025–26; manually transcribed in AUD millions from rounded published figures, updated 12 Nov 2026 | https://www.wa.gov.au/organisation/department-of-mines-petroleum-and-exploration/major-commodities |
| `kev_sample.csv` | CISA | Eight selected records added 9–10 Dec 2026; manually transcribed selected columns, not the entire catalog | https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.csv |

WA full workbook: https://www.wa.gov.au/government/publications/major-commodities-data-file . Optional source for future site inventory analysis, separate from cyber assets: https://catalogue.data.wa.gov.au/dataset/operating-mines . Neither the full workbook nor MINEDEX site inventory is bundled or ingested by this version. No real facility is linked to vulnerability observations.

WA source terms: https://dasc.dmirs.wa.gov.au/ ; CC BY 4.0 where applicable, https://creativecommons.org/licenses/by/4.0/ . Based on Department of Mines, Petroleum and Exploration material. © State of Western Australia (Department of Mines, Petroleum and Exploration) 2026. Figures were converted from billions to millions where necessary; only selected minerals included, not petroleum or values stated as inequalities. Do not sum as total WA sales.

CISA official mirror and CC0 license: https://github.com/cisagov/kev-data . KEV indicates evidence of exploitation globally, not exploitation in Western Australia. `Unknown` ransomware use means unknown, not no. `dueDate` is a CISA catalog date and not an Australian statutory deadline. CVE identifiers are retained as published.

Sources inspected on 11 December 2026. The execution environment had no outbound network access; sample extracts were transcribed from accessible source pages rather than downloaded directly. The full-catalog downloader is included but was not executed successfully in this environment. Input hashes are of the bundled files, not the upstream originals.

## Synthetic inputs

`assets.csv`: asset_id (primary key), lab_site (fictional site), zone (IT/OT/DMZ), asset_type (role), criticality (1–5), remote_access/mfa/backup_verified (0/1). `mfa` relates to the asset's modeled remote access control; not evidence of an actual configuration.

`findings.csv`: finding_id (primary key), asset_id (FK), cve_id (public CVE reference), status (open/remediated), observed_date (simulated UTC day). CVE-to-asset relationships are invented lab scenarios, not validated product/version matches.

`events.csv`: generated event_id, asset_id, user_id, event_type (login/privilege_change/backup), outcome and UTC timestamp. Fixed seed 42. No real identifiers, IPs, credentials, or logs.

## Outputs

`commodity_summary`: financial_year, commodity, sales_aud_million, share_of_selected_pct (denominator is selected rows only).

`risk_queue`: one row per open finding, fictional asset details, KEV match, ransomware flag, catalog date, past_cisa_date, score, priority, next_action.

`alerts`: one row per rule trigger, asset_id, user_id, timestamp_utc, severity and supporting event_count. `alert_summary`: count per rule and severity.

`manifest.json`: local input basenames, SHA-256 hashes and row counts; analysis metrics and execution timestamp. `analytics.sqlite`: typed local database. All CSVs have headers.
