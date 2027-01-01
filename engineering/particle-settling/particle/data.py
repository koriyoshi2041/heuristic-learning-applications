import numpy as np, csv
from zipfile import ZipFile
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parent
density={'PS':1046,'PMMA':1187,'PET':1396,'PVC':1435}
for name,md5 in [('data.zip','a99a206c53b1f56eba26abfb8fe31e18'),('drag.zip','f6f218ce6627ca6f1ff39b9e03e35ebd')]:
    assert hashlib.md5((ROOT/name).read_bytes()).hexdigest()==md5
def csvrows(archive,suffix):
    z=ZipFile(ROOT/archive)
    return list(csv.reader(z.read(next(k for k in z.namelist() if k.endswith(suffix))).decode().splitlines()))[1:]
ref=csvrows('drag.zip','all_drag_coefficients.csv')
rows=[]
for m in density:
    b=csvrows('data.zip',m+'_fragments_mean.csv')
    frames=csvrows('data.zip',m+'_fragments_per_frame.csv')
    group=[r for r in ref if r[0]==m+' fragment']
    start=len(rows)
    keys={(float("%.5g"%float(row[2])),float("%.5g"%float(row[3]))) for row in group}
    for r,s in zip(b,frames,strict=True):
        assert r[0]==s[0]
        if r[-1]!='fragment' or 'True' not in r[-3:-1]: continue
        keys.remove((float(r[5]),float(r[11])))
        ed=np.array(s[5].split(';'),float)
        rows.append([m,r[0],r[1],r[2],r[5],r[6],r[7],r[8],r[13],r[14],r[17],r[18],r[19],r[20],ed.min(),ed.max(),density[m],r[11]])
    assert len(rows)-start == len(group)
    assert len(group)==[357,1717,807,484][list(density).index(m)]
mat,idx,subset,run=np.array(rows).T[:4]
D,Ds,proj,projstd,C,Cs,T,L,I,S,mn,mx,rhop,y=np.array(rows).T[4:].astype(float)
rho=1000*(1-(T+288.9414)/(508929.2*(T+68.12963))*(T-3.9863)**2)
nu=1.139e-6*np.exp(-.026*(T-15))
g=9.81
def stokes(d):
    return (rhop/rho-1)*g*(d*1.e-6)**2/(18*nu)*1000
def komar(d):
    return stokes(d)*(S/np.sqrt((L**2+I**2+S**2)/3))**.38
def bb(d, si=False, ell=False):
    # Bagheri & Bonadonna (2016) table 8. d in um.
    f=S/I; e=I/L; a=1 if ell else d**3/(L*I*S)
    FS=f*e**1.3*a; FN=f*f*e*a
    kS=np.cosh(np.log(FS)/3)
    R=np.log10(rhop/rho)
    alpha=.45+10/(np.exp(2.5*R)+30); beta=1-37/(np.exp(3*R)+100)
    if si: alpha,beta=.45,1
    kN=10**(alpha*np.maximum(0,-np.log10(FN))**beta)
    lo=np.zeros_like(d); hi=np.ones_like(d)*100
    for _ in range(48):
        v=(lo+hi)/2
        Re=v*d*1e-9/nu
        z=Re*kN/kS
        cd=24*kS/Re*(1+.125*z**(2/3))+.46*kN/(1+5330/z)
        too_slow=cd*v*v<4/3*(rhop/rho-1)*g*d
        lo=np.where(too_slow,v,lo)
        hi=np.where(too_slow,hi,v)
    return v
D1=np.cbrt(L*I*S); D2=np.cbrt(L*S*S)
if __name__=='__main__':
    for v in [stokes(D),bb(D),bb(D,True),bb(D2),bb(D2,True),komar(D),stokes(mn),bb(mn),bb(D1)]:
        print('mean abs rel err',*(round(np.abs(v/y-1)[k].mean()*100,1) for k in [np.ones_like(y,bool)]+[mat==m for m in density]), 'mean log bias',*(round(np.log(v/y)[mat==m].mean(),3) for m in density))
    print('Shape >1',((S/I)**2*(I/L)*D**3/(L*I*S)>1).sum())
    for m in density:
        k=mat==m
        print(m, 'v',np.quantile(y[k],[0,.5,1]),'projstd',np.quantile((projstd/proj)[k],[0,.5,1]))
