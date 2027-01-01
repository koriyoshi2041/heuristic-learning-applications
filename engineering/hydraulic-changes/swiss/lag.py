"""Each row needs only one historic sediment measurement. Controls share time support."""
import pandas as pd,numpy as np
from pathlib import Path
from scipy.optimize import minimize_scalar
def load(s):
 return pd.read_csv(s+'.csv',parse_dates=['time','end'])
def history(d,h):
 lookup={(a,b):k for k,(a,b) in enumerate(zip(d.series,d.step))}
 return np.array([lookup.get((a,b-h),-1) for a,b in zip(d.series,d.step)])
def fit(y,x,tr):
 c=np.linalg.lstsq(np.column_stack((np.ones(len(y)),x))[tr],y[tr],rcond=None)[0]
 return np.column_stack((np.ones(len(y)),x))@c,c
def lagfit(cur,prv,tr):
 return cur[tr]@prv[tr]/max(1e-100,prv[tr]@prv[tr])
def score(y,h):
 r=h-y
 return [len(r),abs(r).mean(),np.mean(r*r)**.5,np.mean(r),np.mean(np.abs(r)<np.log(2)),np.exp(h).sum()/np.exp(y).sum()]
def shrink(e,ep,tr,cost):
 def result(k):
  sig=np.exp(-k*cost)*ep
  a=np.clip(lagfit(e,sig,tr),0,1)
  return a*sig,a
 def obj(k):return np.mean((result(k)[0][tr]-e[tr])**2)
 best=min([0.,12.,minimize_scalar(obj,bounds=(0,12),method='bounded').x],key=obj)
 pred,a=result(best)
 return pred,a,best
def measure(site):
 d=load(site);A=d.early.values;X=np.log(d.X.values);Y=np.log(d.y.values)
 p=history(d,1)
 ref,b=fit(Y,X,A&(p>=0));e=Y-ref
 w1=lagfit(e,e[p],A&(p>=0))
 common=np.logical_and.reduce([history(d,h)>=0 for h in [1,2,3,4,6,8]])
 if site=='Albula':
  steps=[1,2,3,4,6,8,12,16,20,28,40,56,84]
 else:steps=[1,2,3,4,5,6,7,8,9,10,12,16,20,24,28,40]
 out=[];pr=[];fields=[]
 for h in steps:
  j=history(d,h)
  tr=A&(j>=0);te=~A&(j>=0)
  if tr.sum()<10 or te.sum()<10:continue
  during=(d.segment.values==d.segment.values[j])
  dt=((d.time.values-d.end.values[j])/np.timedelta64(1,'h')).astype(float)
  DQ=np.abs(np.log(d.q.values/d.q.values[j]))
  U=np.cumsum(d.volume.values)
  dose=np.maximum(0,U-U[j])
  costs={'flow':DQ,'time':np.maximum(0,dt)/24.,'through':dose/np.median(dose[tr]),'peak':abs(np.log(d.peak.values/d.peak.values[j]))}
  w=lagfit(e,e[j],tr)
  models={'static':ref,'lag':ref+w*e[j],'fixed':ref+w1*e[j],'ARX':fit(Y,np.c_[X,Y[j],X[j]],tr)[0],
  'hydro':fit(Y,np.c_[X,X[j]],tr)[0],'persist':Y[j],'onlyPrevious':fit(Y,Y[j],tr)[0],'ARXq':fit(Y,np.c_[X,Y[j],X[j],np.log(d.q),np.log(d.q.values[j])],tr)[0]}
  for label,cost in costs.items():
   pred,a,k=shrink(e,e[j],tr,cost)
   models[label]=ref+pred
   fields.append([site,h,label,a,k])
  for scope,sel in [('all',te),('common',te&common),('continuous',te&during)]:
   if sum(sel)<5: continue
   for name,pred in models.items():
    out.append([site,h,scope,tr.sum(),w1,w,name,*score(Y[sel],pred[sel])])
  pr.append(pd.DataFrame(dict(site=site,h=h,when=d.time[te],prev=d.time.values[j][te],block=d.block[te],same=during[te],common=common[te],dQ=DQ[te],delay=dt[te],prev_res=e[j][te],current_res=e[te],y=Y[te],**{key:v[te] for key,v in models.items()})))
 r=pd.DataFrame(out,columns='site lag scope train w1 w model n MAE RMSE bias factor2 mass'.split())
 z=pd.concat(pr,ignore_index=True)
 print(site,b,w1)
 print(r.query('scope=="all"').pivot(index=['lag','n','w'],columns='model',values='MAE')[['static','fixed','lag','ARX','flow','peak','time']].round(3))
 print('weights',fields[:4])
 return r,z,pd.DataFrame(fields,columns='site lag model scale decay'.split())
if __name__=='__main__':
 tables=list(zip(*(measure(site) for site in ('Albula','Erlenbach'))))
 for tag,xx in zip(['lag_scores','lag_preds_ln','decay'],tables):
  pd.concat(xx,ignore_index=True).to_csv(tag+'.csv',index=False)
