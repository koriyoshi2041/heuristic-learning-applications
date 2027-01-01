from catalog import *
def astro(T):
    period,s,d,w=E[:,11:15].T
    a=T[:,27:36]
    z=a[:,5]/(period*w+.05)
    b=np.column_stack([a[:,4]*540,z,a[:,4]*s,z*s,a[:,4]/w,a[:,4]*540*s/w,z*s/w,a[:,3]/np.sqrt(w),a[:,6]*s,a[:,3]*s,a[:,5]*s])
    m=np.column_stack([T,b])
    m[:,[3,12,21,30,39,48]]*=1e6
    m[:,[4,13,22,31,40,49]]*=1e4
    return np.c_[derived(),np.arcsinh(m)]
def experiment():
    T=np.load(root/'catalog.npy');F=astro(T)
    rows=[]
    for seed in range(511683,511688):
        tr,v,t=split(seed);j=np.r_[v,t]
        p=pd.read_csv(root/f'thirty-{seed}.csv')
        assert np.array_equal(p.row,j) and np.array_equal(p.label,y[j])
        R=family(F,tr,j,seed)
        R['historic']=(3*R['blend']+R['xgb']+p.our30.to_numpy())/5
        R['historic_tree']=(3*R['xgb']+1.6*R['ext'])/4.6
        R['direct_match']=-T[j,27]
        R['without_ref']=p.our30.to_numpy()
        a=pd.DataFrame(dict(row=j,part=['val']*len(v)+['test']*len(t),label=y[j],**R))
        a.to_csv(root/f'history-{seed}.csv',index=False)
        for k,u in R.items():
            cut=threshold(y[v],u[:len(v)])
            rows.append(dict(split=seed,method=k,**score(y[t],u[len(v):],cut)))
        d=pd.DataFrame(rows)
        d.to_csv(root/'history-scores.csv',index=False)
        q=d.groupby('method')[['f1','tp','fp','fn','ap','auc','r90']].mean().sort_values('f1',ascending=False)
        q.to_csv(root/'history-mean.csv');print(seed,q.head(5).round(6).to_string(),flush=True)
if __name__=='__main__':experiment()
