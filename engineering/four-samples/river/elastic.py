"""Group-held-out log elasticities and stratified local calibration, Hosseiny 2023."""
from base import *
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from scipy.optimize import minimize_scalar
x=ln(q)
u=ln(tau/m2)
r74=reck(m)
r75=reck(m2)
def sat(c):return x+1.25*ln(S)-np.logaddexp(0,2*(c-u))
def slope(X,Y):
 a=X-X.mean()
 return a@Y/(a@a)
def collect(n,ratio):
 rows=[];data={}
 for s in np.unique(sites):
  i=np.flatnonzero(s==sites)
  i=i[np.argsort(x[i],kind='stable')]
  X=x[i];Y=y[i];l=len(i)
  if l<n or np.ptp(X)<ln(ratio) or np.ptp(ln(S[i]))>1e-6 or np.ptp(ln(d84[i]))>1e-6:continue
  b=slope(X,Y)
  a=X-X.mean()
  v=((Y-Y.mean()-b*a)**2).sum()/(l-2)
  data[s]=i
  rows.append([s,groups[i[0]],l,b,v,a@a,v/(a@a),np.ptp(X),np.median(u[i]),np.median(X),ln(S[i[0]]),ln(d84[i[0]]),np.median(ln(d84[i]/d50[i])),np.median(ln(W[i])),slope(X,ln(W[i])),slope(X,r75[i]),slope(X,r74[i])])
 return pd.DataFrame(rows,columns='site group n b v ss se2 span log_r log_q S D84 grad W widen R75 R74'.split()),data
def predict(d,data,extra):
 geom='S D84 grad W'.split()
 feat=geom+'log_q span widen log_r'.split()
 for k in d.group.unique():
  tr=d.group!=k;te=~tr
  a=d[tr];wt=1/a.groupby('group').site.transform('size')
  wt/=wt.sum()
  z=a.sort_values('b').index
  b0=a.b.loc[z][wt.loc[z].cumsum()>=0.5].iloc[0]
  d.loc[te,'common']=b0
  variance=max(.01,wt@((a.b-wt@a.b)**2-a.se2)/(1-wt@wt))
  d.loc[te,'penalty']=wt@a.v/variance
  # re-estimate the saturation transition using training rivers only, intercept profiled out
  L=np.concatenate([data[h] for h in a.site])
  v=np.repeat(wt/a.n,a.n)
  def loss(c):
   err=(sat(c)-y)[L];err-=v@err
   return v@err**2
  c=minimize_scalar(loss,bounds=(-5,8),method='bounded').x
  d.loc[te,'log_c']=c
  d.loc[te,'saturation']=[slope(x[data[h]],sat(c)[data[h]]) for h in d.site[te]]
  for name,f0 in [('geometry',geom),('hydraulic',feat),('activity',['log_r']),('tree',feat)]:
   if name=='tree':
    fit=ExtraTreesRegressor(n_estimators=120,min_samples_leaf=4,random_state=447).fit(a[f0],a.b,sample_weight=wt)
   else:
    fit=make_pipeline(StandardScaler(),Ridge(alpha=10)).fit(a[f0],a.b,ridge__sample_weight=wt*len(a))
   d.loc[te,name]=fit.predict(d.loc[te,f0])
 return d
def boot(g):
 rng=np.random.default_rng(20279)
 i=rng.integers(len(g),size=(10000,len(g)))
 z=g.to_numpy()[i].mean(axis=1)
 return np.quantile(z,[.025,.975],axis=0)
def scores(err,tag,base):
 e=err.groupby('group').mean()
 z=e.sub(e[base],axis=0)
 u,v=boot(z)
 return pd.DataFrame(dict(tag=tag,n=len(err),groups=len(e),mae=e.mean(),vs=base,minus=z.mean(),lo=u,hi=v,wins=(z<0).sum())).rename_axis('model').reset_index()
def local(d,data,count=250):
 out=[];rng=np.random.default_rng(20270101)
 for t in d.itertuples():
  i=data[t.site]
  N=t.n; X=x[i];Y=y[i]
  for m0 in [2,4,8,12]:
   # Draw one from each ordered discharge stratum. Score the same complement for all fits.
   ids=np.column_stack([rng.choice(ii,count) for ii in np.array_split(np.arange(N),m0)])
   te=np.ones((count,N),bool);te[np.arange(count)[:,None],ids]=False
   A=X[ids];B=Y[ids]
   xa=A.mean(1,keepdims=True);ya=B.mean(1,keepdims=True)
   ss=((A-xa)**2).sum(1,keepdims=True)
   xy=((A-xa)*(B-ya)).sum(1,keepdims=True)
   bm=np.divide(xy,ss,out=np.full_like(ss,t.common),where=ss>1e-9)
   r=dict(group=t.group,site=t.site,samples=m0,same=int((ss<1e-9).sum()))
   def logerr(yhat):return np.abs(yhat-Y)[te].mean()
   for name,b0 in [('common',t.common),('hydraulic',t.hydraulic),('direct',bm),('blend',(xy+t.penalty*t.common)/(ss+t.penalty)),('hydro_blend',(xy+t.penalty*t.hydraulic)/(ss+t.penalty)),('direct_clip',np.clip(bm,0,6))]:
    r[name]=logerr(ya+b0*(X-xa))
   for name,h in [('R75',r75[i]),('R74',r74[i]),('saturation',sat(t.log_c)[i])]:
    r[name]=logerr(ya+h-h[ids].mean(1,keepdims=True))
   out.append(r)
 o=pd.DataFrame(out)
 o.to_csv('calibration_by_site.csv',index=False)
 tab=pd.concat([scores(g.drop(columns=['site','same','samples']),k,'common') for k,g in o.groupby('samples')])
 tab.to_csv('calibration.csv',index=False)
 print(tab.pivot(index='model',columns='tag',values='mae').round(4))
 print(o.groupby('samples').same.sum())
if __name__=='__main__':
 full=[]
 for n,Rmin in [(20,3),(10,2),(40,4)]:
  d,data=collect(n,Rmin)
  d=predict(d,data,True)
  d.to_csv('slope%d.csv'%n,index=False)
  cols=['common','R75','R74','saturation','geometry','hydraulic','activity','tree']
  e=d[cols].sub(d.b,axis=0).abs().assign(group=d.group)
  full.append(scores(e,str(n)+'_'+str(Rmin),'common'))
  print(n,d.n.sum(),d.b.quantile([.25,.5,.75]).to_list(),d.penalty.describe()[['min','mean','max']].to_list(),flush=True)
  print(full[-1].round(4),flush=True)
  if n==20:local(d,data)
 pd.concat(full).to_csv('elasticity.csv',index=False)
