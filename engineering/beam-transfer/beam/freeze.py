"""Frozen before external search. Units mm, MPa, kN. pct and top_pct as %, d'=dp."""
from math import sqrt
def predict(b,d,a,pct,fc,agg=25,top_pct=0,dp=0):
    s=a/d;factor=(.75+1.4/s);A=b*d/1000
    N=.2*(pct*fc)**(1/3)*factor*(1000/d)**.25
    n=2e5/(4700*sqrt(fc));u=pct*.01*n;k0=sqrt(u*u+2*u)-u
    C=.3376813882*k0*sqrt(fc)*factor*(1000/d)**.25
    v=top_pct*.01*max(0,n-1); delta=dp/d
    k=sqrt((u+v)**2+2*(u+v*delta))-u-v
    H=(k+2*v*max(k-delta,0)/k) if k>delta else k0
    # D0=250 mm held fixed. normalize at d=250. Only C component gains transformed compression band.
    t=d/250
    transition=(4*t/(1+t)**2)**.25
    vnew=sqrt(C*N*H/k0)*transition
    vals=dict(new=vnew,Niwa=N,C=C,Zsutty=2.21*(pct/100*fc/s)**(1/3)*max(1,2.5/s),
        Phoeuk=.57*max(1,min(2.7,(2700/d)**(1/3)))*max(.22,min(1,s**-1.2))*(min(pct,6)*min(fc,80))**(1/3)*(max(agg,25)/25)**.25,
        no_top=sqrt(C*N)*transition,no_size=sqrt(C*N*H/k0),blend=sqrt(C*N))
    return {name:w*A for name,w in vals.items()}
