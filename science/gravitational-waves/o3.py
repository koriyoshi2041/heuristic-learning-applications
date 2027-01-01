from source import *
def build():
 allcat={}
 for version in ['2.1','3']:
  u='https://gwosc.org/eventapi/json/GWTC-'+version+'-confident/'
  for d in json.loads(get(u,'cat'+version+'.json').read_text())['events'].values():
   k=d['commonName']
   if k[:4] in ('GW19','GW20'):allcat[k]=d
 Path('data/o3.json').write_text(json.dumps(allcat,indent=2))
 with f.ThreadPoolExecutor(6) as pool:
  pairs=list(pool.map(meta,list(allcat.values())))
  urls=sum([q for q in pairs if len(q)==2],[])
  paths=list(pool.map(lambda a:get(*a),urls))
  Path('data/o3_files.json').write_text(json.dumps([[u,k,hashlib.sha256(p.read_bytes()).hexdigest() if p else None] for (u,k),p in zip(urls,paths)],indent=2))
if __name__=='__main__':build()
