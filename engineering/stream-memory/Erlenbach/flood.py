from events import *
from scipy.optimize import least_squares
from scipy.special import logsumexp
ev=d.groupby('ev',sort=False)
f=pd.DataFrame({'period':ev.period.first(),'when':ev.Date.first(),'end':ev.Date.last(),'count':ev.size(),'M':ev.QbCP.sum()*60,'Qmean':ev.Qo.mean(),'Qs':ev.Qo.first(),'Qp':ev.Qo.max(),'Qe':ev.Qo.last(),'Qmin':ev.Qo.min()})
for col in models:f[col]=ev[col].sum()*60
f['prevQe']=f.groupby('period').Qe.shift(1)
f['prevQs']=f.groupby('period').Qs.shift(1)
f['prevQp']=f.groupby('period').Qp.shift(1)
f['prevM']=f.groupby('period').M.shift(1)
f['prevSEA']=f.groupby('period').Qbtot.shift(1)
f['gap']=(f.when-f.groupby('period').end.shift(1)).dt.total_seconds()/3600
f['year']=f.when.dt.year
f['ratio']=f['prevM']/f['prevSEA']
f['geomean']=(f.Qs*f.Qe)**.5
f['avgQe']=f.groupby('period').Qe.transform(lambda s:s.shift(1).ewm(alpha=.5).mean())
f['avgQs']=f.groupby('period').Qs.transform(lambda s:s.shift(1).ewm(alpha=.5).mean())
G=ev.ngroup().values
nt=len(f)
L=np.log(d.Qo.values)
def integral(p):return np.log(60*np.bincount(G,np.exp(p*L)))
y=np.log(f.M.values)
def F(param,keys,poly):
 v=param[0]+integral(param[1]) if poly else param[0]+np.log(60*f['count'].values)
 for k,c in zip(keys,param[(2 if poly else 1):]):v+=c*np.log(f[k].values)
 return v
def learn(keys,ii,poly=True):
 keys=keys.split()
 b=least_squares(lambda a:(F(a,keys,poly)-y)[ii],[0]+([3] if poly else [])+[0]*len(keys),max_nfev=80).x
 return F(b,keys,poly),b
def metrics(yy,ii):
 r=yy[ii]-y[ii]
 return np.array([abs(r).mean(),np.mean(r*r)**.5,np.mean(r),np.mean(np.abs(r)<np.log(2)),np.sum(np.exp(yy[ii]))/np.sum(np.exp(y[ii]))])
complete=f.prevQe.notna().values
A=(f.period=='A').values&complete
B=(f.period=='B').values&complete
if __name__=='__main__':
 for k in ['', 'prevQe','avgQe','prevQp','prevQs','prevQe prevQp','ratio','ratio prevQe','Qs','Qe','geomean','Qs prevQe','Qs Qe','Qmean Qp','prevQe gap','count','Qp','avgQe Qs','prevQe Qs Qp','Qe Qp Qs']:
  pred,b=learn(k,A)
  oof=pred.copy()
  for yr in f.year[A].unique():
   i=A&(f.year==yr).values
   oof[i]=learn(k,A&~i)[0][i]
  print('%18s'%k,np.round(metrics(oof,A)[:2],3),np.round(b,2))
