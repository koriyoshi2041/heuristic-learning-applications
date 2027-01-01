from historical import *
from sklearn.model_selection import StratifiedGroupKFold
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def groups():
    # Edges link close period and dispersion values even if labels differ. No row or labels enter the matching.
    P,d=E[:,11],E[:,13]
    a=np.c_[np.log(P)/.0002,np.log(20+d)/.05]
    v=cKDTree(a).query_pairs(r=1,output_type='ndarray')
    G=coo_matrix((np.ones(len(v)),v.T),shape=(len(N),len(N)))
    n,g=connected_components(G,directed=False)
    return g
def sets():
    yield 'rows',StratifiedKFold(5,shuffle=True,random_state=20270102).split(N,y)
    yield 'groups',StratifiedGroupKFold(5,shuffle=True,random_state=20270103).split(N,y,groups=groups())
def fit_tree(z,tr,ts,key,seed):
    k=XGBClassifier(n_jobs=1,max_depth=4,n_estimators=170,colsample_bytree=.8,subsample=.88,random_state=seed,learning_rate=.06)
    return logit(np.clip(k.fit(z[tr],y[tr]).predict_proba(z[ts])[:,1],.00001,.99999))
def run():
    T=np.load(root/'catalog.npy')
    a0=derived()
    fixedT=astro(T)
    g=groups()
    # A direct period/DM reference. Compare standard tree access to both representations.
    M=np.column_stack([All,T]);L=np.c_[All,T[:,27]]
    rows=[]
    for mode,k in sets():
        preds=[]
        for i,(tr,ts) in enumerate(k):
            if mode=='groups':assert not len(np.intersect1d(g[tr],g[ts]))
            A={}
            for name,z in [('mphil_selected',selected),('mphil_30',All),('mphil_8',X)]:
                A[name]=xgb(z,tr,ts)-.5
            for name,z in [('raw8',X),('raw30',All),('phys30',a0),('direct',L),('all_ref',M),('phys_ref',fixedT)]:
                A[name]=fit_tree(z,tr,ts,name,42267+i)
            A['joint30']=(A['raw30']+2*A['phys30'])/3
            A['joint_ref']=(A['all_ref']+2*A['phys_ref'])/3
            for name,r in A.items():
                rows.append(dict(mode=mode,fold=i,model=name,**score(y[ts],r,0.)))
            preds.append(pd.DataFrame(dict(row=ts,label=y[ts],fold=i,group=g[ts],**A)))
            print(mode,i,[(n,round(f1_score(y[ts],A[n]>=0),4)) for n in ('mphil_selected','joint30','joint_ref')],flush=True)
            pd.DataFrame(rows).to_csv(root/'confirmed-scores.csv',index=False)
        d=pd.concat(preds)
        assert np.array_equal(np.sort(d.row),N)
        d.to_csv(root/f'confirmed-{mode}.csv',index=False)
        b=pd.DataFrame([dict(model=k,**score(d.label.to_numpy(),d[k].to_numpy(),0.)) for k in A]).sort_values('f1',ascending=False)
        b.to_csv(root/f'confirmed-{mode}-mean.csv',index=False)
        print(mode,b.round(5).to_string(index=False),flush=True)
if __name__=='__main__':run()
