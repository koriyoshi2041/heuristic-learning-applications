# Sensitivity to matching tolerance, time gap and site.
import numpy as np,pandas as pd
out=[]
for s in ['Albula','Erlenbach']:
 p=pd.read_csv('memory_'+s+'.csv',index_col=0)
 a=p[p.test].copy()
 times=pd.to_datetime(a.index,format='mixed') if s=='Albula' else pd.DatetimeIndex(pd.to_datetime(pd.read_csv('events.csv',index_col=0).loc[a.index,'when']))
 # Previous expected mass follows the hydraulics calibrated on early observations
 ab=np.array([float(x) for x in pd.read_csv('memory.csv').query('site==@s and model=="static"').iloc[0].coefficients.split()])
 r=a.prevObs/(np.exp(ab[0])*a.prevSEA**ab[1])
 for ratio in [1.5,2,3]:
  for tol in [.025,.05,.1]:
   for gap in [1,7,14]:
    i,j=np.triu_indices(len(a),1)
    m=(abs(np.log(a.static.values[i]/a.static.values[j]))<=np.log(1+tol)) & ((times[j]-times[i])>=pd.Timedelta(days=gap)) & (abs(np.log(r.values[i]/r.values[j]))>=np.log(ratio))
    i=i[m]; j=j[m]
    I=np.where(r.values[i]>r.values[j],i,j)
    J=np.where(r.values[i]>r.values[j],j,i)
    idx=np.argsort(abs(np.log(a.static.values[I]/a.static.values[J])))
    used=set();lst=[]
    for u in idx:
     if I[u] in used or J[u] in used:continue
     used.update([I[u],J[u]]);lst.append([I[u],J[u]])
    if not lst:continue
    pairs=np.asarray(lst)
    z=a.iloc[pairs.ravel()].copy()
    z['pair']=np.repeat(np.arange(1,len(lst)+1),2)
    z['prevR']=r.loc[z.index]
    if (ratio,tol,gap)==(2,.05,1):z.to_csv('matched_'+s+'.csv')
    ratios=z.obs.values[::2]/z.obs.values[1::2]
    out.append([s,ratio,tol,gap,len(lst),sum(ratios>1),np.mean(ratios>1),np.median(ratios)])
m=pd.DataFrame(out,columns='site contrast tol gap n wins rate median'.split())
m.to_csv('matching.csv',index=False)
print(m[(m.contrast==2)&(m.tol==.05)].round(3))
print(m.groupby('site')['rate'].agg(['min','max']))
