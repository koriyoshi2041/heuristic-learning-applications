"""Online state transfer. Four ages, one fitted law per station. Test targets never used to update the fit."""
import pandas as pd,numpy as np
from scipy.optimize import minimize_scalar
from pathlib import Path
sites=['Albula','Avancon','Erlenbach']
hs=[1,2,4,8]
def raw(site):
 d=pd.read_csv(site+'.csv',parse_dates=['time'])
 if site=='Erlenbach':
  d['time']=pd.to_datetime(d.end)
 return d
def prep(d,site,base='capacity'):
 good=(d.X>0).values
 ok=good&(d.y>0).values
 a=d.early.values
 t=(d.time-d.time.iloc[0]).dt.total_seconds().values/86400
 x=np.log(np.where(good,d.X,1))
 y=np.log(np.where(ok,d.y,1))
 # Break the path at missing hydraulics, the start of an event series or incomplete windows.
 gid=np.cumsum((~good)|d.segment.ne(d.segment.shift()).values)
 u=x if site!='Erlenbach' else x-np.log(d.n.values)
 v=np.cumsum(np.abs(np.diff(u,prepend=u[0])))
 dose=np.cumsum(np.where(good,d.X,0))/np.median(d.X[good&a])
 series=[]
 for h in hs:
  tgt=np.arange(h,len(d)); src=tgt-h
  keep=ok[tgt]&ok[src]&(gid[tgt]==gid[src])
  tgt=tgt[keep];src=src[keep]
  series.append(pd.DataFrame(dict(t=tgt,j=src,h=h)))
 r=pd.concat(series,ignore_index=True)
 i,j=r.t.values,r.j.values
 tr=a[i];te=~tr
 Z=np.c_[np.ones(len(x)),x]
 if base=='quadratic':Z=np.c_[Z,x**2]
 if base=='volume':
  Z=np.c_[Z,np.log(d.volume),np.log(d.peak)]
 if base=='season':
  phase=2*np.pi*d.time.dt.dayofyear/365.25
  Z=np.c_[Z,np.sin(phase),np.cos(phase)]
 if base=='spline':
  Z=np.c_[Z,*[np.maximum(0,x-q) for q in np.quantile(x[ok&a],[.20,.40,.60,.80])]]
 tr0=ok&a
 coef=np.linalg.lstsq(Z[tr0],y[tr0],rcond=None)[0]
 ref=Z@coef
 e=y-ref
 event=np.ones_like(t)
 r=r.assign(date=d.time.values[i],prior=d.time.values[j],block=d.block.values[i],train=tr,y=y[i],yp=y[j],x=x[i],xp=x[j],b=ref[i],bp=ref[j],e=e[i],ep=e[j],days=t[i]-t[j],swing=v[i]-v[j],endgap=abs(u[i]-u[j]),dose=dose[i]-dose[j])
 assert r.days.min()>0
 return r,coef
def decay(r,cost,tr):
 target,past=r.e.values[tr],r.ep.values[tr]
 groups=r.h.values[tr];w=1./np.bincount(groups)[groups]
 c=cost[tr]
 def err(k,full=False):
  z=np.exp(-k*c)*past
  amp=np.clip((w*target)@z/max(1e-30,(w*z)@z),0.,1.)
  if full:return amp
  return (w@(target-amp*z)**2)
 grid=np.r_[0,np.logspace(-6,3,100)]
 m=np.argmin([err(k) for k in grid])
 ans=minimize_scalar(err,bounds=(grid[max(0,m-1)],grid[min(m+1,len(grid)-1)]),method='bounded',options={'xatol':1e-9})
 k=min([0,ans.x],key=err);amp=err(k,True)
 return amp*np.exp(-k*cost),amp,k
def train(r):
 tr=r.train.values;ep=r.ep.values
 params=[]
 names=['h','days','swing','endgap','dose']
 if 'stress' in r:names+=['stress','quiet','excess']
 f={'static':r.b.values,'persist':r.yp.values,'hold':r.b.values+ep,'tot23':r.yp.values+(2/3)*(r.x.values-r.xp.values)}
 for name in ['flat']+names:
  cost=np.zeros(len(r)) if name=='flat' else r[name].values.astype(float)
  g,amp,k=decay(r,cost,tr)
  f[name+'_law']=r.b.values+g*ep
  params.append([name,amp,k])
 for name in ['ARX','change','fixedlag','swingARX','ridge','fit_ratio']:
  f[name]=np.full(len(r),np.nan)
 for h in hs:
  ids=(r.h.values==h)
  sub=r[ids]; a=sub.train.values
  y,x,xp,yp,b,ep1,ph=[sub[k].values for k in ['y','x','xp','yp','b','ep','swing']]
  dx=x-xp
  f['fixedlag'][ids]=b+np.clip(ep1[a]@(y-b)[a]/max(1e-20,ep1[a]@ep1[a]),0,1)*ep1
  f['fit_ratio'][ids]=yp+dx[a]@(y-yp)[a]/max(1e-20,dx[a]@dx[a])*dx
  for label,F in [('ARX',np.c_[x,xp,yp]),('change',np.c_[dx,yp]),('swingARX',np.c_[x,xp,yp,ph,ph*ep1]),('ridge',np.c_[x,xp,yp,ph,x**2,xp**2,yp**2,x*xp,x*yp,xp*yp,ph*ep1])]:
   z=(F-F[a].mean(0))/np.maximum(1e-12,F[a].std(0))
   reg=10 if label=='ridge' else 0
   co=np.linalg.lstsq(np.r_[z[a],np.sqrt(reg)*np.eye(z.shape[1])],np.r_[y[a]-y[a].mean(),np.zeros(z.shape[1])],rcond=None)[0]
   f[label][ids]=y[a].mean()+z@co
 return f,params
def evaluate():
 res=[];co=[];files=[]
 for s in sites:
  d=raw(s)
  for base in ['capacity','quadratic','spline','season']+(['volume'] if 'volume' in d else []):
   r,beta=prep(d,s,base)
   f,p=train(r)
   for k,amp,dec in p:co.append([s,base,k,amp,dec,*beta])
   r=r.assign(site=s,**f);r=r[~r.train]
   if base=='capacity':files.append(r)
   joint=r.groupby('t').h.transform('count')==4
   for tag,frame in [('all',r),('common',r[joint])]:
    for h,z in frame.groupby('h'):
     for k in f:
      v=z[k]-z.y
      res.append([s,base,tag,h,k,len(z),abs(v).mean(),np.exp(z[k]).sum()/np.exp(z.y).sum(),(abs(v)<np.log(2)).mean()])
 a=pd.DataFrame(res,columns='site base scope h model n mae mass fact2'.split())
 a.to_csv('scores.csv',index=False)
 pd.DataFrame(co,columns='site base law amplitude decay a b c d e f'.split()).to_csv('coef.csv',index=False)
 pd.concat(files).to_csv('predictions_ln.csv',index=False)
 print(a.query("base=='capacity' and scope=='all'").pivot_table(index='model',columns='site',values='mae').round(4))
 print(a.query("base=='capacity' and scope=='all' and model in ['static','flat_law','h_law','days_law','swing_law','endgap_law','dose_law','ARX']").pivot(index=['site','h','n'],columns='model',values='mae').round(3).to_string())
if __name__=='__main__':evaluate()
