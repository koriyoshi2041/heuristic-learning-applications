"""Two archived definitions of transport capacity. Reuse identical targets, time splits and history."""
from prepare import *
from past import *
def reduced(site):
 if site=='Albula':
  with zipfile.ZipFile('Albula.zip') as f:
   a=pd.read_csv(f.open(next(n for n in f.namelist() if n.endswith('.csv'))),sep=';',encoding='utf-8-sig')
  a.index=pd.to_datetime(a.Date,format='%d.%m.%Y %H:%M')
  g=a.resample('6h')
  return g.Qbred.sum()[g.size()==360].values*60
 l=[]
 with zipfile.ZipFile('Erlenbach.zip') as f:
  for n in sorted(k for k in f.namelist() if k.endswith('.csv')):
   l+=list(pd.read_csv(f.open(n)).groupby('Event').Qbred.sum().values*60)
 return np.array(l)
rows=[];out=[]
for s in ['Albula','Erlenbach']:
 d,A,ok,x,y=table(s);j=history(d,1)
 red=reduced(s)
 assert np.all(red>0) and len(red)==len(x)
 tr=A&(j>=0);te=~A&(j>=0)
 for name,z in [('tot',x),('red',np.log(red))]:
  b,(c,beta)=fit(y,z,tr)
  lam=lagfit(y-b,y[j]-b[j],tr)
  delta=z-z[j]
  alpha=lagfit(y-y[j],delta,tr)
  vol=np.log(d.volume.values)
  h=dict(original=z,local=b,prevbias=b+lam*(y[j]-b[j]),ratio1=y[j]+delta,ratio2_3=y[j]+2/3*delta,ratiofit=y[j]+alpha*delta,volume2_3=y[j]+2/3*delta+(vol-vol[j])/3,arx=fit(y,np.c_[z,z[j],y[j]],tr)[0])
  for k,p in h.items():rows.append([s,name,k,alpha,beta,lam,*score(y[te],p[te])])
  out.append(pd.DataFrame(dict(site=s,stress=name,time=d.time,obs=y,prevY=y[j],prevX=z[j],**h))[te])
r=pd.DataFrame(rows,columns='site stress method alpha beta lam n MAE rms bias fact2 mass'.split());r.to_csv('stress_scores.csv',index=False)
pd.concat(out).to_csv('stress_preds_ln.csv',index=False)
print(r.pivot(index='method',columns=['site','stress'],values='MAE').round(4))
print(r.query('method=="ratio2_3"').round(3).to_string(index=False))
