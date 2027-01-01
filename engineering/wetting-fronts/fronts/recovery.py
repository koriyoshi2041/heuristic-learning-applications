"""Reanalysis only. Lee et al Fig 22, temperatures digitised in the previous round."""
from locked import *
from scipy.optimize import brentq,minimize_scalar
import csv
from spread import save
from pathlib import Path
keys=list(models)+['Lorentz']
def law(u,m):
 if m=='Lorentz':return 1/(1+u*u)
 return curve(u,m)
def stats(y):
 for j in [0.5,0.1]:
  ix=np.flatnonzero(y<=j)
  if not len(ix):yield np.nan;continue
  k=ix[0];yield k-1+(y[k-1]-j)/(y[k-1]-y[k])
def norm(y,base):
 return (y-base)/(y[0]-base)
def closed():
 return {k:brentq(lambda x:law(x,k)-.1,1,8) for k in keys}
def traces():
 d=list(csv.DictReader(open('fig22.csv')))
 ss=list(csv.DictReader(open('matching.csv')))
 for j,panel in enumerate('abc'):
  f=np.array([[float(r['dT_K']),float(r['q_kW'])] for r in d if r['panel']==panel])
  T,Q=f[f[:,0].argmax():].T
  yield panel,T,Q,float(ss[j]['steadyK']),float(ss[j]['caption_kW'])
def shape():
 row=[];points=[];diag=[]
 for panel,T,Q,Tinf,Qinf in traces():
  areaHeatCapacity=.000524*2330*22.15/.0280855/1000 # kJ/(K m^2)
  storage=areaHeatCapacity*np.gradient(T)
  power=Q-storage
  for m in (10,20,40,'steady'):
   base=np.median(T[-m:]) if m!='steady' else Tinf
   qend=np.median(Q[-m:]) if m!='steady' else Qinf
   for key,y,B in [('T',T,base),('R',T/Q,base/qend),('H',power/T,qend/base)]:
    z=norm(y,B)
    h,t90=stats(z)
    x=np.arange(len(z))/h
    keep=(x>1)&(x<=3)
    ratio=t90/h
    sc=[np.mean(abs(z[keep]-law(x[keep],k))) if keep.any() else np.nan for k in keys]
    row.append([panel,key,m,B,h,t90,ratio,keep.sum(),*sc])
    if m==20:
     for t,r in enumerate(z):points.append([panel,key,t,x[t],r,*[law(x[t],k) for k in keys]])
  diag.append([panel,np.max(abs(storage)/Q),Q[0],np.median(Q[-20:]),np.median(T[-20:]),Tinf])
 save('shape.csv','panel variable window base half t90 ratio n '+' '.join(keys),row)
 save('trajectories.csv','panel variable time x y '+' '.join(keys),points)
 save('heat_balance.csv','panel maxStorageRatio qpeak qend Ttail Tsteady',diag)
 print('ratio',closed())
 print('shape',keys)
 for r in row:
  if r[2]==20: print(*r[:2],np.round(r[4:7],2),np.round(r[8:],4))
def refit():
 # Completely withhold the later temperature from the coefficient estimate. Time origin is the known peak.
 h=np.arange(1.,151.)
 obs=[t for _,t,q,tt,qq in traces()]
 z=np.array([(t[1:151]-np.median(t[-20:]))/(t[0]-np.median(t[-20:])) for t in obs])
 res=[];pr=[]
 for i,y in enumerate(obs):
  p=y[0]; y=y[1:151]
  for k in keys:
   learn=z[np.arange(3)!=i]
   half0=minimize_scalar(lambda s:np.mean((learn-law(h/s,k))**2),bounds=(.5,500),method='bounded').x
   for m in [20,40,60,90]:
    def solve(s,all=False):
     a=1-law(h/s,k);u=a[:m]
     B=np.clip(p+u@(y[:m]-p)/(u@u),0,p)
     pred=p+(B-p)*a
     return (B,pred) if all else np.mean((pred[:m]-y[:m])**2)
    grid=np.geomspace(.5,500,90)
    j=np.argmin([solve(s) for s in grid])
    half=minimize_scalar(solve,bounds=(grid[max(0,j-1)],grid[min(j+1,len(grid)-1)]),method='bounded').x
    for method,beta in [('two_train',half0),('local',half)]:
     B,pred=solve(beta,True)
     res.append(['abc'[i],method,k,m,beta,B,np.mean(abs(pred[m:]-y[m:])),np.mean(pred[m:]-y[m:])])
     if m==40:pr.extend([['abc'[i],method,k,t,a,b] for t,a,b in zip(h[m:],y[m:],pred[m:])])
 save('prefix.csv','panel mode key seconds half B mae bias',res)
 save('prefix_predictions.csv','panel mode key time obs pred',pr)
 for case in ['two_train','local']:
  for k in keys:
   vals=[r[-2] for r in res if r[1]==case and r[2]==k and r[3]==40]
   print(case,k,np.round(vals,3),round(float(np.mean(vals)),3))
if __name__=='__main__':shape();refit()
