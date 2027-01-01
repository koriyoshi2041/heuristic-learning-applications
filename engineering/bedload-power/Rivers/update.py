from anchor import *
from sat import solve,form
from sklearn.ensemble import HistGradientBoostingRegressor
import os
def latent(h,tr):
 r=y-h
 p=bysite(r,'mean')
 v=bysite((r-p)**2,'mean')*N/(N-1)
 w=weight[tr]**2
 moment=lambda a:np.average(a[tr],weights=w)
 return np.clip(moment(p*p-v/N)/moment(r*r),0,1)
def nested(k,tr,te):
 if k in specs:
  if k.startswith('GB'):
   d=design(features,Z,V) if k.endswith('rel') else features
   return HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=12,l2_regularization=5,random_state=2026).fit(d[tr],y[tr],sample_weight=weight[tr]**2*50).predict(d)
  return pred(k,tr,np.arange(len(Q)))[0]
 else:
  return form(solve(tr,k),k)
def evaluate(keys,seed=302):
 ind=anchor(A,seed=seed)
 p={}
 aa=[]
 for k in keys:
  h=0*y; z=0*y
  for j in range(7):
   tr=(df.fold!=j).values;te=~tr
   qh=nested(k,tr,te)
   h[te]=qh[te]
   z[te]=latent(qh,tr)
   aa.append([k,j,z[te][0]])
  p[k]=h
  p[k+'-100']=h+y[ind]-h[ind]
  p[k+'-shrink']=h+z*(y[ind]-h[ind])
 pd.DataFrame(aa,columns=['model','fold','w']).to_csv('w.csv',index=False)
 p=pd.DataFrame(p);p.to_csv('update_pred.csv',index=False)
 e=err(p,ind);print(e.round(4));e.to_csv('update_metrics.csv')
if __name__=='__main__':evaluate(['R74','R75','R75-scale','Power4','Power8','Eff4b','GB-rel','GB','Tq','Ups','Upsd','Us'])
