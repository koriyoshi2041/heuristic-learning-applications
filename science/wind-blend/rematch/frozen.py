"""No current wind or verification field is passed to a forecasting routine."""
from pathlib import Path
import os,sys,numpy as np,csv
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from uncertainty import interval
os.chdir(base)
def blur(x):
 return .5*x+.125*(np.roll(x,1,-2)+np.roll(x,-1,-2)+x[:,:,:,np.r_[1:32,31]]+x[:,:,:,np.r_[0,0:31]])
def pair(now,old,z):
 x=now-z;l=old-z;b=blur(x);d=blur(l)
 return z+.78*b+.2*d+.56*(x-b)+.24*(l-d)
def independent(d,weights):
 return d['climate']+sum(d[k]*w for k,w in weights.items())
def read_inputs(year):
 sources=[np.load(f'../data/{year}_240_10m_{c}_component_of_wind.npz') for c in 'uv']
 prior=[np.load(f'../data/{year}_10m_{c}_component_of_wind_features.npz') for c in 'uv']
 t=sources[0]['t'];lat=sources[0]['lat'].astype(float);land=prior[0]['land'].astype(float)
 z=np.stack([r['clim'] for r in prior],axis=1).astype(float)
 def from_file(k):
  return np.stack([f[k] for f in sources],axis=1).astype(float)
 def stored(k,lag=0):
  a=np.load(f'data/{k}{year}_240_{lag}.npz')
  assert np.array_equal(a['t'],t) and np.all(a['dates']==t-np.timedelta64(lag,'h'))
  return a['x'].transpose(1,0,2,3).astype(float)
 d={'climate':z,'G':from_file('G2' if year==2020 else 'G4')-z,'P':from_file('P')-z}
 for k in ['I','H','V','B'] if year==2020 else ['I','H','W']:
  q=stored(k)-z;missing=~np.isfinite(q).all(axis=(1,2,3));q[missing]=d['G'][missing];d[k]=q
 d['I12']=stored('I',12)-z
 if year==2020:
  n=np.load('data/upper_N_1000.npz')
  assert np.array_equal(n['t'],t)
  x=.85*n['x'].astype(float)
  d['N']=(x-z)*(1-land)
  d['rotation']=np.stack([-x[:,1],x[:,0]],1)*np.sign(lat)*(1-land)
 return d,t,lat
def solve(year):
 d,t,lat=read_inputs(year)
 assert not (set(d)&{'E','X','R','A','C','F','now','lag14'})
 weights={'I':.49,'I12':.09,'G':.105,'P':.085,'H':.035}
 if year==2020:weights.update(V=.04,B=.04,N=.12,rotation=.02)
 else:weights.update(W=.03)
 results={'no_leader':independent(d,weights)}
 # Single-model correction, no additional models
 raw=[np.load(f'../data/{year}_240_10m_{c}_component_of_wind.npz') for c in 'uv']
 k='C' if year==2020 else 'F';lag=12 if year==2020 else 6
 f=np.load(f'data/{k}{year}_240_{lag}.npz')
 assert np.all(f['dates']+np.timedelta64(lag,'h')==t)
 current=np.stack([v['C'] for v in raw],axis=1).astype(float) if k=='C' else np.load('data/F2022_240_0.npz')['x'].transpose(1,0,2,3).astype(float)
 prev=f['x'].transpose(1,0,2,3).astype(float)
 prev[~f['valid']]=current[~f['valid']]
 results['single']=pair(current,prev,d['climate'])
 results[k]=current
 if k=='F':results['A']=np.stack([v['A'] for v in raw],axis=1).astype(float)
 return t,lat,results
def score(year):
 if year=='new':
  a=np.load('data/new_times.npz')
  f,p,z=[a[k].astype(float) for k in ['F','F6','clim']]
  t,lat,out=a['t'],a['lat'].astype(float),{'single':pair(f,p,z),'F':f}
  truth=a['E'].astype(float)
 else:
  t,lat,out=solve(year)
  truth=np.stack([np.load(f'../data/{year}_240_10m_{c}_component_of_wind.npz')['E'] for c in 'uv'],axis=1)
 w=np.broadcast_to(np.cos(np.deg2rad(lat)),(64,32));w=w/w.sum()
 loss={k:np.einsum('tcij,ij->t',(x-truth)**2,w) for k,x in out.items()}
 np.savez_compressed(f'results/frozen{year}.npz',t=t,**loss)
 for key in loss:
  for b in ['C','A','F']:
   if b in loss and key!=b:
    yield [year,key,np.sqrt(loss[key].mean()),b,np.sqrt(loss[b].mean()),*interval(t,loss[key],loss[b])]
if __name__=='__main__':
 with open('results/frozen.csv','w') as f:
  w=csv.writer(f);w.writerow(['year','rule','RMSE','vs','opponent_RMSE','delta','lo','hi','win'])
  for year in [2020,2022,'new']:w.writerows(score(year))
