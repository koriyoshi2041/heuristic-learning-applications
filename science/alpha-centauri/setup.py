import numpy as np,csv,os
from scipy.optimize import minimize,minimize_scalar
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
data=np.loadtxt('data/rv.txt',skiprows=2);t=data[:,0];t0=t.mean();u=(t-t0)/365.25
s=np.r_[0,np.cumsum(np.diff(t)>50)]
assert len(t)==459 and np.all(data[:,-1]<=np.array([2.2,1.87,1.63,1.43])[s])
w=1/(1000*data[:,3]);y=data[:,1]*1000
low=data[:,9]-data[:,9].mean()
f0=np.array([39.7572,37.8394,36.7549])
def design(p=f0,fold=None):
 X=[np.ones(len(t)),u,u**2,low]
 for j,hs in enumerate([[1,2],[1,3,4],[1,2,3]],1):
  for h in hs:
   a=2*np.pi*(t-t0)*h/p[j-1]
   X.extend([(j==s)*np.sin(a),(j==s)*np.cos(a)])
 return np.array(X).T
def fit(p):
 X=design(p);b=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]
 return b,y-X@b
def joint(p):
 f=p[-1];X=np.column_stack([design(p[:3]),np.sin(2*np.pi*f*t),np.cos(2*np.pi*f*t)])
 b=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]
 return b,y-X@b
def profile():
 m=minimize(lambda p:np.sum((w*fit(p)[1])**2),f0,method='Nelder-Mead',options={'xatol':1e-9})
 n=minimize(lambda p:np.sum((w*joint(p)[1])**2),np.r_[m.x,.309],method='Nelder-Mead',options={'xatol':1e-10})
 b,r=joint(n.x)
 print('rotation',m.x,fit(m.x)[0][:4],'RMS',np.sqrt(np.mean(fit(m.x)[1]**2)))
 print('with planet',n.x[:3],1/n.x[3],np.linalg.norm(b[-2:]),'rms',np.sqrt(np.mean(r*r)))
 np.savetxt('results/reconstruction.csv',np.c_[t,s,y,fit(m.x)[1],r],delimiter=',',header='time,season,velocity,stellar_residual,stellar_planet_residual',comments='')
if __name__=='__main__':profile()
