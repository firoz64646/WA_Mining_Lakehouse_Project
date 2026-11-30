-- Databricks SQL. TEMPLATE ONLY. Replace workspace with your catalog and
-- mining_analysts/security_analysts with actual existing principals.
-- Execute only with owner permission. Separate test identity required.
GRANT USE CATALOG ON CATALOG workspace TO `mining_analysts`;
GRANT USE SCHEMA ON SCHEMA workspace.gold TO `mining_analysts`;
GRANT SELECT ON TABLE workspace.gold.variance TO `mining_analysts`;
GRANT USE CATALOG ON CATALOG workspace TO `security_analysts`;
GRANT USE SCHEMA ON SCHEMA workspace.gold TO `security_analysts`;
GRANT SELECT ON TABLE workspace.gold.kev_vendor TO `security_analysts`;
GRANT SELECT ON TABLE workspace.gold.kev_monthly TO `security_analysts`;
SHOW GRANTS ON TABLE workspace.gold.variance;
SHOW GRANTS ON TABLE workspace.gold.kev_vendor;
-- Verify effective permissions using a non-admin identity, including inherited grants.
-- As mining analyst: SELECT * FROM workspace.gold.variance LIMIT 1; expected allowed.
-- As mining analyst: SELECT * FROM workspace.bronze.kev LIMIT 1; expected denied only if no inherited grant.
