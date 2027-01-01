from pathlib import Path
import subprocess,hashlib,zipfile,io
import numpy as np
import pandas as pd
root='https://www.envidat.ch/dataset/0387b6bb-a4f8-4e0d-87e0-6eff063422bd/resource/'
def get(site,suffix):
 p=Path(site+'.zip')
 if not p.exists():subprocess.run(['curl','-fsSL','--retry','3',root+suffix,'-o',str(p)],check=True)
 return p
def alb():
 p=get('Albula','a75f0380-edc9-4c6d-a08e-f73deba3bf71/download/albula-2016-1min_data.zip')
 with zipfile.ZipFile(p) as f:s=f.read('Albula-2016-1min_data/Albula-2016-1min_QbM.csv')
 assert hashlib.sha256(s).hexdigest()=='ab29e2173a55154d16303061480b2a92d71d1e1f5a4d4f2052bcc50011eb97fc'
 d=pd.read_csv(io.BytesIO(s),sep=';',encoding='utf-8-sig')
 d.index=pd.to_datetime(d.Date,format='%d.%m.%Y %H:%M')
 assert d.index.is_unique and len(d)==96361
 g=d.sort_index().resample('6h')
 a=pd.DataFrame(dict(X=g.Qbtot.sum()*60,y=g.Qb.sum()*60,q=g.Q.mean(),peak=g.Q.max(),n=g.size(),volume=60*g.Q.sum(),raw=g.SumGeo.sum()))
 a=a.loc[a.n==360].copy()
 a['end']=a.index+pd.Timedelta(hours=6)
 a['series']='AL';a['segment']=a.index.to_series().diff().ne(pd.Timedelta(hours=6)).cumsum()
 a['early']=a.index<'2016-07-01';a['block']=a.index.dayofyear//7
 a['step']=((a.index-a.index.min())/pd.Timedelta(hours=6)).astype(int)
 assert a.shape[0]==228 and (a[['X','y']]>0).all().all()
 a.index.name='time'
 return a.reset_index()
def erl():
 p=get('Erlenbach','94f81288-de72-4562-8ee0-e748208a280c/download/erlenbach-27-years-bedload-data.zip')
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='6059b1b80203049554b1a880be81174b4355b321a8b4980f9a889a77070c8be5'
 L=[]
 with zipfile.ZipFile(p) as f:
  for s,nm in zip('AB',sorted(x for x in f.namelist() if x.endswith('.csv'))):
   d=pd.read_csv(f.open(nm),parse_dates=['Date'])
   g=d.groupby('Event')
   a=pd.DataFrame(dict(time=g.Date.min(),end=g.Date.max(),X=g.Qbtot.sum()*60,y=g.QbCP.sum()*60,q=g.Qo.mean(),peak=g.Qo.max(),n=g.size(),volume=60*g.Qo.sum(),cal=g.k_isp.first(),series=s,segment=s,early=s=='A',block=g.Date.min().dt.year))
   assert a.time.is_monotonic_increasing and g.k_isp.nunique().max()==1
   a['step']=a.index
   if s=='B':
    for k in ['GP6','GP7','GP8','GP9','GP10','GP6to10']:a[k]=g[k].sum()
    a['raw']=a.GP6to10
    assert np.allclose(a.raw*a.cal*1.3475,a.y,rtol=1e-5)
   else:a['raw']=g.ImpH3.sum()
   L.append(a)
 a=pd.concat(L,ignore_index=True)
 assert len(a)==522 and (a[['X','y']]>0).all().all()
 return a
if __name__=='__main__':
 for loc,d in [('Albula',alb()),('Erlenbach',erl())]:
  d.to_csv(loc+'.csv',index=False)
  print(loc,len(d),d[['time','y','X','raw']].head(1))
