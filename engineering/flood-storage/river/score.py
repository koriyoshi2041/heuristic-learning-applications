"""Held-out final seven floods. Frozen before viewing fluxes. Emits input-only forecasts first with --forecast."""
import os,sys
from pathlib import Path
import pandas as pd,numpy as np
from model import *
os.chdir(Path(__file__).resolve().parent)
d=pd.read_csv('ubc.csv')
assert d.n.sum()==244829
tr=(d.run<=7).to_numpy()
q=d.q.to_numpy();dt=d.n.to_numpy();y=d.y.to_numpy(copy=True)
y[~tr]=np.nan
if not np.isfinite(y[tr]).all():raise ValueError('Missing training flow')
fc={};stats=[]
for model in ['fixed','layer','state']:
    a,b,m=fit(q,dt,y,tr,model)
    f,z=run(q,dt,a,b,m)
    assert np.min(z)>-1e-8 and np.min(f)>-1e-8
    err=np.max(np.abs(z[1:]-z[0]-np.cumsum((I-f)*dt*.001)))
    assert err<1.e-8
    fc[model]=f
    stats.append([model,a,b,m,err,*[np.log(2)/coeff(v,a,b)/60 for v in [25,33,50]]])
    d[model+'_storage_kg_m']=z[:-1]
p=pd.DataFrame(stats,columns='model a b m0 mass_check_error t50_25min t50_33min t50_50min'.split())
p.to_csv('parameters.csv',index=False)
print(p.to_string(index=False))
for k,u in fc.items():d[k]=u
d['inlet']=I
d['R75']=1000*cap(q)
d['Qmean']=np.average(y[tr&(q==50)],weights=dt[tr&(q==50)])
ix=(q==50)&(dt==300)&(d.slot.values<12)
s=d.loc[ix].copy().reset_index(drop=True)
assert len(s)==14*12
s['lag_hours']=s.run.map({i+1:d.n[d.stage.eq(2*i)].sum()/3600 for i in range(14)})
# Lag-hour baselines assume foreknowledge of each preceding discharge and duration. 
hours=s.lag_hours.values[::12]
hist=y[ix].reshape(14,12)[:7]
s['template']=np.tile(np.mean(hist,axis=0),14)
s['median']=np.tile(np.median(hist,axis=0),14)
s['latest']=np.tile(hist[-1],14)
s['nearest']=np.stack([hist[6-np.argmin(abs(v-hours[:7][::-1]))] for v in hours]).ravel()
x=np.c_[np.ones(14),hours]
s['ridge']=np.maximum(0,(x@np.linalg.solve(x[:7].T@x[:7]+np.diag([0.,1.]),x[:7].T@hist)).ravel())
# saturating antecedent duration and affine correction
x=np.c_[np.ones(14),1-np.exp(-hours/2)]
s['satclock']=np.maximum(0,(x@np.linalg.lstsq(x[:7],hist,rcond=None)[0]).ravel())
keys=list(fc)+['inlet','R75','Qmean','template','median','latest','nearest','ridge','satclock']
u=s[s.run>7].copy()
u[['run','slot','lag_hours']+keys].to_csv('forecast.csv',index=False,float_format='%.10g')
if '--forecast' in sys.argv:sys.exit(0)
assert (u.n==u.valid).all() and np.isfinite(u.y).all()
u.to_csv('validation.csv',index=False)
d.to_csv('path.csv',index=False)
v=u.groupby('run')[['y']+keys].sum()*(300*W/1000)
v.insert(0,'lag_h',hours[7:])
v.to_csv('floods_kg.csv')
print(v[['lag_h','y','state','layer','fixed','template','ridge','satclock']].round(2))
output=[];rng=np.random.default_rng(20270101)
resamp=rng.integers(0,7,(10000,7))
for k in keys:
    ae=abs(v[k]-v.y).values
    dm=ae-abs(v.state-v.y).values
    z=dm[resamp].mean(axis=1)
    output.append(dict(name=k,floodMAE=ae.mean(),flowMAE=abs(u[k]-u.y).mean(),net_kg=sum(v[k]-v.y),diff=dm.mean(),lo=np.quantile(z,.025),hi=np.quantile(z,.975),state_wins=sum(dm>0),long_minus_short=v[k][v.lag_h>=5].mean()-v[k][v.lag_h<5].mean()))
scores=pd.DataFrame(output);scores.to_csv('scores.csv',index=False)
print('obs long minus short',v.y[v.lag_h>=5].mean()-v.y[v.lag_h<5].mean())
print(scores.round(2).to_string(index=False))
# Fig 10a, nearest nominal monitoring times. Integrate actual stage predictions over preceding 300 s.
wc=pd.read_csv('fig10a.csv')
a=wc.time_hr.to_numpy()*3600
c={k:np.repeat(d[k].values,dt) for k in list(fc)+['q','run']}
b=np.rint(a).astype(int)
ii=[i for i,v0 in enumerate(b) if 300<=v0<=len(c['q']) and np.all(c['q'][v0-300:v0]==50) and c['run'][v0-1]>7]
w=wc.iloc[ii].copy()
for key in list(fc):w[key]=[np.mean(c[key][b[i]-300:b[i]]) for i in ii]
w.to_csv('wc.csv',index=False)
for key in ['state','q_wc_gms']:print(key,'fig10a eligible n',len(w),'mean absolute flux error',abs(w.q_data_gms-w[key]).mean())
