"""Extrapolate an inventory turnover law to independent 10 m reach by pairing against no feed."""
import pandas as pd,numpy as np,sys,os
from pathlib import Path
from model import cap,step
from read_li import sheet
os.chdir(Path(__file__).resolve().parent)
locked=pd.read_csv('parameters_locked.csv').set_index('model')
names=['1A','1B','2A','3A','3B','4A','5A']
protocol=sheet(False) if '--forecast' in sys.argv or not Path('li_input.csv').exists() else pd.read_csv('li_input.csv').drop(columns='obs')
q=np.repeat([50,62,75,87,100,87,75,62],12)
runs=[]
def one(case):
    x=pd.DataFrame(dict(case=case,slot=np.arange(96),Q=q,limb=np.where(np.arange(96)<54,'rising','falling')))
    x['ord']=x.groupby(['limb','Q']).cumcount()
    x=x.merge(protocol,how='left',on=['case','Q','limb','ord'])
    feed={'1A':0.,'1B':0.,'2A':1904.8,'3A':3809.5*(x.limb=='rising'),'3B':3809.5*(x.limb=='rising'),'4A':3809.5*(x.limb=='falling'),'5A':x.Q.map({62:1075.,75:1600.,87:2325.,100:3350.})}[case]
    x['feed']=np.where(x.slot>=12,feed/60.,0.)
    x['zero']=0.
    for lag in [3,12]:x['lag'+str(lag*5)]=x.feed.shift(lag,fill_value=0.)
    x['R75']=cap(q,.022,.0168,1.)*1000
    for k,p in locked.iterrows():
        rate=x.R75.values*.001*(q/100)**p.b/(p.a*2650*.60*10.*.0078)
        for init,col in [(0.,k),(p.m0*10/6,k+'_full')]:
            m=init;v=[]
            for i,r in zip(x.feed,rate):
                m,j=step(m,r,300,i)
                v.append(j)
            x[col]=v
    return x
r=pd.concat([one(c) for c in names],ignore_index=True)
r.to_csv('li_forecast.csv',index=False,float_format='%.10g')
if '--forecast' in sys.argv:sys.exit(0)
if not Path('li_input.csv').exists():sheet(True).to_csv('li_input.csv',index=False)
d=r.merge(pd.read_csv('li_input.csv'),on=['case','limb','Q','ord','minutes'],how='left')
x=d[(d.case=='1B')].set_index('slot')
assert x.obs.notna().all()
d['contrast']=d.obs-d.slot.map(x.obs)
d['conditioned']=np.nan
p=locked.loc['state']
for case in names[1:]:
    h=d[d.case.eq(case)&d.slot.between(8,11)]
    assert h.obs.notna().all()
    # no feed in the conditioning hour so the initial state scales the entire no-feed contribution
    fac=h.obs.sum()/h.state_full.sum()
    ok=d.case.eq(case)
    d.loc[ok,'conditioned']=d.state[ok]+fac*(d.state_full[ok]-d.state[ok])
d.to_csv('li_test.csv',index=False)
c=d[(d.slot>=12)&d.obs.notna()]
def score(cols,obs,view):
    results=[]
    for case,f in c.groupby('case'):
        for key in cols:
            if f[key].isna().any():continue
            a=f[key].sum()*.3;b=f[obs].sum()*.3
            results.append(dict(view=view,case=case,n=len(f),model=key,obs_kg=b,pred_kg=a,MAE_kg=abs(a-b),fluxMAE=abs(f[key]-f[obs]).mean()))
    return pd.DataFrame(results)
p=score(['state','fixed','layer','zero','feed','lag15','lag60'],'contrast','contrast')
q=score(['state_full','fixed_full','layer_full','R75','conditioned','feed'],'obs','total')
o=pd.concat([p,q],ignore_index=True);o.to_csv('li_score.csv',index=False)
print(p.pivot(index='case',columns=['model'],values='pred_kg').round(1))
print(p[p.model.eq('state')].round(1))
for xx in [p[p.case.isin(names[2:])],p[p.case.isin(['2A','3A','5A'])],q[q.case!='1A']]:
    print(xx.groupby('model')[['MAE_kg','fluxMAE']].mean().round(2))
