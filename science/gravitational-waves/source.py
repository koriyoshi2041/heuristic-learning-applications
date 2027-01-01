from pathlib import Path
import os,requests,concurrent.futures as f,hashlib,json,time
os.chdir(Path(__file__).resolve().parent)
Path('data').mkdir(exist_ok=True)
def get(url,name):
 p=Path('data')/name
 if not p.exists():
  for i in range(3):
   try:
    r=requests.get(url,timeout=35);r.raise_for_status()
    if name.endswith('hdf5'):assert r.content[:4]==b'\x89HDF'
    else:json.loads(r.content)
    p.write_bytes(r.content);break
   except Exception as e:
    if i==2:print('failure',url,e,flush=True);return
    time.sleep(1+i)
 return p
base='https://gwosc.org/eventapi/json/GWTC-1-confident/'
cat=json.loads(get(base,'catalog.json').read_text())['events']
def meta(d):
 name=d['commonName'];url=d['jsonurl'];p=get(url,name+'.json')
 if not p:return []
 info=list(json.loads(p.read_text())['events'].values())[0];files=[]
 for item in info['strain']:
  if item['detector'] in ['H1','L1'] and item['duration']==32 and item['sampling_rate']==4096 and item['format']=='hdf5':
   files.append((item['url'],name+'-'+item['detector']+'.hdf5'))
 print(name,len(files),flush=True);return files
if __name__=='__main__':
 with f.ThreadPoolExecutor(6) as pool:
  urls=sum(pool.map(meta,list(cat.values())),[])
  urls.append(('https://gwosc.org/s/events/GW150914/GW150914_4_template.hdf5','reference.hdf5'))
  paths=list(pool.map(lambda a:get(*a),urls))
  Path('data/manifest.json').write_text(json.dumps([[u,k,hashlib.sha256(p.read_bytes()).hexdigest() if p else None] for (u,k),p in zip(urls,paths)],indent=2))
