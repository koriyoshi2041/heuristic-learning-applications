"""Floating-offset weighted periodogram, followed by local frequency refinement."""
import numpy as np,zipfile,io,os,csv
from pathlib import Path
from scipy.optimize import minimize_scalar
os.chdir(Path(__file__).resolve().parent)
def peg(k=3):
 x=np.loadtxt(f'data/peg{k}.tbl',comments=('|','\\'))[:,:3];x=x[x[:,0].argsort()]
 return np.c_[x,np.zeros(len(x))]
def proxima():
 z=zipfile.ZipFile('data/proxima.zip')
 u=np.loadtxt(io.BytesIO(z.read('data/RV/RVUVES.csv')),delimiter=',')
 h=np.loadtxt(io.BytesIO(z.read('data/RV/RVTERRA.csv')),delimiter=',')
 old=np.r_[np.c_[u,np.zeros(len(u))],h[h[:,3]==1]]
 return old[old[:,0].argsort()],h[h[:,3]==2]
def offsets(g):
 return (g[:,None]==np.unique(g)).astype(float)
def W(data,jitter=0,night=False):
 t,y,e,g=data.T
 if jitter=='equal':w=np.ones(len(y))
 else:w=1/(e*e+jitter**2)
 if night:
  k=np.floor(t).astype(int)+g.astype(int)*10_000_000
  _,ii,n=np.unique(k,return_counts=True,return_inverse=True)
  w=w/n[ii]
 return w/w.mean()
def profiled(y,w,X):
 # Weighted projection onto nuisance offsets.
 Q=np.linalg.qr(X*np.sqrt(w[:,None]),mode='reduced')[0]
 U=y*np.sqrt(w)
 return U-Q@(Q.T@U),Q
def scan(d,w,lo=2.,hi=200.,cycles=10,group=None,nout=12):
 t,y,_,g=d.T;t=t-t.min();span=t.max()
 if group is not None:g=group
 X=offsets(g);r,Q=profiled(y,w,X);sw=np.sqrt(w);base=r@r
 def score(f):
  phase=2*np.pi*f[:,None]*t
  A=np.cos(phase)*sw;B=np.sin(phase)*sw;A-=A@Q@Q.T;B-=B@Q@Q.T
  dot=lambda x,y:np.einsum('ij,ij->i',x,y)
  aa=dot(A,A);bb=dot(B,B);ab=dot(A,B);ar=A@r;br=B@r
  det=aa*bb-ab**2
  return (bb*ar**2+aa*br**2-2*ab*ar*br)/np.maximum(det,1e-18)/base
 grid=np.linspace(1/hi,1/lo,int(np.ceil((1/lo-1/hi)*span*cycles))+1)
 power=np.concatenate([score(grid[i:i+1024]) for i in range(0,len(grid),1024)])
 peaks=np.flatnonzero((power>=np.r_[-1,power[:-1]])&(power>=np.r_[power[1:],-1]))
 results=[]
 for i in peaks[np.argsort(-power[peaks])[:nout]]:
  res=minimize_scalar(lambda x:-score(np.array([x]))[0],bounds=(grid[max(0,i-1)],grid[min(len(grid)-1,i+1)]),method='bounded',options={'xatol':1e-13})
  results.append((1/res.x,-res.fun))
 return np.array(sorted(results,key=lambda a:-a[1]))
def fit(d,w,P,group=None):
 t,y,e,g=d.T;g=g if group is None else group
 X=offsets(g);a=2*np.pi*(t-t.min())/P
 A=np.c_[np.cos(a),np.sin(a),X];sw=np.sqrt(w)
 beta=np.linalg.lstsq(A*sw[:,None],y*sw,rcond=None)[0]
 return dict(P=P,K=np.linalg.norm(beta[:2]),T=t.min()+np.arctan2(beta[1],beta[0])*P/(2*np.pi),offsets=beta[2:],resid=y-A@beta)
def wave(m,t):return m['K']*np.cos(2*np.pi*(t-m['T'])/m['P'])
def evaluate(m,d,zero):
 t,y,e,g=d.T;p=wave(m,t)+zero
 return np.sqrt(np.mean((p-y)**2)),np.mean(abs(p-y)),np.corrcoef(y,p)[0,1]
def segment(t,gap):
 return np.r_[0,np.cumsum(np.diff(t)>gap)]
if __name__=='__main__':
 h=peg();h=h[h[:,0]<2449991.5]
 print('N dev',len(h))
 for n in [12,15,25,37]:
  tr=h[:n];te=h[n:];t=tr[:,0]
  for name,j,night,group in [('gls',0,False,None),('equal','equal',False,None),('night',0,True,None),('block',0,False,segment(t,45))]:
   w=W(tr,j,night);peaks=scan(tr,w,group=group);m=fit(tr,w,peaks[0,0],group)
   print(n,name,'P K',m['P'].round(6),m['K'].round(3),'peaks',peaks[:2].round(4).tolist(),'dev later',round(evaluate(m,te,m['offsets'].mean())[0],3) if len(te) else 'n/a')
