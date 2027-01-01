import os,sys,threading,numpy as np,json,requests,concurrent.futures as f,time,base64,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)

from numcodecs import get_codec
D={'N':'neuralgcm_ens/2020-','F':'fgn/2022-','I':'ifs_ens/2018-2022-','B':'fuxi/2020-','J':'ifs_ens/2016-2024-','R':'era5-forecasts/2020-','K':'keisler/2020-','D':'neuralgcm_deterministic/2020-','V':'graphcast_hres_init_v2/2020-','W':'graphcast_hres_init_v2/2022-','H':'hres/2016-2022-0012-','U':'gencast/2020-','Y':'fgn/2022-','C':'gencast/2020-','A':'aurora/2022-'}
urls={k:'https://storage.googleapis.com/weatherbench2/datasets/'+v+'64x32_equiangular_conservative'+('_mean' if k in 'NFIJC' else '')+'.zarr/' for k,v in D.items()}
Path('data/urls.json').write_text(json.dumps(urls,indent=2))
local=threading.local()
def get(k,sub):
 path=Path('data')/(k+'.json' if sub=='.zmetadata' else k+'/'+sub)
 if not path.exists():
  path.parent.mkdir(parents=True,exist_ok=True)
  if not hasattr(local,'s'):local.s=requests.Session()
  for attempt in range(5):
   try:
    r=local.s.get(urls[k]+sub,timeout=20);r.raise_for_status()
    h=r.headers.get('x-goog-hash','')
    if 'md5=' in h:assert base64.b64encode(hashlib.md5(r.content).digest()).decode() in h
    path.write_bytes(r.content);break
   except Exception:
    if attempt==4:raise
    time.sleep(attempt+1)
 return path.read_bytes()
def meta(k):
 try:
  M[k]=json.loads(get(k,'.zmetadata'))['metadata']
  m=M[k];v='10m_u_component_of_wind'
  if v+'/.zarray' not in m: print(k,'MISSING', [i for i in m if 'wind' in i]);return
  a=m[v+'/.zarray'];print(k,a['shape'],a['chunks'],m[v+'/.zattrs']['_ARRAY_DIMENSIONS'],m['time/.zattrs']['units'],m['prediction_timedelta/.zattrs'].get('units'),flush=True)
 except Exception as e:print(k,e)
M={k:json.loads(Path('data/'+k+'.json').read_text())['metadata'] for k in D if Path('data/'+k+'.json').exists()}
if __name__=='__main__':
 with f.ThreadPoolExecutor(8) as p:list(p.map(meta,D))
def read(k,v,i):
 m=M[k][v+'/.zarray'];raw=get(k,v+'/'+i)
 return np.frombuffer(get_codec(m['compressor']).decode(raw) if m['compressor'] else raw,dtype=m['dtype']).reshape(m['chunks'])
def axis(k,v):
 m=M[k][v+'/.zarray'];n=m['shape'][0];c=m['chunks'][0]
 a=np.concatenate([read(k,v,str(i)) for i in range((n+c-1)//c)])[:n]
 if v=='time':
  u=M[k]['time/.zattrs']['units'];assert u.startswith('hours since ');a=np.datetime64(u.split('since ')[1],'h')+a.astype('timedelta64[h]')
 return a
