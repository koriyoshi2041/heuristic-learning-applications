"""Fetch public WeatherBench 2 data, verify each original chunk with its own object checksum."""
import os,sys,threading,numpy as np,json,requests,concurrent.futures as f,time,base64,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'work/lib')
from numcodecs import get_codec
D={'G':'graphcast_v2/2018-','G2':'graphcast_v2/2020-','G4':'graphcast_v2/2022-','P':'pangu/2018-2022_0012_','A':'aurora/2022-','E':'era5/1959-2023_01_10-6h-','H':'hres/2016-2022-0012-','C':'gencast/2020-'}
urls={k:'https://storage.googleapis.com/weatherbench2/datasets/'+v+'64x32_equiangular_conservative'+('_mean' if k=='C' else '')+'.zarr/' for k,v in D.items()}
Path('data').mkdir(exist_ok=True)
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
M={k:json.loads(get(k,'.zmetadata'))['metadata'] for k in D}
def read(k,v,i):
 m=M[k][v+'/.zarray'];raw=get(k,v+'/'+i)
 return np.frombuffer(get_codec(m['compressor']).decode(raw) if m['compressor'] else raw,dtype=m['dtype']).reshape(m['chunks'])
def axis(k,v):
 m=M[k][v+'/.zarray'];n=m['shape'][0];c=m['chunks'][0]
 a=np.concatenate([read(k,v,str(i)) for i in range((n+c-1)//c)])[:n]
 if v=='time':
  u=M[k]['time/.zattrs']['units'];assert u.startswith('hours since ');a=np.datetime64(u.split('since ')[1],'h')+a.astype('timedelta64[h]')
 return a
def check(k):
 for v in ['time','prediction_timedelta','latitude','longitude']:
  if k=='E' and v=='prediction_timedelta':continue
  a=axis(k,v); print(k,v,a[:3],a[-2:],flush=True)
if __name__=='__main__' and len(sys.argv)==1:
 with f.ThreadPoolExecutor(8) as p:list(p.map(check,D))
def pack(year,models,lead=240,step=12,start='01-01T00',end='12-31T12',v='2m_temperature'):
 times=np.arange(np.datetime64(f'{year}-{start}'),np.datetime64(f'{year}-{end}')+np.timedelta64(1,'h'),np.timedelta64(step,'h'))
 kw=dict(t=times,lat=axis('E','latitude'),lon=axis('E','longitude'));jobs=[]
 for k in models+['E','X']:
  name='E' if k=='X' else k
  assert np.array_equal(kw['lat'],axis(name,'latitude')) and np.array_equal(kw['lon'],axis(name,'longitude'))
  tt=axis(name,'time');dates=times+np.timedelta64(lead if k=='E' else 0,'h')
  t=np.searchsorted(tt,dates);assert np.array_equal(tt[t],dates)
  meta=M[name][v+'/.zarray'];c=meta['chunks'][0];p=''
  if name!='E':
   j,=np.flatnonzero(axis(k,'prediction_timedelta')==lead);p='.'+str(j//meta['chunks'][1]);jj=j%meta['chunks'][1]
  kw[k]=np.full((len(t),64,32),np.nan,dtype=meta['dtype'])
  for i in np.unique(t//c):
   sel=np.flatnonzero(t//c==i);jobs.append((k,name,f'{i}{p}.0.0',sel,t[sel]%c,None if name=='E' else jj))
 def do(job):
  k,name,i,s,m,j=job;a=read(name,v,i)
  kw[k][s]=a[m] if j is None else a[m,j]
 with f.ThreadPoolExecutor(16) as pool:
  for i,_ in enumerate(pool.map(do,jobs)):
   if i%100==0: print(year,i,len(jobs),flush=True)
 for k in models+['E','X']:assert np.isfinite(kw[k]).all(), k
 np.savez_compressed(f'data/{year}_{lead}_{v}.npz',**kw)
if __name__=='__main__' and len(sys.argv)>1:
 for y in sys.argv[1:]:
  if y=='2018':pack(y,['G','P'])
  if y=='2020':pack(y,['G2','P','C'])
  if y=='2022':pack(y,['G4','P','A'],start='01-01T12',end='12-30T12')
