from climate import harmonics
import numpy as np,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def build(v):
 path=Path(f'data/history_{v}.npz')
 h=np.load(path);tt=h['t'];xx=h['x'].reshape(len(tt),-1)
 c=np.empty_like(xx);w={}
 for j in range(4):
  i=np.arange(j,len(tt),4);tr=i[(tt[i]<np.datetime64('2018-01-01'))&(tt[i]>=np.datetime64('2000-01-01'))]
  coef=np.linalg.pinv(harmonics(tt[tr]))@xx[tr]
  c[i]=harmonics(tt[i])@coef;w[str(j)]=coef
 anom=xx-c
 for year in (2018,2020,2022):
  path=Path(f'data/{year}_240_{v}.npz')
  if not path.exists(): continue
  d=np.load(path);i=np.searchsorted(tt,d['t']);assert np.array_equal(tt[i],d['t'])
  assert np.array_equal(xx[i].reshape(-1,64,32),d['X'])
  z=np.empty((len(i),64*32))
  for s in [0,1]:z[s::2]=harmonics(d['t'][s::2]+np.timedelta64(240,'h'))@w[str(i[s]%4)]
  features=dict(clim=z.reshape(-1,64,32).astype('f4'),now=anom[i].reshape(-1,64,32))
  for n in (3,7,14,28):
   features[f'lag{n}']=(sum(anom[i-j] for j in range(4*n))/(4*n)).reshape(-1,64,32)
  np.savez(f'data/{year}_{v}_features.npz',land=h['land'],**features)
def load(y,v):
 d=dict(np.load(f'data/{y}_240_{v}.npz'));d.update(np.load(f'data/{y}_{v}_features.npz'));d['G']=d[{2018:'G',2020:'G2',2022:'G4'}[y]];return d
def diagnose(v):
 d=load(2018,v);a=abs(d['lat']);b=d['land'];y=d['E'];z=d['clim'];D=y-z
 for r,m in [('global',b>=0),('tropics',(a<23.5)&(b>=0)),('mids',(a>=23.5)&(b>=0)),('ocean',b<.05),('land',b>.5)]:
  w=m*np.cos(np.deg2rad(a));w/=w.sum()
  avg=lambda x:np.dot(x.mean(0).ravel(),w.ravel())
  rm=lambda x:avg((x-y)**2)**.5
  print(v,r,'G P clim X',*[round(float(rm(d[k])),4) for k in ['G','P','clim','X']])
  for k in ['now','lag3','lag7','lag14','lag28']:
   x=d[k];s=avg(x*D)/avg(x*x);print(k,round(s,3),round(rm(z+s*x),4),end=' | ')
  print()
if __name__=='__main__':
 for v in sys.argv[1:]:build(v);diagnose(v)
