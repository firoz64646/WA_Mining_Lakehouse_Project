CREATE TABLE commodity(financial_year TEXT, commodity TEXT PRIMARY KEY, sales_aud_million INTEGER NOT NULL CHECK(sales_aud_million>=0), source_date TEXT);
CREATE TABLE kev(cveID TEXT PRIMARY KEY, vendorProject TEXT, product TEXT, dateAdded TEXT, dueDate TEXT, knownRansomwareCampaignUse TEXT);
CREATE TABLE assets(asset_id TEXT PRIMARY KEY,lab_site TEXT,zone TEXT,asset_type TEXT,criticality INTEGER,remote_access INTEGER,mfa INTEGER,backup_verified INTEGER);
CREATE TABLE findings(finding_id TEXT PRIMARY KEY,asset_id TEXT REFERENCES assets(asset_id),cve_id TEXT,status TEXT,observed_date TEXT);
CREATE TABLE events(event_id TEXT PRIMARY KEY,asset_id TEXT REFERENCES assets(asset_id),user_id TEXT,event_type TEXT,outcome TEXT,timestamp_utc TEXT);
CREATE TABLE alerts(rule TEXT,asset_id TEXT REFERENCES assets(asset_id),user_id TEXT,timestamp_utc TEXT,severity TEXT,event_count INTEGER);
CREATE TABLE settings(as_of TEXT);
