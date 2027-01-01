"""Paired errors among capacity definitions on the Albula holdout period."""
import pandas as pd, numpy as np
d=pd.read_csv('stress_preds_ln.csv').query("site=='Albula'")
t=d[d.stress=='tot'].set_index('time');r=d[d.stress=='red'].set_index('time')
v=pd.read_csv('dynamics_preds_ln.csv').query("site=='Albula'").set_index('time')
assert t.index.equals(r.index) and v.index.equals(t.index)
x=pd.DataFrame(dict(group=v.block,obs=t.obs,red_1=r.ratio1,tot_23=t.ratio2_3,tot_old=t.prevbias,red_old=r.prevbias,red_fit=r.ratiofit,red_arx=r.arx,persist=t.prevY))
out=[]
for m in x.columns[3:]:
 a=abs(x.obs-x[m])-abs(x.obs-x.red_1)
 w=a.groupby(x.group)
 k=w.ngroups
 weights=np.random.default_rng(723).multinomial(k,np.ones(k)/k,10000)
 trials=(weights@w.sum().values)/(weights@w.size().values)
 out.append((m,k,a.mean(),*np.quantile(trials,[.025,.975]),(a>0).sum(),(w.mean()>0).sum()))
s=pd.DataFrame(out,columns='rival blocks gain lo hi wins blockwins'.split());s.to_csv('contrast.csv',index=False)
print(s.round(4))
