from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from common import split,X,y,N,threshold,score
from sklearn.model_selection import StratifiedKFold
import numpy as np,pandas as pd
from scipy.special import logit
parts=[h for _,h in StratifiedKFold(5,shuffle=True,random_state=5112022).split(X,y)]
def folds(seed):
    i=seed-5112022
    t=parts[i];v=parts[(i+1)%5]
    u=np.setdiff1d(N,np.r_[t,v]);np.random.RandomState(seed).shuffle(u)
    return u,v,t
def go(kind):
    if kind=='keras':
        import bridge as b
        b.split=folds
    else:
        import first,eight_features as e,provenance as a
        e.split=a.split=folds
    rows=[]
    for i in range(5):
        seed=5112022+i
        tr,v,t=folds(seed);j=np.r_[v,t];r=len(v);p0=np.mean(y[tr])
        if kind=='keras':
            preds,vv,tt,err=b.exact(seed,True)
            assert np.array_equal(v,vv) and np.array_equal(t,tt)
            pred=pd.DataFrame(dict(row=j,label=y[j],part=['valid']*r+['test']*len(t),**preds))
            pred.to_csv(base/f'keras-{seed}-train_smote.csv',index=False)
            out={k:(s,np.nextafter(.5,np.inf),1-p0) for k,s in preds.items()}
        else:
            e.train(seed);a.one(seed)
            idx=np.where((X[v,2]>.4)&(X[v,2]<1.8))[0]
            s=first.merge(first.models(first.features(X),tr,j,seed),idx)
            q=pd.read_csv(base/f'challenge-{seed}.csv',float_precision='round_trip')
            z=pd.read_csv(base/f'provenance-{seed}.csv',float_precision='round_trip')
            for d in [q,z]:assert np.array_equal(d.row,j) and np.array_equal(d.label,y[j])
            out={'mom':(s,None,None),'joint':(q.joint.to_numpy(),0.,-logit(p0)),'joint_balanced':(z.joint_balanced.to_numpy(),0.,None),'raw_balanced':(z.raw_balanced.to_numpy(),0.,None)}
            pd.DataFrame(dict(row=j,label=y[j],part=q.part,**{k:a[0] for k,a in out.items()})).to_csv(base/f'rotation-{seed}.csv',index=False)
        for k,(s,c,h) in out.items():
            for tag,cut in [('default',c),('prior',h),('valid',threshold(y[v],s[:r]))]:
                if cut is None:continue
                rows.append(dict(seed=seed,model=k,gate=tag,**score(y[t],s[r:],cut)))
        d=pd.DataFrame(rows);d.to_csv(base/f'rotation-{kind}.csv',index=False)
        a1=d.groupby(['model','gate'])[['tp','fp','fn']].sum()
        a1['f1']=2*a1.tp/(2*a1.tp+a1.fp+a1.fn)
        a1.to_csv(base/f'rotation-{kind}-pool.csv')
        print(seed,a1.round(6).to_string(),flush=True)
if __name__=='__main__':go(sys.argv[1])
