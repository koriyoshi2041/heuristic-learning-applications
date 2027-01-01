"""Sensitivity of the two-step comparison to window and dependence."""
import pandas as pd,numpy as np
out=[]
for loc in ['Albula3','Albula','Albula12','Albula24','Erlenbach']:
 p=pd.read_csv('memory_'+loc+'.csv',index_col=0)
 p=p[p.test]
 e=np.log(p.drop(columns=['test']).div(p.obs,axis=0)).abs()
 rng=np.random.default_rng(111)
 for width in ([3,7,14] if loc!='Erlenbach' else [1]):
  label=pd.to_datetime(p.index,format='mixed').dayofyear//width if loc!='Erlenbach' else pd.read_csv('events.csv',index_col=0).loc[p.index,'year']
  uniq,ix=np.unique(label,return_inverse=True)
  w=rng.multinomial(len(uniq),np.ones(len(uniq))/len(uniq),10000)
  for k in ['static','ARX','previousOnly','mass','calResidual','ET']:
   gain=e[k]-e.twoStep
   reps=w@np.bincount(ix,weights=gain)/(w@np.bincount(ix))
   out.append([loc,width,k,len(uniq),len(e),e[k].mean(),e.twoStep.mean(),gain.mean(),*np.quantile(reps,[.025,.975]),(gain>0).mean()])
r=pd.DataFrame(out,columns='site block other nblocks n otherMAE candidateMAE gain lo hi win'.split())
r.to_csv('twoStep.csv',index=False)
print(r[(r.site=='Albula')&(r.block==7)].round(4).to_string(index=False))
