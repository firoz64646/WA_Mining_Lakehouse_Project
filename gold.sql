CREATE VIEW commodity_summary AS SELECT financial_year,commodity,sales_aud_million,
 round(100.0*sales_aud_million/sum(sales_aud_million) OVER(),2) AS share_of_selected_pct
 FROM commodity ORDER BY sales_aud_million DESC;
CREATE VIEW risk_queue AS
WITH base AS (SELECT f.finding_id,f.asset_id,a.lab_site,a.zone,a.asset_type,f.cve_id,
 CASE WHEN k.cveID IS NOT NULL THEN 'Listed' ELSE 'Not in loaded catalog' END AS kev_match,
 coalesce(k.knownRansomwareCampaignUse,'Not available') AS ransomware_flag,k.dueDate AS cisa_due_date,
 CASE WHEN k.dueDate < s.as_of THEN 1 ELSE 0 END AS past_cisa_date,
 a.criticality*8 + CASE WHEN k.cveID IS NOT NULL THEN 25 ELSE 0 END
 + CASE WHEN k.knownRansomwareCampaignUse='Known' THEN 10 ELSE 0 END
 + CASE WHEN a.remote_access=1 AND a.mfa=0 THEN 15 ELSE 0 END
 + CASE WHEN a.backup_verified=0 THEN 10 ELSE 0 END AS score
 FROM findings f JOIN assets a ON f.asset_id=a.asset_id LEFT JOIN kev k ON f.cve_id=k.cveID
 CROSS JOIN settings s WHERE f.status='open')
SELECT *,CASE WHEN score>=70 THEN 'High' WHEN score>=45 THEN 'Medium' ELSE 'Low' END AS priority,
 CASE WHEN zone='OT' THEN 'Validate with OT owner; plan safe change window' ELSE 'Validate applicability; review vendor mitigation' END AS next_action
FROM base ORDER BY score DESC,finding_id;
CREATE VIEW alert_summary AS SELECT rule,severity,count(*) AS alert_count FROM alerts GROUP BY rule,severity ORDER BY rule;
