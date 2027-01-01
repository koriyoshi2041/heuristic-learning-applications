"""A follow-up forecast once 20-90 s past the peak is available. The held-out tail is withheld from both parameter estimates."""
from law import d,h,laws,np,pd,minimize_scalar
Y=[];P=[];ends=[]
for i,f in d.groupby('panel'):
 y=f.dT_K.values
 k=y.argmax()
 Y.append(y[k+1:k+151])
 P.append(y[k])
 ends.append(np.median(y[-20:]))
Y,P,ends=map(np.array,(Y,P,ends))
r=[];pred=[]
def estimate(y0,y,shape):
 weight=1-shape[:len(y)]
 base=np.clip(y0+weight@(y-y0)/(weight@weight),0,y0)
 return base,base+(y0-base)*shape
for i,g in enumerate('abc'):
 tr=np.arange(3)!=i
 y0=P[i]
 train=(Y[tr]-ends[tr,None])/(P[tr,None]-ends[tr,None])
 shapes={'empirical':(np.nan,train.mean(0))}
 for tag,F in laws.items():
  tau=minimize_scalar(lambda tau:np.mean((F(h/tau)-train)**2),bounds=(1,500),method='bounded').x
  shapes[tag]=(tau,F(h/tau))
 for m in [20,40,60,90]:
  early=Y[i,:m]
  models={'last':(np.nan,early[-1],np.full(150,early[-1]))}
  for tag,(tau,curve) in shapes.items():
   models['shared_'+tag]=(tau,*estimate(y0,early,curve))
  for tag,F in laws.items():
   def fun(tau):
    return np.mean((estimate(y0,early,F(h/tau))[1][:m]-early)**2)
   grid=np.geomspace(1,500,151)
   j=np.argmin([fun(t) for t in grid])
   tau=minimize_scalar(fun,bounds=(grid[max(0,j-1)],grid[min(j+1,len(grid)-1)]),method='bounded').x
   models['fresh_'+tag]=(tau,*estimate(y0,early,F(h/tau)))
  for tag,(tau,end,yp) in models.items():
   err=yp[m:]-Y[i,m:]
   r.append([g,m,tag,tau,end,ends[i],np.mean(abs(err)),np.mean(err),abs(end-ends[i])])
   if m in (40,60):
    pred.extend([[g,m,tag,t,T,Th] for t,T,Th in zip(h[m:],Y[i,m:],yp[m:])])
q=pd.DataFrame(r,columns='target sec model tau estimate end mae bias abs_plateau'.split())
q.to_csv('online.csv',index=False)
pd.DataFrame(pred,columns='target observed_sec model sec_after_peak y estimate'.split()).to_csv('online_preds.csv',index=False)
print(q.groupby(['model','sec']).mae.mean().unstack().round(2))
print(q[q.sec==60].pivot(index='model',columns='target',values='mae').round(2))
