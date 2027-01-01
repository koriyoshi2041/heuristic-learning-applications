"""Post-unblinding checks. Never changes primary scores or the original predictions."""
from pathlib import Path
import os,hashlib,pandas as pd,numpy as np
os.chdir(Path(__file__).resolve().parent)
for file in ['freeze.txt','transfer_freeze.txt']:
    for row in Path(file).read_text().splitlines()[1:]:
        hashval,f=row.split()
        f={'forecast.csv':'forecast_locked.csv','parameters.csv':'parameters_locked.csv'}.get(f,f)
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==hashval
for name1,name2 in [('forecast_locked.csv','forecast.csv'),('parameters_locked.csv','parameters.csv'),('li_locked.csv','li_forecast.csv')]:
    v=pd.read_csv(name1);z=pd.read_csv(name2)
    for k in v:
        if not pd.api.types.is_numeric_dtype(v[k]):assert v[k].equals(z[k])
        else:assert np.allclose(v[k],z[k],equal_nan=True,rtol=1.e-4,atol=1e-7)
d=pd.read_csv('path.csv')
u=d[d.q.eq(50)&d.slot.lt(12)].copy()
v=u.groupby('run')[['y','state','R75','fixed','layer']].sum()*.15
low=d[d.q!=50].groupby('run').n.sum().shift(1).fillna(0)/3600
v['hours']=low
v['prior_Ls']=d[d.q!=50].groupby('run').q.first().shift(1).fillna(0)
out=[]
for select,tr in [('all7',v.iloc[:7]),('skip1',v.iloc[1:7])]:
    for method,lam in [('ols',0.),('ridge',1.)]:
        h=tr.hours-tr.hours.mean()
        b=h@tr.y/(h@h+lam);a=tr.y.mean()-b*tr.hours.mean()
        name=select+'_'+method
        v[name]=a+b*v.hours
        err=(v[name]-v.y).iloc[7:]
        out.append([name,a,b,err.abs().mean(),err.sum()])
f=pd.DataFrame(out,columns='method intercept kg_per_hour MAE bias_sum'.split())
f.to_csv('ols.csv',index=False);print(f.round(3))
v.to_csv('all_floods.csv')
t=v.iloc[7:].copy()
assert np.isclose(abs(t.state-t.y).mean(),18.156,atol=.015)
z=pd.read_csv('floods_kg.csv').set_index('run')
assert np.allclose(z.ridge,t.all7_ridge)
rows=[]
for subset,vv in [('all',z),('prior25',z.loc[:13]),('short25',z.loc[[8,10,12]]),('long25',z.loc[[9,11,13]])]:
    for tag in ('state','nearest','template','ridge','layer','fixed','R75','all7_ols'):
        x=vv[tag] if tag in vv else v.all7_ols.loc[vv.index]
        rows.append([subset,tag,len(x),vv.y.mean(),x.mean(),abs(x-vv.y).mean(),(x-vv.y).sum()])
h=pd.DataFrame(rows,columns='set method n actual estimate MAE bias_sum'.split());h.to_csv('prior_stage.csv',index=False)
print(h[h.method.isin(['nearest','state'])].round(2))
# DEM-based check: displacement from +8 min to +60 min at each flood.
df=pd.read_csv('fig3.csv')
idx=df[df.flow==50].copy();idx['cycle']=idx.time_hr.round(4).apply(lambda t:int(np.floor(t-.05)))
print(idx.groupby('cycle').size())
idx['elev']=idx['nean bed elevation']*1000
v=d.n.cumsum().to_numpy()
def Mlab(t):
    return np.interp(t*3600,np.r_[0,v],np.r_[d.state_storage_kg_m,(d.state_storage_kg_m.iloc[-1]+(22.2-d.state.iloc[-1])*d.n.iloc[-1]/1000)])
mm=[]
for j,(run,h) in enumerate(idx.groupby('cycle')):
    a,b=h.iloc[0],h.iloc[-1]
    if abs(b.time_hr-a.time_hr-52/60)>1e-3:continue
    delta=b.elev-a.elev
    theory=1000*(Mlab(b.time_hr)-Mlab(a.time_hr))/(6*2650*.6)
    mm.append([j+1,a.time_hr,b.time_hr,delta,theory])
r=pd.DataFrame(mm,columns='run start end measured_dz_mm stock_equivalent_dz_mm'.split());r.to_csv('bed_test.csv',index=False)
print(r.tail(7).round(2).to_string(index=False))
# Transfer to second setup. Same input total, change timing. Compare common support and reported totals.
w=pd.read_csv('li_test.csv')
a=w[w.slot>=12]
def full(p):
    return a.groupby('case')[p].sum()*.3
weights=[]
for name,g in a.groupby('case'):
    c=g[g.obs.notna()]
    before=g['feed'].sum()*.3
    xx=c.contrast.sum()*.3
    yy=c.state.sum()*.3
    weights.append([name,before,xx,yy,yy-xx])
c=pd.DataFrame(weights,columns='case inlet observed predicted bias'.split()).set_index('case')
i=c.index.isin(['2A','3A','3B','4A','5A'])
obs=c.obs if 'obs' in c else c.observed
pr=c.predicted
assert np.isclose(abs(c.bias[i]).mean(),307.3,atol=.01)
p=pd.Series({'1A':527.2,'1B':560.4,'2A':799.8,'3A':1181.7,'3B':1086.5,'4A':578.5,'5A':903.5})
c['paper_total']=p
c['paper_change']=p-p['1B']
c['raw_total']=a.groupby('case').obs.sum()*.3
c['raw_minus_paper']=c.raw_total-p
c['state_all']=full('state')
c['paper_error']=c.state_all-c.paper_change
c.to_csv('sensitivity.csv')
print(c.round(1).to_string())
r=[]
import itertools
for m,n in itertools.combinations(c[i].index,2):
    y=a[a.case==m].set_index('slot');v=a[a.case==n].set_index('slot')
    ok=y.obs.notna()&v.obs.notna()
    def diff(k):return .3*sum(y[k][ok]-v[k][ok])
    r.append([m,n,ok.sum(),diff('obs'),diff('state'),diff('fixed'),diff('layer'),diff('feed'),p[m]-p[n],c.state_all[m]-c.state_all[n]])
q=pd.DataFrame(r,columns='A B windows observed state fixed layer feed paper_obs paper_pred'.split())
q.to_csv('timing_pairs.csv',index=False)
print(q.round(1).to_string(index=False))
print('pairwise errors',q[['state','fixed','layer','feed']].sub(q.observed,axis=0).abs().mean())
print('paper contrast',abs(c.paper_error[i]).mean(),abs(q.paper_pred-q.paper_obs).mean())
# Independent conservation calculation of terminal release from supplied pulses, without integrating the ODE forward.
from model import cap
p=pd.read_csv('parameters_locked.csv').set_index('model').loc['state']
g=w[w.case.eq('1B')&(w.slot>=12)][['slot','Q']].copy()
k=cap(g.Q.to_numpy(),.022,.0168,1.)*(g.Q.to_numpy()/100)**p.b/(p.a*2650*.6*10*.0078)
hazard=k*300
g['fraction_released']=1-np.exp(-(np.cumsum(hazard[::-1])[::-1]-hazard))*(-np.expm1(-hazard))/hazard
g.to_csv('release_fraction.csv',index=False)
for tag,dv in a.groupby('case'):
    assert np.isclose(np.dot(g.fraction_released,dv.feed)*.3,c.state_all[tag])
print('80-84 point timing, two freeze manifests, storage, equivalent OLS and pulse-integral checks passed.')
