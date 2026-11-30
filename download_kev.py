from pathlib import Path
from urllib.request import urlopen
import csv,io,hashlib,json,datetime
url='https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.csv'
p=Path(__file__).resolve().parent/'data'/'kev.csv'
with urlopen(url,timeout=60) as response: data=response.read()
reader=csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
assert {'cveID','vendorProject','dateAdded','dueDate'}.issubset(reader.fieldnames or [])
rows=list(reader); assert rows and len({r['cveID'] for r in rows})==len(rows)
p.write_bytes(data)
meta={'url':url,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':len(rows),'sha256':hashlib.sha256(data).hexdigest()}
p.with_suffix('.json').write_text(json.dumps(meta,indent=2)); print(meta)
