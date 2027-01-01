import requests,re,os,concurrent.futures as f,hashlib,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def get(path,url):
 p=Path(path)
 if not p.exists():
  r=requests.get(url,timeout=50);r.raise_for_status();p.write_bytes(r.content)
 print(p,p.stat().st_size,flush=True);return p
article=get('work/paper.html','https://www.nature.com/articles/s41586-019-1559-7')
patterns=re.findall(r'href="([^"]*MOESM[1-8]_ESM\.(?:xlsx|pdf))"',article.read_text());print(patterns[:1])
def load(url):
 p=get('data/'+url.split('/')[-1],url)
 assert p.read_bytes().startswith(b'PK') or p.read_bytes().startswith(b'%PDF')
 return url,hashlib.sha256(p.read_bytes()).hexdigest()
with f.ThreadPoolExecutor(6) as p:
 Path('data/urls.json').write_text(json.dumps(dict(p.map(load,patterns)),indent=2))
