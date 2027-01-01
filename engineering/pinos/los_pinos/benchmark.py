from verify import *
import hashlib,os
from sklearn.ensemble import ExtraTreesRegressor
from scipy.optimize import least_squares
def make_data():
 d=p.reset_index(names='row').copy()
 assert d.date.is_monotonic_increasing
 d['test']=d.date>='2022'
 d['day']=d.date
 d['M']=d.bflux_avg
 d['X']=d.shearstress
 d['ok']=d.M.gt(0)&d.X.gt(0)
 d['run']=(~(d.ok&d.day.eq(d.day.shift())&d.ok.shift(fill_value=False))).cumsum()
 d=d[d.ok].copy()
 assert d.groupby('test').size().tolist()==[978,978]
 return d
def blocks(d,n):
 g=d.groupby('run').cumcount()//n
 a=d.groupby(['run',g.rename('block')]).agg(M=('M','mean'),X=('X','mean'),row=('row','first'),n=('M','size'),day=('day','first'),test=('test','first')).reset_index(drop=False)
 return a.loc[a.n.eq(n)].reset_index(drop=True)
def make_pairs(d,n=1,lag=1,mode='raw'):
 h=blocks(d,n)
 if mode=='plateau':
  ids=(h['run'].ne(h['run'].shift())|h.M.ne(h.M.shift())).cumsum()
  h=h.groupby(ids).agg(M=('M','first'),X=('X','mean'),row=('row','first'),n=('M','size'),day=('day','first'),test=('test','first'),run=('run','first')).reset_index(drop=True)
 prev=h.groupby('run')[['X','M','row']].shift(lag)
 if mode=='closed':
  # Last plateau whose change has already been observed by the end of the preceding sample.
  changed=h.M.ne(h.M.shift())&h.run.eq(h.run.shift())
  prev=prev.where(changed).groupby(h.run).ffill().groupby(h.run).shift(1)
 for k in ['X','M','row']:h['prev'+k]=prev[k]
 return h.dropna(subset=['prevM']).reset_index(drop=True)
def models(d,label):
 h=d.copy()
 z,x,pz,px=np.log(h[['M','X','prevM','prevX']].values).T
 tr=~h.test.values
 te=~tr
 def fit(*v):
  X=np.column_stack([np.ones_like(x),*v])
  b=np.linalg.lstsq(X[tr],z[tr],rcond=None)[0]
  return X@b,b
 static,b=fit(x)
 res=z-static
 prev=pz-(b[0]+b[1]*px)
 lam=(prev[tr]@res[tr])/(prev[tr]@prev[tr])
 m={'static':(static,b),'twoStep':(static+lam*prev,[*b,lam]),'persistence':(pz,[]),'prevOnly':fit(pz),'hydro':fit(x,px),'mass':fit(x,pz),'ARX':fit(x,pz,px),'quad':fit(x,pz,px,x*x,pz*pz,px*px,x*pz,x*px,pz*px),'fullRatio':(static+prev,b)}
 dx=x-px
 b0=dx[tr]@(z[tr]-pz[tr])/(dx[tr]@dx[tr])
 m['delta']=(pz+b0*dx,[b0])
 m['delta3']=fit(pz,dx)
 def dyn(c):return c[0]+c[1]*x+c[2]*(pz-c[0]-c[1]*px)
 c=least_squares(lambda c:(dyn(c)-z)[tr],[0.,1.,.25],bounds=([-100,0,0],[100,10,1])).x
 m['joint']=dyn(c),c
 A=np.column_stack([x,px,pz,pz-px])
 m['ET']=ExtraTreesRegressor(n_estimators=150,min_samples_leaf=4,random_state=42,n_jobs=1).fit(A[tr],z[tr]).predict(A),[]
 if 'PSD' in h:m['seismic']=fit(x,h.PSD.values)
 groups,idx=np.unique(h.day.values[te],return_inverse=True)
 W=np.random.default_rng(174).multinomial(len(groups),[1/len(groups)]*len(groups),10000)
 e0=np.abs(m['twoStep'][0][te]-z[te])
 rows=[]
 for key,(hat,coeff) in m.items():
  h[key]=np.exp(hat)
  e=np.abs(hat[te]-z[te])
  lo,hi=np.quantile(W@np.bincount(idx,weights=e-e0)/(W@np.bincount(idx)),[.025,.975])
  rows.append([label,key,int(tr.sum()),int(te.sum()),len(groups),e.mean(),np.mean(np.bincount(idx,weights=e)/np.bincount(idx)),np.exp(hat[te]).sum()/np.exp(z[te]).sum(),lo,hi,*(list(coeff[:4])+[np.nan]*(4-len(coeff[:4])))])
 h.to_csv(label+'.csv',index=False,float_format='%.12g')
 return rows
def hydro():
 d=full.copy()
 d['day']=d.date
 d['test']=d.date>='2021-08'
 d['row']=np.arange(len(d))
 d['ok']=d.bflux_avg.gt(0)&d.discharge.gt(0)&d.shearstress.ge(3)
 d['run']=(~(d.ok&d.day.eq(d.day.shift())&d.ok.shift(fill_value=False)&d.datetime_utc.diff().eq(pd.Timedelta(minutes=1)))).cumsum()
 d['M']=d.bflux_avg;d['X']=d.discharge
 return d[d.ok].copy()
def main():
 d=make_data()
 rows=[]
 for n,lag,mode,label in [(1,1,'raw','Pinos'),(1,2,'raw','lag2'),(1,5,'raw','lag5'),(1,10,'raw','lag10'),(1,20,'raw','lag20'),(3,1,'raw','block3'),(5,1,'raw','block5'),(10,1,'raw','block10'),(15,1,'raw','block15'),(30,1,'raw','block30'),(1,1,'closed','closed'),(1,1,'plateau','plateau')]:
  h=make_pairs(d,n,lag,mode);rows+=models(h,label)
 h=make_pairs(d)
 h['PSD']=p.PSD_30_80.values[h.row.values]
 rows+=models(h.dropna(subset=['PSD']),'PSD')
 for j in [1,5]:
  rows+=models(make_pairs(hydro(),j),'timestamp'+str(j))
 out=pd.DataFrame(rows,columns='set model train test days MAEln dayMAE massratio low high c0 c1 c2 c3'.split())
 out.to_csv('metrics.csv',index=False)
 print(out.pivot(index='set',columns='model',values='MAEln').round(3))
 print(out.loc[out.model.eq('twoStep')].round(3))
 print(out.loc[out.set.eq('Pinos')].round(3).to_string(index=False))
if __name__=='__main__':main()
