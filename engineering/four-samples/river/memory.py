"""Residual retention on disjoint 5-min blocks and phase test at Otemma."""
import numpy as np, pandas as pd, hashlib,pathlib,subprocess
from scipy.optimize import minimize_scalar
def paired_gain(err,block):
 assert np.isfinite(err).all()
 groups=np.unique(block,return_inverse=True)[1].ravel()
 n=groups.max()+1
 N=np.random.default_rng(42).multinomial(n,[1/n]*n,size=20000)
 sims=(N@np.bincount(groups,weights=err))/(N@np.bincount(groups))
 return [n,err.mean(),*np.quantile(sims,[.025,.975])]
def get():
 p=pathlib.Path('beer.csv')
 if not p.exists():
  subprocess.run(['curl','-fsSL','--retry','3','https://www.envidat.ch/dataset/0894fa5c-5174-402c-99c4-23b10bb15024/resource/f3448762-eb7a-4757-8374-3dc924329af7/download/envidat-repository-data.csv','-o',str(p)],check=True)
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='af42030bd78edd126ab7096e264ab6c603e1a012fe5ae905bf70d2baaadda880'
 a=pd.read_csv(p,usecols=['date','discharge','bedload'],parse_dates=['date']).set_index('date')
 assert a.index.to_series().diff().iloc[1:].eq(pd.Timedelta(minutes=1)).all()
 return a
def minutes(a,span,threshold):
 b=a.resample(str(span)+'min').agg(Q=('discharge','mean'),low=('discharge','min'),M=('bedload','sum'),n=('bedload','size'))
 b=b[(b.low>0)&b.n.eq(span)].copy()
 # Separate high-flow periods by at least 6 h below threshold. Pair only within a continuous run above threshold.
 b=b[b.Q>=threshold].reset_index()
 dt=b.date.diff().dt.total_seconds()/60
 b['event']=(dt.fillna(1e9)>=360).cumsum()
 b['seg']=(dt!=span).cumsum()
 early=b.date.dt.year<2013
 b['X']=np.log(b.Q)
 b['Y']=np.log1p(b.M/span)
 # log1p allows empty blocks. Regression on a quadratic in logQ keeps identical current information.
 beta=np.polyfit(b.X[early],b.Y[early],2)
 b['B']=np.polyval(beta,b.X)
 b['E']=b.Y-b.B
 b['vol']=b.Q.cumsum()*span*60
 b['excess']=(b.Q-threshold).cumsum()*span*60
 rows=[];results=[]
 for m in [5,10,20,40,80,160]:
  if m<span:continue
  j=m//span
  tmp=b.shift(j)
  d=b.assign(old=tmp.E,qprev=tmp.X,t=m,vol=b.vol-tmp.vol,excess=b.excess-tmp.excess)
  d=d[(b.seg==tmp.seg)&(b.date.dt.year==tmp.date.dt.year)].copy()
  if d.empty:continue
  rows.append(d)
 c=pd.concat(rows,ignore_index=True)
 tr=c.date.dt.year<2013;te=~tr
 e=c.E.to_numpy();p=c.old.to_numpy()
 wt=1/c[tr].groupby('t').t.transform('size').values
 preds=dict(static=np.zeros(len(c)),hold=p)
 parameters=[]
 for model in ['t','vol','excess']:
  T=c[model].values.copy()
  def fun(k,ret=False):
   r=p*np.exp(-k*T)
   w=np.clip(np.dot(r[tr]*wt,e[tr])/max(1e-10,np.dot(r[tr]*wt,r[tr])),0,1)
   if ret:return w,w*r
   return wt@((e[tr]-w*r[tr])**2)
  k=min([0,minimize_scalar(fun,bounds=(0,0.2 if model=='t' else .04),method='bounded').x],key=fun)
  A,preds[model]=fun(k,True)
  parameters.append([span,threshold,model,A,k,np.log(2)/k if k>0 else np.inf])
 for tag in ['water','free','free2']:preds[tag]=np.zeros(len(c))
 for t in c.t.unique():
  for tag in ['water','free','free2']:
   h=c.t.eq(t).values
   X=c.X.values;Z=c.qprev.values
   f=np.c_[np.ones(len(X)),X,Z,X**2]
   if tag!='water':f=np.c_[f,p]
   if tag=='free2':f=np.c_[f,p**2,X*Z,Z**2,p*X,p*Z]
   preds[tag][h]=f[h]@np.linalg.lstsq(f[tr&h],e[tr&h],rcond=None)[0]
 errs={name:abs(q-e) for name,q in preds.items()}
 for t in c.t.unique():
  i=te&c.t.eq(t);j=tr&c.t.eq(t)
  if i.sum()<2:continue
  slope=lambda mask:p[mask]@e[mask]/(p[mask]@p[mask])
  gain=paired_gain((errs['static']-errs['t'])[i],c.event[i])
  results.append(dict(span=span,Qmin=threshold,lag=t,train=j.sum(),test=i.sum(),beta_train=slope(j),beta_test=slope(i),events=gain[0],gain=gain[1],lo=gain[2],hi=gain[3],**{k:val[i].mean() for k,val in errs.items()}))
 if span==5 and threshold==.25:
  for k,Y in preds.items():c[k+'_pred']=c.B+Y
  c.to_csv('min_preds.csv.gz',index=False)
 return pd.DataFrame(results),parameters
def phase(s):
 b=pd.read_csv('paired6h.csv',parse_dates=['clock'])
 b['X']=np.log(b[s+'_Q'])
 b['Y']=np.log(b[s+'_M'].where(b[s+'_M']>=b[s+'_floor']))
 b['seg']=(b.year.ne(b.year.shift())|b.X.isna()).cumsum()
 b['week']=b.clock.dt.dayofyear//7
 tr=b.year.eq(2020)
 def mask(j):return b.X.notna()&b.X.shift(j).notna()&b.Y.notna()&b.Y.shift(j).notna()&b.seg.eq(b.seg.shift(j))
 dx=[];dy=[]
 for j in [1,2,4,8]:
  sel=mask(j)&tr
  dx.extend(b.X.diff(j)[sel]);dy.extend(b.Y.diff(j)[sel])
 beta=np.dot(dx,dy)/np.dot(dx,dx)
 print(s,beta); assert np.isfinite(beta)
 b['z']=b.Y-beta*b.X
 vals=[]
 for j in range(1,17):
  sel=mask(j)&~tr
  e=b.z.diff(j)[sel]
  vals.append([s,beta,6*j,len(e),e.abs().mean(),(e**2).mean()/2])
 paired=[]
 for j in [4,8,12]:
  sel=mask(j)&mask(j-1)&mask(j+1)&~tr
  center=b.z.diff(j)[sel].abs()
  side=(b.z.diff(j-1)[sel].abs()+b.z.diff(j+1)[sel].abs())/2
  paired.append([s,6*j,len(center),center.mean(),side.mean(),*paired_gain(side-center,b.week[sel])])
 return vals,paired
if __name__=='__main__':
 ph,pr=zip(*[phase(s) for s in ['GS1','GS2']])
 pd.DataFrame(sum(ph,[]),columns='site beta hours n abs semi'.split()).to_csv('lag.csv',index=False)
 d=pd.DataFrame(sum(pr,[]),columns='site hours n center neighbors blocks gain lo hi'.split());print(d.round(4),flush=True);d.to_csv('phase.csv',index=False)
 a=pd.read_csv("highflow.csv.gz",index_col="date",parse_dates=["date"]) if pathlib.Path("highflow.csv.gz").exists() else get()
 rs,co=zip(*[minutes(a,s,q) for s,q in [(5,.25),(1,.25),(10,.25),(5,.15),(5,.4)]])
 p=pd.DataFrame(sum(co,[]),columns='span Qmin model A k half'.split());print(p.round(4));p.to_csv('min_half.csv',index=False)
 d=pd.concat(rs);d.to_csv('min_scores.csv',index=False)
 print(rs[0].round(4).to_string(index=False))
 print(d.groupby(['span','Qmin'])[['static','hold','t','vol','excess','water','free','free2']].mean().round(4))
