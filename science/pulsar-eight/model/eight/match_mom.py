from rotation import folds,base
import first,provenance
from eight_features import *
provenance.split=folds
def run(seed):
    x,z,v,t=provenance.matrix(seed);z=(z>0).astype(int)
    tr,j=np.arange(len(z)),np.arange(len(z),len(x))
    first.y=z
    idx=np.flatnonzero((X[v,2]>.4)&(X[v,2]<1.8))
    preds={};rows=[]
    for k,u in [('trim',features(x)),('raw',x)]:
        models=first.models(u,tr,j,seed)
        preds[k]=first.merge(models,idx)
        preds.update({k+'_'+q:a for q,a in models.items()})
    for k,p in preds.items():
        cut=threshold(y[v],p[:len(v)])
        rows.append(dict(seed=seed,model=k,**score(y[t],p[len(v):],cut)))
    pd.DataFrame(dict(row=np.r_[v,t],label=y[np.r_[v,t]],part=['valid']*len(v)+['test']*len(t),**preds)).to_csv(base/f'matched-{seed}.csv',index=False)
    return rows
if __name__=='__main__':
    out=[]
    for s in range(5112022,5112027):
        out+=run(s);q=pd.DataFrame(out);q.to_csv('matched.csv',index=False)
        a=q.groupby('model')[['tp','fp','fn']].sum();a['f1']=2*a.tp/(2*a.tp+a.fp+a.fn)
        a.to_csv('matched-pool.csv');print(s,a.loc[['trim','raw']].round(6).to_string(),flush=True)
