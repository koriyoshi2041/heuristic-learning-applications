"""Independent volumetric-change experiment. See DOI 10.3151/jact.14.229.
Figure 1 and Tables 3, 5, 6 and 7. No recalibration. All stresses MPa.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
# N and LN shear spans are 650 mm and 1750 mm.
t=pd.DataFrame({
'beam':'NA1 NA2 NB1 NC1 NC2 ND1 ND2 NE1 NE2 NF1 LNA1 LNA2 LNC1 LNC2 LND1 LND2'.split(),
'fc':[30.2,30.8,29.7,29.5,28.1,26.8,30.4,25.2,25.2,23.4,32.6,32.6,31.5,31.5,30,30],
'Pcr_kN':[112,96,97,125,123,124,131,132,136,151,224,230,233,206,238,254],
'Pu_total_kN':[151,167,133,170,157,218,162,217,207,316,224,230,233,268,241,254],
'eps_bottom_micro':[-101,-131,-118,-101,-79,23,-4,75,53,218,-82,-67,-46,-54,0,-25],
'printed_Niwa':[1.76,1.77,1.75,1.75,1.72,1.69,1.77,1.66,1.66,1.62,1.45,1.45,1.43,1.43,1.41,1.41]})
big=t.beam.str.startswith('L')
d=np.where(big,500,190)
s=np.where(big,1750,650)/d
r=np.where(big,4560,1588.8)/(200*d)
f=t.fc.to_numpy()
u=r*200000/(4700*np.sqrt(f))
N=.2*(100*r*f)**(1/3)*(1000/d)**.25*(.75+1.4/s)
C=.33768138821207766*(np.sqrt(u*u+2*u)-u)*np.sqrt(f)*(1000/d)**.25*(.75+1.4/s)
print('check table 7 rounded Niwa max abs difference',abs(t.printed_Niwa-N).max())
assert abs(t.printed_Niwa-N).max()<.012
t['ultimate']=t.Pu_total_kN*500/(200*d)
t['diagonal']=t.Pcr_kN*500/(200*d)
t['Compression']=C
t['Niwa']=N
t['Phoeuk25']=.57*np.clip((2700/d)**(1/3),1,2.7)*np.clip(s**-1.2,.22,1)*(100*np.minimum(r,.06)*np.minimum(f,80))**(1/3)
t['Zsutty']=2.21*(r*f/s)**(1/3)
err=abs(t[['Compression','Niwa','Phoeuk25','Zsutty']].div(t.ultimate,axis=0)-1)*100
print(pd.DataFrame(dict(all=err.mean(),small=err[~big].mean(),large=err[big].mean())))
for name,mask in [('small',~big),('large',big)]:
 print(name,'rho Spearman error vs initial strain',spearmanr(t.eps_bottom_micro[mask],(t.ultimate/C)[mask]).statistic)
 print('median peak to diagonal',np.median((t.ultimate/t.diagonal)[mask]))
print(t.round(3).to_string(index=False))
t.to_csv(Path(__file__).with_name('external.csv'),index=False)
# Exploratory second analysis on these same data, leave an entire mix out.
mix=t.beam.str[-2].to_numpy()
strain=t.eps_bottom_micro.to_numpy()/100
for idx,base in enumerate([N,C]):
    for target,label in [(t.ultimate,'ultimate'),(t.diagonal,'diagonal'),(t.ultimate/t.diagonal,'reserve')]:
        baseline=np.ones_like(N) if label=='reserve' else base
        for mode in ['size','size_strain']:
            W=np.stack([np.ones(len(d)),np.log(d/190),strain],axis=1)
            if mode=='size': W=W[:,:2]
            out=np.zeros_like(N)
            for ma in np.unique(mix):
                tr=mix!=ma
                coef=np.linalg.lstsq(W[tr],np.log(target.to_numpy()[tr]/baseline[tr]),rcond=None)[0]
                out[~tr]=baseline[~tr]*np.exp(W[~tr]@coef)
            print(idx,label,mode,'leave mix out MAPE',100*np.mean(abs(out/target-1)),'beta',np.linalg.lstsq(W,np.log(target/baseline),rcond=None)[0])
            t[f'{idx}_{label}_{mode}']=out
t.to_csv(Path(__file__).with_name('external.csv'),index=False)
# Same-observable variants inspired by Nakarai et al. (5)–(6).
# Replace the unobserved cracking strain by a nominal elastic estimate at x=a−1.5d.
# Replace the zero-stress reference strain by bottom-bar prestrain for all variants.
# Residual intercept and log depth are refit identically in each training fold.
from scipy.optimize import minimize_scalar
kn=np.sqrt(u*u+2*u)-u
eref=1e6*N*(s-1.5)/(200000*r*(1-kn/3))
e0=t.eps_bottom_micro.to_numpy()
W=np.stack([np.ones(len(d)),np.log(d/190)],axis=1)
print('elastic reference range microstrain',eref.min(),eref.max())
for target,label in [(t.ultimate,'ultimate'),(t.diagonal,'diagonal')]:
    for mode in ['elastic','free_constant','free_elastic']:
        out=np.zeros_like(N)
        for ma in np.unique(mix):
            tr=mix!=ma
            def fitted(theta):
                ehat=np.ones(len(N))*theta if mode=='free_constant' else theta*eref
                assert np.all(ehat>e0)
                eff=N*(ehat/(ehat-e0))**(1/3)
                coef=np.linalg.lstsq(W[tr],np.log(target.to_numpy()[tr]/eff[tr]),rcond=None)[0]
                return eff*np.exp(W@coef)
            bounds=(300,5000) if mode=='free_constant' else (.8,10)
            theta=1. if mode=='elastic' else minimize_scalar(lambda th:np.mean(np.log(fitted(th)[tr]/target.to_numpy()[tr])**2),bounds=bounds,method='bounded').x
            out[~tr]=fitted(theta)[~tr]
        print(label,mode,'leave mix out MAPE',100*np.mean(abs(out/target-1)))
        t[f'effective_{label}_{mode}']=out
t.to_csv(Path(__file__).with_name('external.csv'),index=False)
# Influence diagnostics. First remove one entire mix and repeat all residual fits.
for drop in np.unique(mix):
    keep=mix!=drop
    errors=[]
    for addstrain in [False,True]:
        W=np.stack([np.ones(len(d)),np.log(d/190),strain],axis=1)
        if not addstrain: W=W[:,:2]
        out=np.zeros_like(N)
        for ma in np.unique(mix[keep]):
            tr=(mix!=ma)&keep
            te=(mix==ma)&keep
            coef=np.linalg.lstsq(W[tr],np.log(t.ultimate.to_numpy()[tr]/N[tr]),rcond=None)[0]
            out[te]=N[te]*np.exp(W[te]@coef)
        errors.append(100*np.mean(abs(out[keep]/t.ultimate[keep]-1)))
    print('omit mix',drop,'base, prestrain',np.round(errors,3))
