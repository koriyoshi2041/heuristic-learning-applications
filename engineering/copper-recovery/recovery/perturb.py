"""Read-off stress test; use fixed local peaks shifted by at most 2 s, 10 s block offsets and per-panel offsets."""
import numpy as np,pandas as pd
from scipy.optimize import least_squares
d=pd.read_csv('fig22.csv')
T=np.array([f.dT_K.values for _,f in d.groupby('panel')])
idx=T.argmax(axis=1)
def compute(T,peaks,window):
 P=T[np.arange(3),peaks];Y=T[np.arange(3)[:,None],peaks[:,None]+np.arange(1,151)]
 h=np.arange(1,151);E=np.median(T[:,-window:],axis=1)
 Z=(Y-E[:,None])/(P-E)[:,None]
 out=[]
 for j in range(3):
  z=Z[np.arange(3)!=j].mean(axis=0)
  def solve(n):
   def func(v):
    a=v[0];b=v[1] if n==0 else n
    return np.exp(-(h/a)**b)-z
   res=least_squares(func,[55.,2.] if n==0 else [55.],bounds=([1.,.25],[500.,6.]) if n==0 else ([1.],[500.]))
   return res.x[0],res.x[1] if n==0 else n
  for n in (0,1,2):
   a,b=solve(n);r=1-np.exp(-(h/a)**b)
   for m in [30,35,40,45,50,60]:
    t=r[:m];y=Y[j];p=P[j]
    base=np.clip(p+t@(y[:m]-p)/(t@t),0,p)
    err=abs(y[m:]-p-r[m:]*(base-p)).mean()
    out.append([j,n,m,a,b,base,err])
 return np.array(out)
q=compute(T,idx,20)
r=pd.DataFrame(q,columns='j n sec tau shape floor mae'.split())
r.to_csv('power.csv',index=False)
print(r.groupby(['sec','n']).mae.mean().unstack().round(3))
print(r[(r.n==0)&(r.sec==40)])
rng=np.random.default_rng(228)
def change():
 offset=rng.uniform(-1,1,(3,1))
 u=rng.uniform(-1,1,(3,21)).repeat(10,axis=1)[:,:T.shape[1]]
 return compute(T+offset+u,idx+rng.integers(-2,3,3),rng.choice([10,20,40]))
v=np.stack([change() for _ in range(200)])
vals=[]
for n in [0,1,2]:
 for m in [30,35,40,45,50,60]:
  e=v[:,(q[:,1]==n)&(q[:,2]==m),-1].mean(1)
  vals.append([n,m,*np.quantile(e,[.025,.5,.975])])
p=pd.DataFrame(vals,columns='n sec p025 median p975'.split());print(p[p.sec==40]);p.to_csv('perturb.csv',index=False)
