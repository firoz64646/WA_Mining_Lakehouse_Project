"""Local bronze/silver/gold reference implementation using SQLite and Python."""
import argparse, csv, hashlib, json, re, sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from .generate import events

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def save_csv(path, rows, fields):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)


def distinct(rows, key):
    seen = set()
    for r in rows:
        if not r[key] or r[key] in seen:
            raise ValueError(f'Empty/duplicate {key}: {r[key]}')
        seen.add(r[key])
    return seen


def iso_day(value):
    return date.fromisoformat(value).isoformat()


def normalize(commodity, kev, assets, findings, logs, as_of):
    distinct(commodity, 'commodity'); cves = distinct(kev, 'cveID')
    ids = distinct(assets, 'asset_id'); distinct(findings, 'finding_id'); distinct(logs, 'event_id')
    for r in commodity:
        if int(r['sales_aud_million']) < 0: raise ValueError('Negative sales')
        iso_day(r['source_date'])
    for r in kev:
        if not re.fullmatch(r'CVE-\d{4}-\d{4,}', r['cveID']): raise ValueError('Bad CVE')
        if iso_day(r['dateAdded']) > iso_day(r['dueDate']): raise ValueError('Bad KEV dates')
        if r['knownRansomwareCampaignUse'] not in {'Known','Unknown'}: raise ValueError('Bad KEV flag')
    for r in assets:
        if r['zone'] not in {'IT','OT','DMZ'} or not 1 <= int(r['criticality']) <= 5: raise ValueError('Bad asset')
        if any(r[x] not in {'0','1'} for x in ('remote_access','mfa','backup_verified')): raise ValueError('Bad control flag')
    for r in findings:
        if r['asset_id'] not in ids or r['status'] not in {'open','remediated'}: raise ValueError('Bad finding')
        if not re.fullmatch(r'CVE-\d{4}-\d{4,}', r['cve_id']): raise ValueError('Bad finding CVE')
        if iso_day(r['observed_date']) > as_of.isoformat(): raise ValueError('Future finding')
    for r in logs:
        if r['asset_id'] not in ids or r['outcome'] not in {'success','failure'}: raise ValueError('Bad event')
        t = datetime.fromisoformat(r['timestamp_utc'])
        if t.utcoffset() != timedelta(0) or t.date() > as_of: raise ValueError('Bad event time')
    return cves


def detect(logs):
    groups = defaultdict(list); alerts = []
    def emit(rule, r, severity, count):
        alerts.append(dict(rule=rule,asset_id=r['asset_id'],user_id=r['user_id'],
                           timestamp_utc=r['timestamp_utc'],severity=severity,event_count=count))
    for r in sorted(logs,key=lambda x:x['timestamp_utc']):
        if r['event_type']=='login': groups[(r['asset_id'],r['user_id'])].append(r)
        elif r['event_type']=='privilege_change' and r['outcome']=='success': emit('PRIVILEGE_CHANGE',r,'medium',1)
        elif r['event_type']=='backup' and r['outcome']=='failure': emit('BACKUP_FAILURE',r,'high',1)
    for group in groups.values():
        failures=[]; active=False
        for r in group:
            t=datetime.fromisoformat(r['timestamp_utc'])
            failures=[x for x in failures if t-datetime.fromisoformat(x['timestamp_utc']) <= timedelta(minutes=5)]
            if len(failures)<5: active=False
            if r['outcome']=='failure':
                failures.append(r)
                if len(failures)>=5 and not active: emit('FAILED_LOGIN_BURST',r,'high',len(failures)); active=True
            elif len(failures)>=5:
                emit('SUCCESS_AFTER_FAILURES',r,'high',len(failures)+1); failures=[]; active=False
            else: failures=[]; active=False
    return sorted(alerts,key=lambda x:x['timestamp_utc'])


def run(root, out, kev_path=None, as_of=date(2026,12,11)):
    out.mkdir(parents=True,exist_ok=True)
    paths = {'commodity':root/'data/public/wa_commodity_sales.csv', 'kev':kev_path or root/'data/public/kev_sample.csv',
             'assets':root/'data/lab/assets.csv', 'findings':root/'data/lab/findings.csv'}
    raw={k:read_csv(v) for k,v in paths.items()}; logs=events()
    # Filter full feed by reproducible analysis date; no future catalog leakage.
    kev=[r for r in raw['kev'] if iso_day(r['dateAdded'])<=as_of.isoformat()]
    normalize(raw['commodity'],kev,raw['assets'],raw['findings'],logs,as_of)
    db=sqlite3.connect(':memory:'); db.row_factory=sqlite3.Row; db.execute('PRAGMA foreign_keys=ON')
    db.executescript((root/'sql/schema.sql').read_text())
    tables={'commodity':raw['commodity'],'kev':kev,'assets':raw['assets'],'findings':raw['findings'],'events':logs,'alerts':detect(logs)}
    for name, rows in tables.items():
        fields=[r[1] for r in db.execute(f'PRAGMA table_info({name})')]
        db.executemany(f'INSERT INTO {name} ({",".join(fields)}) VALUES ({",".join("?" for _ in fields)})',
                       [[r[f] for f in fields] for r in rows])
    db.execute('INSERT INTO settings VALUES (?)',(as_of.isoformat(),)); db.executescript((root/'sql/gold.sql').read_text())
    for name in ('commodity_summary','risk_queue','alert_summary','alerts','assets','findings','events','kev','commodity'):
        cur=db.execute(f'SELECT * FROM {name}'); fields=[d[0] for d in cur.description]
        save_csv(out/f'{name}.csv',[dict(r) for r in cur],fields)
    metrics=dict(as_of=as_of.isoformat(),kev_scope='bundled public extract' if kev_path is None else 'user supplied catalog',
        public_commodity_rows=len(raw['commodity']),public_kev_rows=len(kev),synthetic_assets=len(raw['assets']),
        synthetic_events=len(logs),synthetic_alerts=len(tables['alerts']),
        open_findings=db.execute('SELECT count(*) FROM risk_queue').fetchone()[0],
        high_priority=db.execute("SELECT count(*) FROM risk_queue WHERE priority='High'").fetchone()[0])
    db.commit(); target=sqlite3.connect(out/'analytics.sqlite'); db.backup(target); target.close(); db.close()
    manifest={k:{'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(raw[k])} for k,p in paths.items()}
    (out/'manifest.json').write_text(json.dumps({'inputs':manifest,'metrics':metrics,'generated_at_utc':datetime.now(timezone.utc).isoformat()},indent=2))
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2))
    from .report import render
    render(out,metrics)
    return metrics


def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,default=ROOT/'output'); p.add_argument('--kev',type=Path)
    p.add_argument('--as-of',type=date.fromisoformat,default=date(2026,12,11)); a=p.parse_args()
    print(json.dumps(run(ROOT,a.out,a.kev,a.as_of),indent=2))

if __name__=='__main__': main()
