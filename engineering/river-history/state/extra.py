"""Controls for combining nearby and diurnally aligned observations. Equal historical information."""
from daily import *
from scipy.optimize import nnls
def test(site):
 if site in ('GS1','GS2'):
  d=pd.read_csv('paired6h.csv',parse_dates=['clock'])
  d=d.assign(time=d.clock,X=d[site+'_water'],y=d[site+'_M'].where(d[site+'_M']>=d[site+'_floor']),early=(d.year==2020),segment=d.year,block=d.clock.dt.dayofyear//7)
 else:d=raw(site)
 r,_=prep(d,site);tr=r.train.values
 dx=(r.x-r.xp).values;dy=(r.y-r.yp).values
 b=dx[tr]@dy[tr]/(dx[tr]@dx[tr])
 q=r[r.groupby('t').h.transform('count')==4].sort_values(['t','h'])
 a=q[q.h==1];T=a.train.values;te=~T
 Y=a.y.values;X=a.x.values
 XP=q.xp.values.reshape(-1,4);YP=q.yp.values.reshape(-1,4)
 delta=X[:,None]-XP
 A=YP+b*delta
 ph=(a.date.dt.hour.to_numpy()*2*np.pi/24)
 p=A[:,0];day=A[:,2];gap=day-p
 w=np.clip(gap[T]@(Y-p)[T]/(gap[T]@gap[T]),0,1)
 P=dict(single=p,day=day,half=(p+day)/2,mix=p+w*gap,med=np.median(A,axis=1),naive_med=np.median(YP,axis=1),mean=A.mean(1),mean_raw=YP.mean(1))
 for k,h in enumerate(hs[1:]):
  P['pair'+str(h)]=(p+A[:,k+1])/2
 def slope(x,y):return x@y/max(1e-10,x@x)
 # Per horizon calibrated elasticities
 bh=[slope(dx[tr&(r.h.values==h)],dy[tr&(r.h.values==h)]) for h in hs]
 P['local_median']=np.median(YP+np.array(bh)*delta,axis=1)
 P['local_half']=.5*((YP+np.array(bh)*delta)[:,0]+(YP+np.array(bh)*delta)[:,2])
 # Estimate on identical complete dates rather than pooling all available pairs
 x2=delta[:,[0,2]].mean(1);p2=YP[:,[0,2]].mean(1)
 bt=slope(x2[T],(Y-p2)[T])
 P['half_direct']=p2+bt*x2
 P['median_train']=np.median(YP+bt*delta,axis=1)
 F=np.c_[np.ones(len(a)),A]
 P['corr_free']=F@np.linalg.lstsq(F[T],Y[T],rcond=None)[0]
 F=np.c_[np.ones(len(a)),delta,YP]
 P['differences']=F@np.linalg.lstsq(F[T],Y[T],rcond=None)[0]
 # No current Q. Predict each hydraulic log change from the training sample's time-of-day bins.
 if site in ['Albula','GS1','GS2']:
  clock=a.date.dt.hour.values
  delta0=np.vstack([delta[T&(clock==j)].mean(axis=0) if np.any(T&(clock==j)) else delta[T].mean(0) for j in clock])
  P['clock_half']=np.mean((YP+delta0*b)[:,[0,2]],axis=1)
  P['clock_med']=np.median(YP+delta0*b,axis=1)
  P['clock_fit']=make_pipeline(StandardScaler(),Ridge(alpha=3)).fit(np.c_[YP,XP,np.sin(ph),np.cos(ph),np.cos(ph*2)][T],Y[T]).predict(np.c_[YP,XP,np.sin(ph),np.cos(ph),np.cos(ph*2)])
 # Force identical event times at every lag. Decompose median correction against raw median.
 P['plain_half']=p2
 P['plain_latest']=YP[:,0]
 out=[]
 for k,val in P.items():
  out.append([site,T.sum(),te.sum(),b,bt,w,k,abs(val[T]-Y[T]).mean(),abs(val[te]-Y[te]).mean(),np.exp(val[te]).sum()/np.exp(Y[te]).sum(),*boot((abs(val-Y)-abs(P['med']-Y))[te],a.block.values[te])])
 frame=pd.DataFrame(dict(site=site,time=a.date.values,train=T,block=a.block.values,y=Y,**P))
 return out,frame
if __name__=='__main__':
 a,z=zip(*(test(k) for k in ['GS1','GS2',*sites]))
 a=pd.DataFrame(sum(a,[]),columns='site train n beta bt w model early mae mass med_gain lo hi'.split())
 a.to_csv('extra.csv',index=False);pd.concat(z).to_csv('extra_preds_ln.csv',index=False)
 print(a.pivot(index='model',columns='site',values='mae').round(3).to_string())
