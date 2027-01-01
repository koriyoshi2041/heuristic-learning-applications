from history import *
import pandas as pd
from scipy.linalg import cholesky,solve_triangular
# Scan frequency uniformly, ~4 samples per first-to-last phase cycle
freq=np.linspace(.1,.5,1+int(np.ceil(np.ptp(t)*.4*4)))
n=len(t);dist=t[:,None]-t[None,:];night=np.floor(t)
bins=(night[:,None]==np.unique(night)).astype(float)
M=design();B=M[:,:4]
Z=np.stack([np.cos(2*np.pi*(t-t0)[:,None]*freq),np.sin(2*np.pi*(t-t0)[:,None]*freq)],axis=-1)
def kernel(model):
 a=np.array([.75,1.16,1.85,1.75])[s]
 if model=='dev':cov=np.exp(-.5*(dist/50.)**2-2*np.sin(np.pi*dist/38.)**2)
 elif model=='move':
  cov=.6*np.cos(2*np.pi*dist/39)*np.exp(-.5*(dist/32.)**2)+.4*np.cos(4*np.pi*dist/36.)*np.exp(-.5*(dist/24.)**2)
 elif model=='fast':
  cov=np.exp(-.5*(dist/17.)**2-3*np.sin(np.pi*dist/36.)**2)
 else:raise ValueError
 return a[:,None]*a*cov+np.diag(1/w**2)+.55**2*(bins@bins.T)
def simulate(seed,model,N=512,K=.51):
 rng=np.random.default_rng(seed)
 # Re-use orbital trend and measured low-pass activity. No observed RV residual is ever added.
 drift=B@fit(f0)[0][:4]
 C=cholesky(kernel(model),lower=True)
 null=drift[:,None]+C@rng.standard_normal((n,N))
 period=rng.uniform(2,10,N);phase=rng.uniform(-np.pi,np.pi,N)
 wave=np.cos((t[:,None]-t0)*(2*np.pi/period)+phase)
 return np.column_stack([null,null+K*wave,y]),period
def proj(A):
 return np.eye(A.shape[0])-A@np.linalg.pinv(A)
def transform(method,world='dev'):
 if method=='D12':
  return proj(w[:,None]*M)*w
 if method=='night':
  weight=w/np.sqrt((bins@bins.T).sum(1))
  return proj(weight[:,None]*M)*weight
 if method.startswith('smooth'):
  r=float(method[6:]);x=np.exp(-.5*(dist/r)**2)
  x/=x.sum(1)[:,None]
  return (np.eye(n)-x)@transform('night')
 if method in ['GP','oracle','local']:
  K=kernel('dev' if method=='GP' else world) if method!='local' else np.diag(w**-2)+.5*(bins@bins.T)+2*np.exp(-.5*(dist/5)**2)
  R=solve_triangular(cholesky(K,lower=True),np.eye(n),lower=True)
  return proj(R@B)@R
 raise ValueError(method)
def detect(method,a,world='dev'):
 A=transform(method,world)
 v=A@a;v/=np.linalg.norm(v,axis=0)
 z=(A@Z.reshape(n,-1)).reshape(n,-1,2)
 q=z[:,:,0];q/=np.linalg.norm(q,axis=0)
 b=z[:,:,1];b-=q*np.sum(q*b,axis=0);b/=np.linalg.norm(b,axis=0)
 power=(q.T@v)**2+(b.T@v)**2
 peak=power.argmax(0)
 return power.max(0),freq[peak],power[:,-1]
def evaluate(method,a,per,world='dev',threshold=None):
 power,best,actual=detect(method,a,world)
 m=len(per);null=power[:m];planet=power[m:2*m];ok=abs(best[m:2*m]-1/per)<1/np.ptp(t)
 if threshold is None:threshold=np.quantile(null,.99)
 # also show performance at test-null quantile for retrospective ROC comparison
 matched=np.quantile(null,.99)
 return dict(method=method,threshold=threshold,false_alarm=(null>threshold).mean(),recovered=(ok&(planet>threshold)).mean(),top=ok.mean(),matched=(ok&(planet>matched)).mean(),observed_period=1/best[-1],observed_tail=(1+np.sum(null>=power[-1]))/(m+1)), np.column_stack([per,1/best[:m],null,1/best[m:2*m],planet,ok]),actual
if __name__=='__main__':
 a,p=simulate(174,'dev',768)
 rows=[]
 for k in ['D12','night','smooth1.5','smooth2.5','smooth4','smooth6','local','GP']:
  r,b,real=evaluate(k,a,p);rows.append(r);print(k,*(round(r[q],4) for q in ['threshold','recovered','top','observed_period','observed_tail']),flush=True)
 pd.DataFrame(rows).to_csv('results/dev.csv',index=False)
