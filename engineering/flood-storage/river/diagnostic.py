"""Post hoc timing analysis, distinct from the frozen validation."""
import pandas as pd,numpy as np,os
from pathlib import Path
from scipy.optimize import least_squares
from model import *
os.chdir(Path(__file__).resolve().parent)
d=pd.read_csv('ubc.csv')
dt=d.n.values;q=d.q.values;y=d.y.values
tr=d.run.le(7).values
def evolve(x,end):
    a,b,m,tau=np.exp(x[0]),x[1],np.exp(x[2]),np.exp(x[3])
    k=coeff(q[:end],a,b)
    l=1/tau
    f=I/1000
    n=f/l
    i=m+n
    z=dt[:end]
    e=np.exp(-k*z)
    g=np.exp(-l*z)
    h=np.divide(e-g,l-k,out=z*e,where=abs(l-k)>1.e-10)
    out=[]
    for rate,sec,v,w,r in zip(k,z,e,g,h):
        m1=m*v+f*(1-v)/rate
        n1=n*w+f*(1-w)/l+(rate*m-f)*r
        out.append(I+1000*((n-n1)+(m-m1))/sec)
        m,n=m1,n1
    assert abs(m+n-i-((I-np.array(out))*z*.001).sum())<1.e-7
    return np.asarray(out)
def res(x):
    return np.sqrt(dt[tr]/300)*(evolve(x,tr.sum())-y[tr])
z=min((least_squares(res,[0.,1.,np.log(250),np.log(t)],bounds=([np.log(.01),-2.,np.log(.5),np.log(1.)],[np.log(100),7.,np.log(8000.),np.log(3600.)])) for t in (60,360,900)),key=lambda a:a.cost)
p=z.x
pd.DataFrame([dict(a=np.exp(p[0]),b=p[1],m0=np.exp(p[2]),tau_sec=np.exp(p[3]))]).to_csv('travel_par.csv',index=False)
u=pd.read_csv('validation.csv')
u['travel']=evolve(p,len(d))[(~tr)&(q==50)&d.slot.lt(12).values]
for tag in ['ridge','nearest','template']:
    u[tag+'_shape']=u[tag]/u.groupby('run')[tag].transform('sum')*u.groupby('run').state.transform('sum')
v=['y','state','travel','ridge','ridge_shape','nearest','nearest_shape','template_shape']
u[['run','slot']+v].to_csv('window_predictions.csv',index=False)
a=u.groupby('run')[v].sum()*.15
m=pd.DataFrame(dict(flux_MAE=u[v].sub(u.y,axis=0).abs().mean(),flood_MAE=a.sub(a.y,axis=0).abs().mean()))
print(m.round(3));m.to_csv('posthoc.csv')
r=u.groupby('slot')[v].mean()
r.to_csv('shape.csv')
print(r.iloc[:4].round(2))
