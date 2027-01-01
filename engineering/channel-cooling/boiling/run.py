"""Evaluation. No network and no PDF processing required for the included derived records."""
import os,csv,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from locked import curve
os.chdir(Path(__file__).resolve().parent)
for s in Path('protocol.sha256').read_text().splitlines():
    h,f=s.split('  ')
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
keys='G U E RC C W L linear'.split()
def F(x,k):
    return 1/(1+x*x) if k=='L' else curve(x,{'linear':'L','W':'D'}.get(k,k))
r90={k:brentq(lambda x:F(x,k)-.1,1.,15.)for k in keys}
def cross(t,y,v):
    i=np.flatnonzero(y<=v)
    if not len(i):return np.nan
    k=i[0]
    if k==0:return 0
    return t[k-1]+(v-y[k-1])*(t[k]-t[k-1])/(y[k]-y[k-1])
def save(a,name):
    a=pd.DataFrame(a)
    a.to_csv(name+'.csv',index=False,float_format='%.9g')
    return a
records=[];check=[];points=[];forecast=[]
def event(case,typ,group,t,T,annot='',dt=None):
    if dt is not None:
        n=round((t[-1]-t[0])/dt)
        grid=np.linspace(t[0],t[-1],n+1)
        T=np.interp(grid,t,T);t=grid
    i=T.argmax()
    start=t[i];t=t[i:]-start;T=T[i:]
    P=T[0]
    key=dict(case=case,typ=typ,group=group)
    def baseline(p):
        tail=T[-max(1,round(len(t)*p)):]
        return np.median(tail),np.std(tail)
    B,s=baseline(.1)
    allowed=len(t)>=11 and P-B>3*s and P>B
    if typ=='ONB':allowed=allowed and -2<=start<=3 and P-B>1.
    check.append(dict(**key,peak_time=start,peak=P,baseline=B,amplitude=P-B,sd=s,n=len(t),included=allowed,comment=annot))
    if not allowed:return
    for w in [.1,.05,.2]:
        b,_=baseline(w)
        if b>=P:continue
        z=(T-b)/(P-b)
        t50=cross(t,z,.5);t90=cross(t,z,.1);u=t/t50
        mask=(u>1)&(u<=3)
        for k in keys:
            yhat=F(u,k)
            mae=np.abs(z[mask]-yhat[mask]).mean() if np.any(mask)else np.nan
            records.append(dict(**key,window=w,model=k,t50=t50,t90=t90,observed=t90/t50,model_ratio=r90[k],pred90=t50*r90[k],abs90_s=abs(t50*r90[k]-t90),abslog90=abs(np.log(t50*r90[k]/t90)),observed_u_max=u[-1],n=mask.sum(),covered3=u[-1]>=3,frames50=t50/t[1],MAE=mae))
        if w!=.1:continue
        for j in np.flatnonzero(mask):
            points.append(dict(**key,t=t[j],u=u[j],T=T[j],z=z[j],**{k:F(u[j],k)for k in keys}))
        # Strict tail prediction. Given peak and post-peak recording length (timestamps only).
        m=t<=.25*t[-1]
        if m.sum()<3:continue
        scales=np.geomspace(t[1],10*t[-1],241)
        factor=t[m][None,:]/scales[:,None]
        for k in keys:
            d=1.-F(factor,k)
            A=np.clip((d*(P-T[m])).sum(axis=1)/(d**2).sum(axis=1),0.,P+273.15)
            loss=((P-A[:,None]*d-T[m])**2).mean(axis=1)
            j=loss.argmin();tp=scales[j];a=A[j]
            pred=P-a*(1.-F(t[~m]/tp,k))
            err=abs(pred-T[~m]).mean()
            preK=np.nan
            if typ=='flow':
                # 52 um 15 C baseline and 38 um 10 C initial temperature, Figs. 4-3, 5-2, 5-4
                pre=15. if group=='52' else 10.
                j0=((P-(P-pre)*d-T[m])**2).mean(axis=1).argmin()
                preK=np.abs(pre+(P-pre)*F(t[~m]/scales[j0],k)-T[~m]).mean()
            forecast.append(dict(**key,model=k,initial_proxy_K=preK,persist_K=abs(T[m][-1]-T[~m]).mean(),input_s=t[m][-1],input_over_t50=t[m][-1]/t50,observed_half=t[m][-1]>=t50,fit_t50=tp,fit_baseline=P-a,boundary=j in [0,len(scales)-1] or a>=P+273.149,maeK=err,MAE=err/(P-B),persistence=abs(T[m][-1]-T[~m]).mean()/(P-B),plateau_fit_forecast=abs(np.mean(T[m][-max(1,int(m.sum()*.1)):])-T[~m]).mean()/(P-B)))
for name,g in pd.read_csv('anderson.csv').groupby('id'):
    t,y=g.t.to_numpy(),g['T'].to_numpy()
    event(name,'flow',name[:2],t,y,dt=1/(120 if name.startswith('52') else 125))
a=np.load('arkansas.npz')
for name in a:
    event(name,'ONB' if name.startswith('on_')else 'poweroff',name.split('_')[1][0],*a[name])
s=save(check,'screen')
p=save(records,'per_event')
z=save(forecast,'early')
save(points,'pointwise')
print(s.query('typ!="poweroff"').round(3).to_string(index=False))
def report(tbl,name,columns):
    g=tbl.groupby(['typ','group','model'])[columns].mean()
    g.to_csv(name+'_groups.csv',float_format='%.9g')
    agg=g.groupby(['typ','model']).mean()
    agg.to_csv(name+'_summary.csv',float_format='%.9g')
    print(name,g['MAE'].unstack().round(4).to_string(),agg.round(4).to_string(),sep='\n')
for w in [.1,.05,.2]:
    report(p[p.window==w],'shape'+str(int(100*w)),['MAE','abslog90','abs90_s','covered3'])
report(z,'forecast',['MAE','maeK','persistence','plateau_fit_forecast','boundary','persist_K','initial_proxy_K'])
print(p.query('window==.1 and model=="G"')[['case','typ','t50','observed','n','covered3','frames50','MAE']].round(4).to_string(index=False))

# Long-panel reanalysis of the same 11 traces using Fig. 5-4 upper panel after the enlarged inset.
flow_orig=pd.read_csv('anderson.csv')
flow_long=pd.concat([flow_orig,pd.read_csv('anderson_long.csv')],ignore_index=True)
records=[];check=[];points=[];forecast=[]
for name,g in flow_long.groupby('id'):
    t,y=g.t.to_numpy(),g['T'].to_numpy()
    assert np.all(np.diff(t)>0)
    event(name,'flow',name[:2],t,y,dt=1/(120 if name.startswith('52') else 125))
p=save(records,'long_events')
z=save(forecast,'long_early')
save(check,'long_screen')
save(points,'long_pointwise')
report(p[p.window==.1],'long_shape',['MAE','abslog90','abs90_s','covered3'])
report(z,'long_forecast',['MAE','maeK','persistence','plateau_fit_forecast','boundary','persist_K','initial_proxy_K'])
