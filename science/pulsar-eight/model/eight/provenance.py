from eight_features import *
def matrix(seed):
    tr,v,t=split(seed)
    sc=StandardScaler().fit(X[tr]);p=sc.transform(X[tr][y[tr]==1])
    near=cKDTree(p).query(p,k=6)[1][:,1:]
    rng=np.random.RandomState(12);k=(y[tr]==0).sum()-len(p)
    row,col=np.divmod(rng.randint(0,near.size,size=k),near.shape[1])
    new=sc.inverse_transform(p[row]+rng.uniform(size=(k,1))*(p[near[row,col]]-p[row]))
    return np.r_[X[tr],new,X[v],X[t]],np.r_[y[tr],np.full(k,2,int)],v,t
def one(seed):
    x,z,v,t=matrix(seed)
    k=np.sum(z==1)/np.sum(z==2)
    d={};ratio={}
    for name,U in [('raw',x),('moment',shape(x))]:
        a=StandardScaler().fit(U[:len(z)]).transform(U).clip(-6,6)
        b=a[:len(z)];q=a[len(z):]
        models=[('tree',XGBClassifier(n_estimators=150,n_jobs=1,learning_rate=.055,max_depth=4,random_state=seed)),('lr',LogisticRegression(C=.1,max_iter=600)),('net',MLPClassifier((20,),alpha=.35,max_iter=60,random_state=seed))]
        A=[m.fit(b,z).predict_proba(q).clip(1e-6,1) for _,m in models]
        for j,w in [('real',0),('balanced',.5),('interpolated',1),('all',-1)]:
            def predict(p):
                r=(1-w)*p[:,1]+w*k*p[:,2] if w>=0 else p[:,1]+p[:,2]
                return np.clip(np.log(r/p[:,0]),-9,9)
            d[name+'_'+j]=np.average([predict(h) for h in A],axis=0,weights=[2,1,2])
        ratio[name]=np.mean([h[:,2]/(h[:,1]+h[:,2]) for h in A],axis=0)
    for j in ['real','balanced','interpolated','all']:
        d['joint_'+j]=(d['raw_'+j]+2*d['moment_'+j])/3
    rows=[]
    for name,s in d.items():
        for how,c in [('default',0),('valid',threshold(y[v],s[:len(v)]))]:
            rows.append(dict(seed=seed,model=name,gate=how,**score(y[t],s[len(v):],c)))
    pd.DataFrame(dict(row=np.r_[v,t],label=y[np.r_[v,t]],part=['valid']*len(v)+['test']*len(t),raw_ratio=ratio['raw'],moment_ratio=ratio['moment'],**d)).to_csv(root/f'provenance-{seed}.csv',index=False)
    return rows
if __name__=='__main__':
    out=[]
    for seed in range(511683,511688):
        out.extend(one(seed));r=pd.DataFrame(out);r.to_csv(root/'provenance-scores.csv',index=False)
        q=r.groupby(['model','gate'])[['f1','tp','fp','fn','ap','auc']].mean();q.to_csv(root/'provenance-means.csv')
        print(seed,q.loc['joint_balanced'].round(5).to_string(),flush=True)
