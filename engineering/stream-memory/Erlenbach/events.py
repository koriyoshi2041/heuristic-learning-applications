from pathlib import Path
import pandas as pd,numpy as np
p0,p1=sorted(Path('.').glob('EU-1min-*.csv'))
d=pd.concat([pd.read_csv(p,parse_dates=['Date']).assign(period=k) for p,k in [(p0,'A'),(p1,'B')]],ignore_index=True)
d['ev']=d.period+d.Event.astype(str)
Q=d.Qo;W=d.Wt;S=.105;D=.29;D50=.060;rho=2650;G=9.81;R=1.65
q=Q/W
a=q/(G*S*D**3)**.5
alpha=np.where(a<100,.23,.31)
tau=.015*S/R*a**(2*alpha)/alpha**2.5
t=1.5*S**.75
r=tau/t
def reck(m):return 14*rho*(G*R*D**3)**.5*tau**2.5/(1+(m/tau)**4)*W
d['frozen']=.375*rho*Q*S**1.25/(1+(7.32/r)**2)
d['R75']=reck(t)
d['R74']=reck((5*S+.06)*(D/D50)**(4.4*S**.5-1.5))
d['r']=r
obs='QbCP'
models=['frozen','R75','R74','Qbtot','Qbred']
if __name__=='__main__':
 print(d[models+[obs,'r','Qo','Wt']].describe().round(4).to_string())
 print(d.groupby('period').ev.nunique())
 print('zero',d[obs].eq(0).mean(),d[obs].isna().sum())
 for k,dd in d.groupby('period'):
  e=dd.groupby('ev')[models+[obs]].sum()
  print('bad', (e<=0).sum().sum(),k)
  lr=np.log(e[models].div(e[obs],axis=0))
  print(pd.DataFrame(dict(bias=lr.mean(),mae=lr.abs().mean(),med=lr.abs().median(),mass=e[models].sum()/e[obs].sum(),cal=(lr-lr.mean()).abs().mean())).round(3))
