from folds import *
# Standardized skewness a and excess kurtosis b of Gaussian noise + Bernoulli pulse.
def duty(z,n):
    m,s,a,b=z.T
    tmin=np.full(len(a),1e-9);tmax=.25-tmin
    r=b/np.maximum(abs(a),1e-6)**(4/3)
    for _ in range(36):
        h=.5*(tmin+tmax)
        g=(1-6*h)/np.cbrt(h*(1-4*h)**2)
        tmin=np.where(g>r,h,tmin);tmax=np.where(g>r,tmax,h)
    d=.5*(1-np.sqrt(1-4*h))
    u=(abs(a)*np.sqrt(h/(1-4*h)))**(2/3)
    v=np.maximum(1-u,1e-5)
    amp=np.sqrt(u/h)
    mu=np.where(a>=0,m,255-m)/s
    left=(mu-d*amp)/np.sqrt(v)
    right=(255/s-mu-(1-d)*amp)/np.sqrt(v)
    dn=np.maximum(d*n,1.01)
    nl=n*(1-d)
    from scipy.special import ndtri
    zl=ndtri((nl-.375)/(nl+.25))
    zr=ndtri((dn-.375)/(dn+.25))
    return np.arcsinh(np.column_stack([n*d,np.sign(a)*n*d,np.log(d),u,1-u,np.log(v),amp,
      amp/np.sqrt(v),amp*s,s*np.sqrt(v),np.sqrt(n*u/v),np.sqrt(n*u),mu-d*amp,left,right,
      zl-left,right-zr,(zl-left)**2+(right-zr)**2,left+right,np.abs(left-right),u>1]))
def blocks():
    F=features(X);A=targeted(X,F)
    B=duty(X[:,:4],128);C=duty(X[:,4:],1196)
    D=np.column_stack([A,B,C,B[:,0]*C[:,0],B[:,10]-C[:,10],B[:,11]*C[:,11],B[:,15]+C[:,15],B[:,15]*B[:,16],B[:,0]*B[:,10]])
    return dict(raw=X,target=A,duty=D)
def engine(z,y0,t,seed):
    sc=StandardScaler().fit(z)
    a=np.clip(sc.transform(z),-6,6);b=np.clip(sc.transform(t),-6,6)
    cols=[]
    for model in [MLPClassifier((24,),alpha=.24,max_iter=118,random_state=seed),MLPClassifier((16,8),alpha=.24,max_iter=118,random_state=seed+100),XGBClassifier(n_jobs=1,n_estimators=130,max_depth=3,learning_rate=.06,random_state=seed),LogisticRegression(C=.3,max_iter=600)]:
        p=model.fit(a,y0).predict_proba(b)[:,1]
        cols.append(logit(np.clip(p,.0001,.9999)))
    return np.column_stack(cols)
def train(tr,ts,seed):
    data={}
    y0=y[tr];mid=(X[tr,2]>.4)&(X[tr,2]<1.8)
    for name,z in blocks().items():
        f=StratifiedKFold(3,shuffle=True,random_state=seed)
        a=np.empty((len(tr),4));b=[]
        for k,(i,j) in enumerate(f.split(tr,y0)):
            q=engine(z[tr[i]],y0[i],z[np.r_[tr[j],ts]],seed+k)
            a[j]=q[:len(j)];b.append(q[len(j):])
        h=np.clip((np.vstack([a,np.mean(b,axis=0)])-a[mid].mean(0))/a[mid].std(0),-5,5)
        data[name]=h.mean(1)
        data[name+'_nn']=h[:,:2].mean(1)
    data['pulse']=(2*data['duty']+data['target']+data['raw'])/4
    data['pulse_nn']=(2*data['duty_nn']+data['target_nn']+data['raw_nn'])/4
    a=LogisticRegression(C=.1,max_iter=400)
    w=np.column_stack(list(data.values())[:6])
    data['stack']=a.fit(w[:len(tr)],y0).decision_function(w)
    return data
def trial(seed):
    tr,ts=train_test_split(N,test_size=.3,stratify=y,random_state=seed)
    d=train(tr,ts,seed)
    t=pd.DataFrame(dict(row=np.r_[tr,ts],part=['oof']*len(tr)+['test']*len(ts),label=y[np.r_[tr,ts]],**d))
    t.to_csv(root/f'duty-{seed}.csv',index=False)
    a=[]
    for name,z in d.items():
        cut=threshold(y[tr],z[:len(tr)])
        a.append(dict(seed=seed,method=name,**score(y[ts],z[len(tr):],cut)))
    src=root.parent/'advance'/('istj' if seed==42 else f'seed{seed}')
    c=pd.read_csv(src/'rebalanced.csv')
    h=pd.read_csv(src/'rebalanced_pred.csv').set_index('row').loc[ts]
    assert np.array_equal(h.label,y[ts])
    for name in ['raw_stack','shape_only','shrink']:
        k=c.loc[c.method==name,'cut'].iloc[0]
        r=score(y[ts],h[name].to_numpy(),k)
        assert abs(r['f1']-c.loc[c.method==name,'f1'].iloc[0])<1e-8
        a.append(dict(seed=seed,method='prior/'+name,**r))
    return a
if __name__=='__main__':
    rows=[]
    for seed in [42,3902,3903,3904]:
        rows.extend(trial(seed))
        t=pd.DataFrame(rows)
        t.to_csv(root/'duty-scores.csv',index=False)
        means=t.groupby('method')[['f1','ap','auc','r90']].mean().sort_values('f1',ascending=False)
        means.to_csv(root/'duty-mean.csv');print(seed,means.round(6).to_string(),flush=True)
