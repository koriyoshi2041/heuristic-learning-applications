"""Annual cycles estimated prior to development, and initialization-only deviations."""
import numpy as np,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def harmonics(t):
 phase=2*np.pi*((t-np.datetime64('2000-01-01T00'))/np.timedelta64(1,'h'))/(365.2425*24)
 a=phase[:,None]*np.arange(1,5)
 return np.column_stack([np.ones(len(t)),np.sin(a),np.cos(a)])
def build():
 h=np.load('data/history.npz');tt=h['t'];xx=h['x'].reshape(len(tt),-1); print(tt[0],tt[-1])
 until=np.datetime64('2018-01-01')
 # Per UTC hour and grid cell.
 c=np.empty_like(xx);w={}
 for j in range(4):
  i=np.arange(j,len(tt),4);tr=i[(tt[i]<until)&(tt[i]>=np.datetime64('2000-01-01'))]
  coef=np.linalg.pinv(harmonics(tt[tr]))@xx[tr]
  c[i]=harmonics(tt[i])@coef;w[str(j)]=coef
 np.savez('data/cycles.npz',land=h['land'],**w)
 anom=xx-c
 for year in (2018,2020,2022):
  path=Path(f'data/{year}_240_2m_temperature.npz')
  if not path.exists(): continue
  d=np.load(path);i=np.searchsorted(tt,d['t']);assert np.array_equal(tt[i],d['t'])
  assert np.array_equal(xx[i].reshape(-1,64,32),d['X'])
  z=np.empty((len(i),64*32))
  for s in [0,1]:z[s::2]=harmonics(d['t'][s::2]+np.timedelta64(240,'h'))@w[str(i[s]%4)]
  features=dict(clim=z.reshape(-1,64,32),now=anom[i].reshape(-1,64,32))
  for n in (1,3,7,14,28):
   features[f'lag{n}']=(sum(anom[i-j] for j in range(4*n))/(4*n)).reshape(-1,64,32)
  np.savez(f'data/{year}_features.npz',land=h['land'],**features)
if __name__=='__main__':build()
