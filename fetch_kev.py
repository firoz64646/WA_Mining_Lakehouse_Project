"""Download public CISA catalog from its official GitHub mirror (no secrets)."""
import argparse, csv, io, hashlib, json
from pathlib import Path
from urllib.request import urlopen, Request
URL='https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.csv'
FIELDS={'cveID','vendorProject','product','dateAdded','dueDate','knownRansomwareCampaignUse'}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,default=Path('data/downloads/kev.csv')); a=p.parse_args()
    with urlopen(Request(URL,headers={'User-Agent':'WA-mining-portfolio/1.0'}),timeout=45) as r:
        blob=r.read(20_000_001)
    if len(blob)>20_000_000: raise ValueError('Unexpected feed size')
    reader=csv.DictReader(io.StringIO(blob.decode('utf-8-sig')))
    if not FIELDS.issubset(reader.fieldnames or []): raise ValueError('Unexpected KEV schema')
    if not list(reader): raise ValueError('Empty KEV feed')
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_bytes(blob)
    print(json.dumps({'file':str(a.out),'sha256':hashlib.sha256(blob).hexdigest(),'source':URL},indent=2))
if __name__=='__main__': main()
