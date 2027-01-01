from data import *
def axis_cached(k):
 ts,ld,lat,lon=[axis(k,v) for v in ['time','prediction_timedelta','latitude','longitude']]
 return ts,ld,lat,lon
def wind(k,yr,lead=240,lag=0):
 v='10m_u_component_of_wind'
 ref=np.load(f'../data/{yr}_240_{v}.npz')
 ts,ld,lat,lon=axis_cached(k)
 dates=ref['t']-np.timedelta64(lag,'h')
 ii=np.searchsorted(ts,dates)
 assert np.array_equal(lat,ref['lat']) and np.array_equal(lon,ref['lon']), k
 valid=(dates>=ts.min())&(dates<=ts.max())
 assert np.array_equal(ts[ii[valid]],dates[valid]),k
 cj,ck,*_=M[k][v+'/.zarray']['chunks'];j,=np.where(ld==lead+lag)[0]
 print(k,yr,lead,lag,ts[0],ts[-1],ld[-1],valid.sum(),flush=True)
 out=np.full((2,len(dates),64,32),np.nan,dtype='float32')
 def obtain(task):
  r,g=task
  sel=np.flatnonzero((ii//cj==g)&valid)
  x=read(k,'10m_'+'uv'[r]+'_component_of_wind',f'{g}.{j//ck}.0.0')
  out[r,sel]=x[ii[sel]%cj,j%ck]
 jobs=[(r,g) for g in np.unique(ii[valid]//cj) for r in (0,1)]
 with f.ThreadPoolExecutor(12) as p:
  for i,_ in enumerate(p.map(obtain,jobs)):
   if i%200==0:print(k,i,len(jobs),flush=True)
 print(k,yr,lead,lag,np.isfinite(out[:,valid]).mean(),flush=True)
 np.savez_compressed(f'data/{k}{yr}_{lead}_{lag}.npz',x=out,dates=dates,t=ref['t'],valid=valid)
if __name__=='__main__':
 for param in sys.argv[1:]:
  k=param[0];args=list(map(int,param[1:].split('_')))
  try:wind(k,*args)
  except Exception as e:print(k,e,flush=True)
