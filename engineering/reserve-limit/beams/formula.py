"""Post-cracking shear forecasts. All stresses MPa. Fit only on 2016 + 2008."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares
path=Path(__file__).resolve().parent
def training():
    a=pd.read_csv(path/'training16.csv')
    big=a.beam.str.startswith('L')
    a['study']='Nak16';a['b']=200.;a['d']=np.where(big,500,190)
    a['a']=np.where(big,1750,650)
    a['rho_percent']=np.where(big,4560,1588.8)/(a.b*a.d)*100
    a['id']=a.beam;a['Vcr']=a.Pcr_kN/2;a['Vu']=a.Pu_total_kN/2
    a['eps_micro']=a.eps_bottom_micro
    b=pd.read_csv(path/'training32.csv')
    b['a']=b.d*b.ad
    return pd.concat([a,b],ignore_index=True)['study id b d a rho_percent fc eps_micro Vcr Vu'.split()]
def feat(t,with_strain=False):
    b,d,a,pc,f,V=[t[c].to_numpy() for c in 'b d a rho_percent fc Vcr'.split()]
    area=b*d/1000
    s=a/d
    r=pc/100
    v=V/area
    u=200000*r/(4700*np.sqrt(f))
    k=np.sqrt(u*u+2*u)-u
    z=1-k/3
    # cracked section tensile strain at 1.5d from the load, proxy opening in mm
    eps=v*np.maximum(.05,s-1.5)/(200000*r*z)
    if with_strain:
        eps=eps-t.eps_micro.to_numpy()/1e6
    w=d*np.maximum(0,eps)
    # Project the force of the compressed ligament onto the vertical at angle atan(z/s)
    B=k*np.sqrt(f)*z*s/(s*s+z*z)
    niwa=.2*(pc*f)**(1/3)*(1000/d)**.25*(.75+1.4/s)
    ph=.57*np.clip((2700/d)**(1/3),1,2.7)*np.clip(s**-1.2,.22,1)*(np.minimum(pc,6)*np.minimum(f,80))**(1/3)
    zs=2.21*(r*f/s)**(1/3)*np.maximum(1,2.5/s)
    return area,v,w,B,niwa,ph,zs
def fit(tr,with_strain=False):
    area,v,w,B,N,P,Z=feat(tr,with_strain)
    y=tr.Vu.to_numpy()/area
    R=y-v
    # Two parameter nonlinear fit in nominal stress.
    def resid(p):return p[0]*B/(1+w/p[1])-R
    alpha,ell=least_squares(resid,[.8,.15],bounds=([0,.001],[100,10])).x
    constant=R.mean()
    ratio=np.dot(R,v)/np.dot(v,v)
    bridge=np.dot(R,B)/np.dot(B,B)
    geom=np.linalg.lstsq(np.column_stack([np.ones(len(v)),np.log(tr.d/250)]),R,rcond=None)[0]
    linear=np.linalg.lstsq(np.column_stack([v,N]),R,rcond=None)[0]
    niwa_coef=np.exp(np.mean(np.log(y/N)))
    def forecast(data):
        area,c,w,B,N,P,Z=feat(data,with_strain)
        out=pd.DataFrame({'bridge':B,'opening_mm':w,'Vcr':c*area,'area_kN_MPa':area})
        for key,extra in {
            'path':alpha*B/(1+w/ell),
            'no_width':bridge*B,
            'no_reserve':0,
            'constant':constant,'proportional':ratio*c,
            'depth':geom[0]+geom[1]*np.log(data.d.to_numpy()/250),
            'linear_c_N':linear[0]*c+linear[1]*N,
            'Niwa_floor':N-c,'Niwa_recal_floor':niwa_coef*N-c,'Phoeuk_floor':P-c,'Zsutty_floor':Z-c,
        }.items():
            out[key]=(c+np.maximum(0,extra))*area
        return out
    return forecast,dict(alpha=alpha,ell=ell,constant=constant,ratio=ratio,bridge=bridge,geom=geom.tolist(),linear=linear.tolist(),niwa_coef=niwa_coef)
if __name__=='__main__':
    import json
    print(json.dumps(fit(training())[1],indent=2))
