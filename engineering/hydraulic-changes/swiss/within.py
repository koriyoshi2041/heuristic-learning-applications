from lag import *
import zipfile
def prepraw():
 out=[]
 with zipfile.ZipFile('Erlenbach.zip') as f:
  for i,n in enumerate(sorted(t for t in f.namelist() if t.endswith('.csv'))):
   a=pd.read_csv(f.open(n),parse_dates=['Date'])
   a['early']=i==0
   a['key']=a.Event+1000*i
   a['raw']=a['ImpH3' if i==0 else 'GP6to10']
   out.append(a[['Date','early','key','raw','QbCP','Qbtot','Qbred','k_isp']])
 a=pd.concat(out,ignore_index=True)
 a['run']=(a.Date.diff().ne(pd.Timedelta(minutes=1))|a.key.ne(a.key.shift())).cumsum()
 assert a.groupby('key').k_isp.nunique().max()==1
 a['mins']=a.groupby('run').cumcount()
 return a
def blocks(a,h):
 g=a.groupby(['run',a.mins//(60*h)])
 z=g[['raw','QbCP','Qbtot','Qbred']].sum()*60
 z['raw']/=60
 z['time']=g.Date.min();z['flood']=g.key.first();z['early']=g.early.first()
 z['ok']=(g.size()==h*60)&(z[['raw','QbCP','Qbtot','Qbred']]>0).all(axis=1)
 z=z.reset_index()
 take=(z.run==z.run.shift())&z.ok&(z.ok.shift(fill_value=False))
 y=np.log(z.QbCP.where(z.ok,1).to_numpy());p=np.roll(y,1);X=np.log(z.Qbtot.where(z.ok,1).to_numpy());R=np.log(z.Qbred.where(z.ok,1).to_numpy())
 tr=(take&z.early).values;te=(take&~z.early).values
 m=dict(prev=p)
 for xx,k in [(X,'tot'),(R,'red')]:
  v=np.roll(xx,1);dx=xx-v
  m[k+'_23']=p+2*dx/3;m[k+'_1']=p+dx
  if tr.sum()>4:
   m[k+'_fit']=p+lagfit(y-p,dx,tr)*dx
   b=fit(y,xx,tr)[0];e=y-b
   m[k+'_arx']=fit(y,np.c_[xx,v,p],tr)[0]
   m[k+'_static']=b
   m[k+'_memory']=b+lagfit(e,np.roll(e,1),tr)*np.roll(e,1)
   m[k+'_change']=fit(y,np.c_[dx,p],tr)[0]
 m['raw_tot23']=np.log(z.raw.where(z.ok,1).shift(fill_value=1).to_numpy())+2*(X-np.roll(X,1))/3
 assert np.allclose((y-m['tot_23'])[te],(np.log(z.raw.where(z.ok,1).to_numpy())-m.pop('raw_tot23'))[te],atol=1e-5)
 q=pd.DataFrame(dict(hours=h,time=z.time,flood=z.flood,obs=y,X=X,R=R,prevX=np.roll(X,1),prevR=np.roll(R,1),**m))[te]
 stats=[]
 for k in m:
  if len(q):
   t=abs(q.obs-q[k]).groupby(q.flood).mean()
   stats.append([h,k,tr.sum(),len(t),t.mean(),*score(y[te],m[k][te])])
 return stats,q
if __name__=='__main__':
 a=prepraw()
 st,rows=zip(*[blocks(a,h) for h in [1,3,6,12]])
 r=pd.DataFrame(sum(st,[]),columns='hours model train floods unweighted_event_MAE n MAE RMS bias fact2 mass'.split())
 r.to_csv('within_scores.csv',index=False)
 pd.concat(rows).to_csv('within_preds_ln.csv',index=False)
 print(r.pivot(index='model',columns=['hours','train','n','floods'],values='MAE').round(3))
 print(r[r.hours==6].round(3).to_string(index=False))
