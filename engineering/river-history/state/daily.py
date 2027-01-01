"""One-step and diurnal state estimates, simultaneous calibration on the previous season only."""
from state import *
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from scipy.optimize import minimize_scalar
def boot(gain,group):
 a=np.unique(group,return_inverse=True)[1]
 n=max(a)+1
 u=np.random.default_rng(1234).multinomial(n,[1/n]*n,10000)
 return [gain.mean(),*np.quantile((u@np.bincount(a,weights=gain))/(u@np.bincount(a)),[.025,.975])]
def fit(site):
 d=pd.read_csv('paired6h.csv',parse_dates=['clock'])
 d=d.assign(time=d.clock,X=d[site+'_water'],y=d[site+'_M'].where(d[site+'_M']>=d[site+'_floor']),early=(d.year==2020),segment=d.year,block=d.clock.dt.dayofyear//7)
 r,_=prep(d,site)
 tr=r.train.values
 dx=(r.x-r.xp).values; dy=(r.y-r.yp).values
 b=dx[tr]@dy[tr]/(dx[tr]@dx[tr])
 q=r[r.groupby('t').h.transform('count')==4].sort_values(['t','h'])
 a=q[q.h==1]
 T=a.train.values
 te=~T
 Y=a.y.values;X=a.x.values
 pred={};stats=[]
 XP=q.xp.values.reshape(-1,4);YP=q.yp.values.reshape(-1,4)
 dx=X[:,None]-XP
 A=YP+b*dx
 for k,h in enumerate(hs):
  pred['beta'+str(h)]=A[:,k]
  pred['lag'+str(h)]=YP[:,k]
 # Prior-state smoothing. One fixed weighted combination in log space and one learned on the previous season.
 p=A[:,0];day=A[:,2];gap=day-p
 w=np.clip(gap[T]@(Y-p)[T]/(gap[T]@gap[T]),0,1)
 pred['mix']=p+w*gap
 pred['half']=(p+day)/2
 pred['all']=A.mean(1)
 pred['median']=np.median(A,axis=1)
 pred['prev_mean']=YP.mean(1)
 for name,feat in [('ar',np.c_[X,XP,YP]),('one_day',np.c_[X,XP[:,[0,2]],YP[:,[0,2]]]),('onlymass',YP)]:
  f=np.c_[np.ones(len(X)),feat]
  pred[name]=f@np.linalg.lstsq(f[T],Y[T],rcond=None)[0]
  pred[name+'_ridge']=make_pipeline(StandardScaler(),Ridge(alpha=3)).fit(feat[T],Y[T]).predict(feat)
  pred[name+'_tree']=ExtraTreesRegressor(n_estimators=200,min_samples_leaf=3,random_state=26).fit(feat[T],Y[T]).predict(feat)
 g=pd.DataFrame(dict(site=site,date=a.date.values,block=a.block.values,train=T,y=Y,x=X,**{'xp'+str(h):XP[:,k] for k,h in enumerate(hs)},**{'yp'+str(h):YP[:,k] for k,h in enumerate(hs)},**pred))
 for key,val in pred.items():
  err=abs(val-Y)
  stats.append([site,T.sum(),te.sum(),b,w,key,err[T].mean(),err[te].mean(),np.exp(val[te]).sum()/np.exp(Y[te]).sum(),*boot((err-abs(pred['half']-Y))[te],g.block.values[te])])
 return g,stats
if __name__=='__main__':
 g,s=zip(*(fit(k) for k in ['GS1','GS2']))
 pd.concat(g).to_csv('daily_preds_ln.csv',index=False)
 a=pd.DataFrame(sum(s,[]),columns='site train test beta w model early mae mass half_gain lo hi'.split())
 a.to_csv('daily_scores.csv',index=False)
 print(a.pivot(index='model',columns=['site','train','test','beta','w'],values='mae').round(4))
