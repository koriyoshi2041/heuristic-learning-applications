from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import least_squares
from sklearn.ensemble import ExtraTreesRegressor
path=Path('../Albula') if Path('../Albula').is_dir() else Path('../swiss4')
sw=pd.read_csv("events.csv",index_col=0)
ab=pd.read_csv(path/'transfer6.csv',index_col=0)
rows=[]
for loc in ('Erlenbach','Albula','Albula3','Albula12','Albula24'):
 if loc=='Erlenbach':
  df=sw.dropna(subset=['prevM']).copy()
  z,X,pz,px=np.log(df[['M','Qbtot','prevM','prevSEA']].values).T
  t=(df.period=='A').values; groups=df.year.values
 else:
  span=int(loc[6:] or '6')
  import io,zipfile
  with zipfile.ZipFile(path/'0.zip') as a:
   d=pd.read_csv(io.BytesIO(a.read('Albula-2016-1min_data/Albula-2016-1min_QbM.csv')),sep=';',encoding='utf-8-sig')
  ts=pd.to_datetime(d.Date,format='%d.%m.%Y %H:%M')
  v=d.groupby(ts.dt.floor(f'{span}h'))
  e=pd.DataFrame(dict(n=v.size(),m=v.Qb.sum()*60,sea=v.Qbtot.sum()*60))
  e=e[e.n==span*60].copy()
  e['r']=(e.m/e.sea).shift()
  good=(e.index.to_series().diff()==pd.Timedelta(hours=span)) & (e.m>0)&(e.r>0)&np.isfinite(e.r)&(e.sea>0)
  df=e[good].copy()
  idx=df.index
  df['test']=idx>=pd.Timestamp('2016-07-01')
  z,X=np.log(df[['m','sea']].values).T
  if span==6: assert np.allclose(ab.m,df.m)
  px=np.log(d.groupby(ts.dt.floor(f'{span}h')).Qbtot.sum().loc[idx-pd.Timedelta(hours=span)].values*60)
  pz=np.log(df.r.values)+px
  t=~df.test.values; groups=(idx.dayofyear//7).values
 def ols(*features):
  x=np.column_stack([np.ones_like(z),*features])
  b=np.linalg.lstsq(x[t],z[t],rcond=None)[0]
  return x@b,b
 models0={'static':ols(X),'hydro':ols(X,px),'previousOnly':ols(pz),'mass':ols(X,pz),'diseq':ols(X,pz-px),'ARX':ols(X,pz,px),'quad':ols(X,pz,px,X*X,pz*pz,px*px,X*pz,X*px,pz*px)}
 H=pd.DataFrame(dict(X=X,pz=pz,px=px,d=pz-px))
 models0['ET']=(ExtraTreesRegressor(n_estimators=250,min_samples_leaf=4,random_state=42).fit(H[t],z[t]).predict(H),[])
 def dyn(b):return b[0]+b[1]*X+b[2]*(pz-b[0]-b[1]*px)
 b=least_squares(lambda b:(dyn(b)-z)[t],[0.,1.,.25],bounds=([-100,0,0],[100,10,1])).x
 models0['calResidual']=dyn(b),b
 coef=models0['static'][1]
 prevres=pz-(coef[0]+coef[1]*px)
 nowres=z-models0['static'][0]
 ar=prevres[t]@nowres[t]/(prevres[t]@prevres[t])
 models0['twoStep']=models0['static'][0]+ar*prevres,np.r_[coef,ar]
 pr=pd.DataFrame({k:np.exp(a) for k,(a,b) in models0.items()},index=df.index)
 pr['obs']=np.exp(z);pr['prevObs']=np.exp(pz);pr['SEA']=np.exp(X);pr['prevSEA']=np.exp(px)
 pr['test']=~t
 pr.to_csv('memory_'+loc+'.csv')
 rng=np.random.default_rng(200)
 uniq,ix=np.unique(groups[~t],return_inverse=True)
 W=rng.multinomial(len(uniq),[1/len(uniq)]*len(uniq),10000)
 err0=abs(models0['calResidual'][0][~t]-z[~t])
 for key,(pred,b) in models0.items():
  err=abs(pred[~t]-z[~t]);gain=W@np.bincount(ix,weights=err-err0)/(W@np.bincount(ix))
  lo,hi=np.quantile(gain,[.025,.975])
  mass=np.exp(pred[~t]).sum()/np.exp(z[~t]).sum()
  rows.append([loc,key,len(err),err.mean(),mass,lo,hi,' '.join(f'{x:.6f}' for x in b)])
out=pd.DataFrame(rows,columns='site model n MAEln massratio lo hi coefficients'.split())
out.to_csv('memory.csv',index=False)
print(out.round(3).to_string(index=False)[:2800])
