from pathlib import Path
import pandas as pd, sqlite3, hashlib, json, argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
p=argparse.ArgumentParser(); p.add_argument('--kev',type=Path,default=P/'data/kev_excerpt.csv'); a=p.parse_args()
out=P/'outputs'; out.mkdir(exist_ok=True)
m=pd.read_csv(P/'data/mining.csv',dtype=str,keep_default_na=False); k=pd.read_csv(a.kev,dtype=str,keep_default_na=False)
assert m.commodity.is_unique and k.cveID.is_unique and len(k)>0
assert k.cveID.str.fullmatch(r'CVE-\d{4}-\d{4,}').all()
for c in ['dateAdded','dueDate']: k[c]=pd.to_datetime(k[c],format='%Y-%m-%d',errors='raise').dt.strftime('%Y-%m-%d')
assert (k.dueDate>=k.dateAdded).all()
assert k.knownRansomwareCampaignUse.isin(['Known','Unknown']).all()
rows=[]
for y in [2024,2025]:
 s=m[['commodity','unit','source_page',f'quantity_{y}',f'value_{y}']].copy(); s.columns=['commodity','unit','source_page','quantity','value_raw']; s['year_end']=y
 s['quantity']=pd.to_numeric(s.quantity,errors='raise'); s['value_aud']=pd.to_numeric(s.value_raw.replace('nfp',None),errors='raise').astype('Int64'); rows.append(s)
s=pd.concat(rows,ignore_index=True); assert (s.quantity>=0).all() and (s.value_aud.dropna()>=0).all(); assert not s.duplicated(['commodity','year_end']).any()
with sqlite3.connect(out/'analytics.db') as db:
 m.to_sql('bronze_mining',db,index=False,if_exists='replace'); k.to_sql('silver_kev',db,index=False,if_exists='replace'); s.to_sql('silver_mining',db,index=False,if_exists='replace')
 v=pd.read_sql_query((P/'variance.sql').read_text(),db); v.to_sql('gold_variance',db,index=False,if_exists='replace')
 g=pd.read_sql_query('SELECT vendorProject AS vendor, COUNT(*) AS kev_count FROM silver_kev GROUP BY vendorProject ORDER BY kev_count DESC,vendor',db)
for name,df in [('silver_mining',s),('gold_variance',v),('gold_kev_vendor',g),('silver_kev',k)]: df.to_csv(out/f'{name}.csv',index=False)
fig,ax=plt.subplots(figsize=(10,6)); q=v.dropna(subset=['sales_change_pct']).sort_values('sales_change_pct'); ax.barh(q.commodity,q.sales_change_pct); ax.axvline(0,color='black'); ax.set_xlabel('Year-on-year sales value change (%)'); ax.set_title('WA selected commodities | FY2024–25 vs FY2023–24'); fig.tight_layout(); fig.savefig(out/'variance.png',dpi=160); plt.close(fig)
fig,ax=plt.subplots(figsize=(10,5)); q=g.head(12).sort_values('kev_count'); ax.barh(q.vendor,q.kev_count); ax.set_xlabel('CVE records in input (not incidents)'); ax.set_title('CISA KEV | '+('verified excerpt' if a.kev.name=='kev_excerpt.csv' else 'user-provided snapshot')); fig.tight_layout(); fig.savefig(out/'kev.png',dpi=160); plt.close(fig)
report={'mining_input_rows':len(m),'silver_mining_rows':len(s),'withheld_values':int(s.value_aud.isna().sum()),'kev_rows':len(k),'variance_flags':int(v.review_flag.sum()),'sha256':{str(f.name):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'data/mining.csv',a.kev]},'checks':'PASS','threshold_pct':20}
(out/'run_report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2)); print(v.to_string(index=False))
