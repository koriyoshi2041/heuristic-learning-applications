"""Forward evaluation with 2016 parameters. All shear values in kN unless stated."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from observations import external
folder=Path(__file__).resolve().parent
frozen={'Vu':([.34619138,-.53394366],[.38426877,-.46438017,.23077207]),
        'Vcr':([-.06899313,-.15232823],[-.04647446,-.11118892,.13647682])}
train=pd.read_csv(folder/'training16.csv')
big=train.beam.str.startswith('L')
train['b']=200
train['d']=np.where(big,500,190)
train['rho_percent']=np.where(big,4560.,1588.8)/train.b/train.d*100
train['ad']=np.where(big,1750,650)/train.d
train['eps_micro']=train.eps_bottom_micro
train['Vu']=train.Pu_total_kN/2
train['Vcr']=train.Pcr_kN/2
test=pd.DataFrame(external())
assert len(test)==56 and test.Vu.count()==32
def matrices(t):
    b,d,s,rp,f,e=[t[col].to_numpy() for col in ['b','d','ad','rho_percent','fc','eps_micro']]
    X=np.stack([np.ones(len(t)),np.log(d/190),e/100],axis=1)
    N=.2*(rp*f)**(1/3)*(1000/d)**.25*(.75+1.4/s)*b*d/1000
    u=(rp/100)*200000/(4700*np.sqrt(f))
    k=np.sqrt(u*u+2*u)-u
    ref=1e6*(N*1000/b/d)*(s-1.5)/(200000*rp/100*(1-k/3))
    return X,N,ref,e
A,base,r0,e0=matrices(train)
X,N,ref,e=matrices(test)
preds={}
for outcome in frozen:
    y=train[outcome].to_numpy()
    fixed={'Niwa':N}
    for name,coeff in zip(['Size','Strain'],frozen[outcome]):
        beta=np.linalg.lstsq(A[:,:len(coeff)],np.log(y/base),rcond=None)[0]
        assert max(abs(beta-np.array(coeff)))<1e-7
        fixed[name]=N*np.exp(X[:,:len(coeff)]@coeff)
    for mode in ['fixed_ref','const_fit','elastic_fit']:
        def model(theta):
            rtr=np.ones(len(base))*theta if mode=='const_fit' else theta*r0
            rte=np.ones(len(N))*theta if mode=='const_fit' else theta*ref
            tr=base*(rtr/(rtr-e0))**(1/3)
            te=N*(rte/(rte-e))**(1/3)
            b=np.linalg.lstsq(A[:,:2],np.log(y/tr),rcond=None)[0]
            return tr*np.exp(A[:,:2]@b),te*np.exp(X[:,:2]@b)
        bounds=(300,5000) if mode=='const_fit' else (.8,10)
        theta=1 if mode=='fixed_ref' else minimize_scalar(lambda th: np.mean(np.log(model(th)[0]/y)**2),bounds=bounds,method='bounded').x
        fixed[mode]=model(theta)[1]
        print(outcome,mode,'theta',theta)
    preds[outcome]=fixed
test['reserve']=test.Vu/test.Vcr
preds['reserve']={k:preds['Vu'][k]/preds['Vcr'][k] for k in preds['Vu']}
scores=[]
pairs=[]
for study in test.study.unique():
    for outcome,items in preds.items():
        use=(test.study==study)&test[outcome].notna()
        if not use.any(): continue
        obs=test.loc[use,outcome]
        data=pd.DataFrame(items)
        # Same depth, reinforcement and geometry. Average repeats by H/L, then H divided by L.
        means=pd.concat([test[['series','grade',outcome,'eps_micro']],data],axis=1).loc[use].groupby(['series','grade']).mean()
        ratio=means.xs('H',level=1)/means.xs('L',level=1)
        ratio['diff_eps']=means.xs('H',level=1).eps_micro-means.xs('L',level=1).eps_micro
        ratio=ratio.drop(columns='eps_micro').rename(columns={outcome:'observed'})
        ratio['study']=study
        ratio['target']=outcome
        pairs.append(ratio)
        for k in items:
            test[outcome+'_'+k]=data[k]
            ape=100*abs(data[k][use]/obs-1)
            scores.append([study,outcome,k,len(obs),ape.mean(),ape.groupby(test.series).mean().mean(),
                           100*abs(ratio[k]/ratio.observed-1).mean(),ratio.observed.mean(),ratio[k].mean(),sum((ratio.observed<1)==(ratio[k]<1))])
scores=pd.DataFrame(scores,columns='study target model n MAPE groupMAPE ratioMAPE observedHL predictedHL directions'.split())
print(scores.round(3).to_string(index=False))
pairs=pd.concat(pairs)
print(pairs.round(3).to_string())
print('physical consistency Vu<Vcr',sum(test[test.Vu.notna()].Vu_Strain<test[test.Vu.notna()].Vcr_Strain))
scores.to_csv(folder/'scores.csv',index=False)
pairs.to_csv(folder/'matched.csv')
test.to_csv(folder/'predictions.csv',index=False)
