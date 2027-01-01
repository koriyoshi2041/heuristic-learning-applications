"""Profile least squares jointly determines the rating curve and state relaxation. k>=0."""
from state import *
from scipy.optimize import minimize
def profile(r,z,law,kind):
 A=r.train.values; h=r.h.values
 y=r.y.values;yp=r.yp.values
 l=r.j.values;i=r.t.values
 cost=r[law].values if law!='fixed' else np.ones(len(y))
 scale=max(np.median(cost[A]),1e-9)
 c=cost/scale
 wt=(1/np.sqrt(np.bincount(h[A])[h]))[A]
 def fn(w,full=False):
  if kind=='decay':gate=np.exp(-w[0]*c)
  if kind=='damped':gate=np.exp(-w[0]*c-w[1])
  if kind=='anchored':gate=w[1]+(1-w[1])*np.exp(-w[0]*c)
  base=gate*yp;X=z[i]-gate[:,None]*z[l]
  b=np.linalg.lstsq(X[A]*wt[:,None],(y-base)[A]*wt,rcond=None)[0]
  pred=base+X@b
  if full:return pred,b
  return np.sum(((pred[A]-y[A])*wt)**2)
 if kind=='decay':
  grid=[0,.002,.01,.05,.1,.25,.5,1,2,5,10,25]
  idx=np.argmin([fn([k]) for k in grid])
  est=minimize_scalar(lambda k:fn([k]),bounds=(grid[max(0,idx-1)],grid[min(len(grid)-1,idx+1)]),method='bounded')
  p=min([[est.x],[0]],key=fn)
 else:
  fits=[minimize(fn,q,bounds=[(0,25),(0,1 if kind=='anchored' else 10)]) for q in [[.05,.4],[1.,.1]]]
  p=min(fits,key=lambda v:v.fun).x
 pred,b=fn(p,True)
 return pred,[p[0]/scale,*list(p[1:]),*b] if len(p)==2 else [p[0]/scale,None,*b]
def go():
 out=[];pr=[];coeff=[]
 for s in sites:
  data=raw(s)
  for base in ['capacity']+(['volume'] if 'volume' in data else []):
   r,_=prep(data,s,base)
   x=np.log(data.X.where(data.X>0,1))
   z=np.c_[np.ones(len(data)),x]
   if base=='volume':z=np.c_[z,np.log(data.volume.values),np.log(data.peak.values)]
   f,p=train(r)
   # Direct lag-by-lag alternatives with the full set of underlying hydraulic data.
   for name in ['direct','poly','shared_slope','direct_path']:
    f[name]=np.zeros(len(r))
   for h in hs:
    take=r.h.values==h; a=r.train.values[take]
    q=r[take];y=q.y.values
    I=z[q.t.values,1:];J=z[q.j.values,1:]
    v=np.c_[I,J,q.yp];v=(v-v[a].mean(0))/v[a].std(0)
    v2=np.c_[v,*[v[:,k]*v[:,l] for k in range(v.shape[1]) for l in range(k+1)]]
    for name,F,reg in [('direct',v,0),('poly',v2,10),('shared_slope',np.c_[I-J,q.yp],0),('direct_path',np.c_[v,q.swing,q.ep*q.swing],0)]:
     F=F-F[a].mean(0)
     co=np.linalg.lstsq(np.r_[F[a],np.sqrt(reg)*np.eye(F.shape[1])],np.r_[y[a]-y[a].mean(),np.zeros(F.shape[1])],rcond=None)[0]
     f[name][take]=y[a].mean()+F@co
   for kind in ['decay','damped','anchored']:
    for law in ['h','days','dose','endgap','swing']+(['fixed'] if kind=='decay' else []):
     name=kind+'_'+law
     f[name],p=profile(r,z,law,kind)
     coeff.append([s,base,name,*p])
   r=r.assign(**f);r=r[~r.train].copy()
   joint=r.groupby('t').h.transform('count')==4
   r=r.assign(site=s,common=joint,base=base)
   pr.append(r)
   for cohort,frame in [('all',r),('joint',r[joint])]:
    for h,z0 in frame.groupby('h'):
     for k in f:
      e=z0[k]-z0.y
      out.append([s,base,cohort,h,k,len(e),abs(e).mean(),np.exp(z0[k]).sum()/np.exp(z0.y).sum()])
 a=pd.DataFrame(out,columns='site base cohort h model n mae mass'.split())
 a.to_csv('relax_scores.csv',index=False)
 pd.DataFrame(coeff,columns='site base model k extra intercept logX logV logPeak'.split()).to_csv('relax_fit.csv',index=False)
 pd.concat(pr).to_csv('relax_preds_ln.csv',index=False)
 print(a[a.cohort=='all'].pivot_table(index='model',columns=['site','base'],values='mae').round(4).to_string())
if __name__=='__main__':go()
