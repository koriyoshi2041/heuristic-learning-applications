"""Virtual channel interventions. Absolute Q in L/s, per-unit-width flux in g/(m s), inventory in kg/m."""
import os
from pathlib import Path
import pandas as pd,numpy as np
from model import *
os.chdir(Path(__file__).resolve().parent)
r=pd.read_csv('parameters.csv').set_index('model').loc['state']
def calc(label,Q,feed,d=D84,s=S,a=1.,b=0.,dt=60):
    k=coeff(np.array(Q),a,b,s=s,d=d)
    m=feed[0]*.001/k[0]
    m0=m
    out=[]
    for i,(q,f,u) in enumerate(zip(Q,feed,k)):
        m1,o=step(m,u,dt,f)
        assert m1>=0 and o>=-1e-9
        out.append([label,(i+1)*dt/60,q,f,m,m1,o,u,np.log(2)/u/60])
        m=m1
    rows=pd.DataFrame(out,columns='label min Q feed M M_end out k t50'.split())
    err=m-m0-((rows.feed-rows.out)*dt*.001).sum()
    assert abs(err)<1e-7
    return rows
def repeat(x,n):return np.repeat(x,n)
def virtual():
    rows=[];tests=[]
    for lab,a,b in [('fixed',1.,0.),('state',r.a,r.b)]:
        x=np.r_[np.arange(25,51),np.arange(49,24,-1)]
        for minute in (1,5,15):
            q=repeat(x,minute)
            z=calc('%s_rise_%d'%(lab,minute),q,np.full(len(q),I),a=a,b=b)
            rows.append(z)
            u=z[z.Q==40].out.to_numpy()
            tests.append([lab,'rise',minute,u[0],u[-1],u[0]/u[-1]])
        for delay in (1,2,4,6,8,10):
            q=repeat([50,25,50],[120,delay*60,60])
            z=calc('%s_low_%dh'%(lab,delay),q,np.full(len(q),I),a=a,b=b)
            rows.append(z)
            u=z.iloc[-60:]
            tests.append([lab,'low',delay,u.out.mean()*1.8,u.M.iloc[0]*W,u.M_end.iloc[-1]*W])
        for q in [25,50]:
            f=repeat([I,I*2,0,I],[120,60,120,120])
            z=calc('%s_feed_%d'%(lab,q),np.full(len(f),q),f,a=a,b=b)
            rows.append(z)
            tests.append([lab,'feed',q,z.out.iloc[179],z.out.iloc[239],z.out.iloc[299]])
    pd.concat(rows).to_csv('virtual.csv.gz',index=False)
    pd.DataFrame(tests,columns='model scenario setting first second third'.split()).to_csv('effects.csv',index=False)
    out=[]
    for lab,a,b in [('fixed',1.,0.),('state',r.a,r.b)]:
        for d,s in [(D84*x,S) for x in [.8,1.,1.2]]+[(D84,S*x) for x in [.8,1.2]]:
            for q in [25.,50.]:
                k=coeff(q,a,b,s=s,d=d)
                y0=I*.001/k
                M,y=step(y0,k,3600,0)
                M0=y0
                for _ in range(60):M0,_=step(M0,k,60,0)
                assert abs(M-M0)<1.e-8
                out.append([lab,s,d*1e3,q,cap(q,s,d)*1000,np.log(2)/k/60,M/y0])
    pd.DataFrame(out,columns='model S D84mm Q C t50 residual60'.split()).to_csv('scale.csv',index=False)
    # A synthetic reading of one E-fold coefficient cannot separate flow length and thickness.
    station=[]
    for q in [.3,.5,1.,1.5]:
        ref=cap(1000*q,.105,.29,4.1)
        prod=73.81*60*ref/(np.log(2)*rho*(1-phi)*.060)
        station.append([q,1000*ref,prod,prod/10,prod/50])
    pd.DataFrame(station,columns='Q_m3s C_gms product_aL_m a_at_10m a_at_50m'.split()).to_csv('erlenbach_scale.csv',index=False)
if __name__=='__main__':virtual()
