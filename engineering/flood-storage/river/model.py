"""Finite mass per metre of channel width, SI internally except Q (L/s) and archived sediment flux (g/m/s)."""
import numpy as np
from scipy.optimize import least_squares
rho=2650.; phi=.4;R=1.65;g=9.81;W=.5;L=6.;D=.0078;D84=.0168;S=.02;I=22.2
def cap(q,s=S,d=D84,w=W):
    # q total L/s; Recking per unit width kg/(m s)
    q=np.asarray(q,dtype=float)
    v=q/(1000*w)/np.sqrt(g*s*d**3)
    p=np.where(v<100.,.23,.31)
    theta=.015*s/R*v**(2*p)/p**2.5
    return 14.*rho*np.sqrt(g*R*d**3)*theta**2.5/(1+(1.5*s**.75/np.maximum(theta,1.e-18))**4)
def coeff(q,a=1.,b=0.,s=S,d=D84,length=L,w=W):
    mass=a*rho*(1-phi)*length*d*D/D84
    return cap(q,s,d,w)*(np.maximum(q,1.e-9)/50.)**b/mass
def step(m,k,t,feed=I):
    # m kg/m; k 1/s; t s; feed g/(m s); returns m and mean output g/(m s).
    lift=t if k==0 else -np.expm1(-k*t)/k
    dn=(feed*.001-k*m)*lift
    return m+dn,feed-dn*1000/t
def run(q,t,a,b,m0,feed=I):
    k=coeff(q,a,b)
    m=[m0]
    y=[]
    for u,z,i in zip(k,t,np.broadcast_to(feed,len(k))):
        m1,out=step(m[-1],u,z,i)
        m.append(m1);y.append(out)
    return np.array(y),np.array(m)
def fit(q,t,y,tr,kind):
    # Initial inventory is parameterised in multiples of a grain thickness of the 6m reach.
    # fixed: assumed one layer at steady low flow, then half-hour conditioning at same rate.
    ref=rho*(1-phi)*L*D
    if kind=='fixed':return np.array([1.,0.,I*.001/coeff(25.)])
    def decode(p):
        a,b,c=(p[0],0,p[1]) if kind=='layer' else p
        return np.array([np.exp(a),b,ref*np.exp(c)])
    def res(p):
        u=run(q[tr],t[tr],*decode(p))[0]
        return np.sqrt(t[tr]/300.)*(u-y[tr])
    low=np.log(.01);hi=np.log(100)
    bounds=([low,low],[hi,hi]) if kind=='layer' else ([low,-2.,low],[hi,7.,hi])
    start=[[-2.,0.],[0.,0.],[2.,0.]] if kind=='layer' else [[-2.,0.,0.],[0.,0.,0.],[2.,0.,0.],[0.,3.,0.]]
    best=min([least_squares(res,p,bounds=bounds,max_nfev=700) for p in start],key=lambda z:z.cost)
    return decode(best.x)
