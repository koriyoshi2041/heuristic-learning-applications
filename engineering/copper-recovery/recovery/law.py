"""Exploratory prediction across the three Lee et al Fig 22 transients. Known peak and starting superheat, no final plateau input."""
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
d=pd.read_csv('fig22.csv')
h=np.arange(1.,151.)
laws={'one':lambda s:np.exp(-s),'two':lambda s:(1+s)*np.exp(-s),'area':lambda s:np.exp(-s*s),'ramp':lambda s:np.maximum(0,1-s)}
pred=[];scores=[]
for ref in ['first','first3','first5','fixed20','tail_diagnostic']:
 z=[];B=[];P=[]
 for panel,f in d.groupby('panel'):
  y=f.dT_K.to_numpy()
  i=y.argmax()
  b={'first':y[0],'first3':np.median(y[:3]),'first5':np.median(y[:5]),'fixed20':20,'tail_diagnostic':np.median(y[-20:])}[ref]
  B.append(b);P.append(y[i])
  z.append((y[i+1:i+151]-b)/(y[i]-b))
 z=np.array(z)
 for j,label in enumerate('abc'):
  tr=np.arange(3)!=j
  u=z[tr]
  transfer={'hold':(np.nan,np.ones_like(h)),'baseline':(np.nan,np.zeros_like(h)),'mean_curve':(np.nan,u.mean(axis=0))}
  for model,F in laws.items():
   tau=minimize_scalar(lambda t:np.mean((F(h/t)-u)**2),bounds=(1,500),method='bounded').x
   transfer[model]=(tau,F(h/tau))
  for model,(tau,zp) in transfer.items():
   y=B[j]+(P[j]-B[j])*z[j]
   ph=B[j]+(P[j]-B[j])*zp
   if ref=='first3':
    pred.extend([[label,model,t,T,Th] for t,T,Th in zip(h,y,ph)])
   e=abs(y-ph)
   scores.append([ref,label,model,tau,P[j],B[j],e.mean(),e[:60].mean(),e[60:].mean(),np.sqrt(np.mean(e**2)),np.mean(ph-y)])
r=pd.DataFrame(scores,columns='ref target model tau peak baseline mae first60 rest90 rmse bias'.split())
r.to_csv('scores.csv',index=False)
pd.DataFrame(pred,columns='target model sec_after_peak y estimate'.split()).to_csv('preds.csv',index=False)
print(r[r.ref=='first3'].pivot(index='model',columns='target',values='mae').round(3))
print(r[r.ref=='first3'].query("target=='c'").round(3).to_string(index=False))
print(r.groupby(['ref','model']).mae.mean().unstack().round(3).to_string())
