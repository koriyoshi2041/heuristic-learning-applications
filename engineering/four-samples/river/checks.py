"""Erlenbach diagnostics. All temporal models frozen before 2013. Match the targets and bound predictions below by zero."""
import pandas as pd,numpy as np
from scipy.optimize import minimize_scalar
from sklearn.ensemble import ExtraTreesRegressor
z=pd.read_csv('min_preds.csv.gz',parse_dates=['date'])
tr=z.date.dt.year<2013
a=z[tr];d=z[~tr].copy()
pars=np.polyfit(a.X,a.B,2)
print('Quadratic',pars)
np.savetxt('flow_abc.csv',pars[None,:],delimiter=',',header='a2,a1,a0',comments='')
# Durations estimated with and without each 6h-separated training cluster.
def half(data):
 q=data.assign(ex=data.old*data.E,xx=data.old**2,yy=data.E**2).groupby('t')[['ex','xx','yy']].mean()
 def fit(k):
  w=np.exp(-k*q.index.to_numpy())
  A=np.clip((w@q.ex)/((w*w)@q.xx),0,1)
  return np.sum(q.yy-2*A*w*q.ex+A*A*w*w*q.xx),A
 k=minimize_scalar(lambda v:fit(v)[0],bounds=(0,.2),method='bounded',options={'xatol':1e-11}).x
 return fit(k)[1],np.log(2)/k
t=pd.DataFrame([[i,*half(a[a.event!=i])] for i in sorted(a.event.unique())],columns=['drop','A','half'])
t.to_csv('drop.csv',index=False);print('train deletion',len(t),t.half.min(),t.half.max(), 'test refit diagnostic',half(d))
# Separate regression per time step. Compare current and previous Q with and without previous measurement.
for h,r in a.groupby('t'):
 j=d.t==h
 for tag,cols in [('treeQ',['X','qprev']),('treeH',['X','qprev','old'])]:
  b=ExtraTreesRegressor(n_estimators=80,min_samples_leaf=12,random_state=23).fit(r[cols],r.Y)
  d.loc[j,tag+'_pred']=b.predict(d.loc[j,cols])
d['raw_pred']=np.polyval(pars,d.qprev)+d.old
k=[col for col in d if col.endswith('_pred')]
d[k]=d[k].clip(lower=0)
d['common']=d.groupby('date').t.transform('size')==6
d['positive']=(d.raw_pred>1.e-6)&(d.Y>0)
d.to_csv('checks.csv.gz',index=False)
w=[]
for subset,sel in [('all',d.t>0),('matched',d.common),('positive',d.positive)]:
 g=d[sel]
 err=g[k].sub(g.Y,axis=0).abs().assign(t=g.t,event=g.event)
 by=err.groupby('t')[k].mean();by.columns=by.columns.map(lambda name: name if name=='t_pred' else name[:-5])
 b=by.assign(n=g.groupby('t').size()).reset_index()
 b.loc[len(b)]=dict(t=0,n=len(g),**by.mean().to_dict())
 print(subset,b[['n','t','raw','static','hold','t_pred','free2','treeQ','treeH']].round(4).to_string(index=False))
 w.append(b.assign(subset=subset))
pd.concat(w).to_csv('bounded.csv',index=False)
