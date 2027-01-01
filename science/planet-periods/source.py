import os,requests,concurrent.futures as pool,json,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
urls={f'peg{k}.tbl':'https://exoplanetarchive.ipac.caltech.edu/data/ExoData/0113/0113357/data/UID_0113357_RVC_00%d.tbl'%k for k in range(1,6)}
urls['proxima.zip']='https://static-content.springer.com/esm/art%3A10.1038%2Fnature19106/MediaObjects/41586_2016_BFnature19106_MOESM80_ESM.zip'
def read(k):
 p=Path('data')/k
 if not p.exists():
  r=requests.get(urls[k],timeout=45);r.raise_for_status();p.write_bytes(r.content)
 return [k,urls[k],hashlib.sha256(p.read_bytes()).hexdigest()]
with pool.ThreadPoolExecutor(6) as p:
 Path('data/sources.json').write_text(json.dumps(list(p.map(read,urls)),indent=2))
