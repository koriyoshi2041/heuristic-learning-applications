"""Exploratory after-error diagnosis, separate from frozen results. Other device as calibration only."""
from pathlib import Path
import numpy as np
import pandas as pd
import os
from locked import curve
os.chdir(Path(__file__).resolve().parent)
def F(u,k):
    return 1/(1+u*u) if k=='L' else curve(u, {'linear':'L','W':'D'}.get(k,k))
d=pd.concat([pd.read_csv(x) for x in ('anderson.csv','anderson_long.csv')])
s=pd.read_csv('long_screen.csv')
s['power']=s['case'].map(lambda x:float(x.split('-')[1]))
y=[]
extra=[]
for case,g in d.groupby('id'):
    group=int(case[:2]);power=float(case.split('-')[1])
    train=s[s.group!=group]
    assert case not in set(train['case']) and len(train)>=5
    R=np.median((train.baseline-20)/train.power)
    line=np.polyfit(train.power,train.baseline,1)
    prior={'cross_R':20+R*power,'cross_line':np.polyval(line,power),'cross_median':np.median(train.baseline)}
    t=g.t.to_numpy();temp=g['T'].to_numpy();hz=120 if group==52 else 125
    for clock in ["grid","fixed"]:
        grid=np.linspace(t[0],t[-1],round((t[-1]-t[0])*hz)+1)
        if clock=="fixed": grid=t[0]+np.arange(21)/hz
        assert grid[-1]<=t[-1]+1e-10
        v=np.interp(grid,t,temp)
        assert v.argmax()==0
        u=grid-grid[0];P=v[0]
        for w in [5,10]:
            tfit=u[:w+1]
            goal=u[w+1:w+11]
            assert len(goal)==10
            scales=np.geomspace(u[1],u[w]*100,401)
            extra.append(dict(clock=clock,case=case,group=group,frames=w,model='constant',approach='cross_R',train_other_R=R,baseline=prior['cross_R'],t50=np.nan,maeK=np.mean(abs(prior['cross_R']-v[w+1:w+11]))))
            for k in ['U','G','C','linear','RC','E','W','L']:
                f=1-F(tfit[None,:]/scales[:,None],k)
                a=np.sum(f*(P-v[:w+1]),axis=1)/np.sum(f*f,axis=1)
                for how,floor in {'free':-273.15,'inlet':15 if group==52 else 10,'sat':20,**prior}.items():
                    A=np.clip(a,0,P-floor) if how not in prior else np.full(len(scales),max(P-floor,0))
                    j=np.argmin(((P-A[:,None]*f-v[:w+1])**2).mean(axis=1))
                    pred=P-A[j]*(1-F(goal/scales[j],k))
                    y.append(dict(clock=clock,case=case,group=group,frames=w,model=k,approach=how,train_other_R=R,
                                  baseline=P-A[j],t50=scales[j],maeK=np.mean(abs(pred-v[w+1:w+11]))))
z=pd.DataFrame(y+extra)
orig=pd.read_csv('long_early_frames.csv')
a=orig[orig.model!='persist'].merge(z[(z.approach=='free')&(z.clock=='grid')],on=['case','frames','model'])
assert len(a)==176 and np.max(abs(a.maeK_x-a.maeK_y))<.00001
z.to_csv('prior_per_event.csv',index=False)
m=z.groupby(['clock','frames','approach','model','group']).maeK.mean().unstack()
m['both']=m.mean(axis=1)
m.to_csv('prior_scores.csv')
print(m.both.unstack().round(3).to_string())
