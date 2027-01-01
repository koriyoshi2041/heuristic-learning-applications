from duty import *
from scipy.special import expit
from sklearn.metrics import log_loss
def proxy():
    A=duty(X[:,:4],128);P=np.sinh(A);D=np.sinh(duty(X[:,4:],1196))
    m,s,a,b,u,v,h,t=X.T
    d=P[:,0]/128
    # Rectangular pulse over white noise. SNR = (mean excess/background SD) sqrt(n*(1-d)/d)
    # The fourth is the mismatch between extrema expected from Gaussian noise and those observed.
    return np.column_stack([a,P[:,10],P[:,0],P[:,17],P[:,10]*np.sqrt(d/(1-d)),D[:,10],D[:,0],D[:,17]])
def xgb(z,tr,ts):
    s=StandardScaler().fit(z[tr])
    m=XGBClassifier(n_jobs=1,random_state=0,n_estimators=100,learning_rate=.3942,subsample=.2972,colsample_bytree=.4165,gamma=.1522,max_depth=3,min_child_weight=7,tree_method='exact',base_score=.5)
    return m.fit(s.transform(z[tr]),y[tr]).predict_proba(s.transform(z[ts]))[:,1]
def trial(tr,ts,seed):
    c={};p=train(tr,ts,seed);z=blocks();z['proxy']=proxy()
    for name,u in z.items():
        c['xgb_'+name]=(xgb(u,tr,ts),.5)
    for name,s in p.items():
        c[name]=(s[len(tr):],threshold(y[tr],s[:len(tr)]))
    rows=[];t=pd.DataFrame(dict(row=ts,label=y[ts],split=seed))
    for name,(s,cut) in c.items():
        t[name]=s;t[name+'_pred']=(s>=cut).astype(int)
        rows.append(dict(method=name,split=seed,**score(y[ts],s,cut)))
    return rows,t
if __name__=='__main__':
    rows=[];pred=[]
    for k,(tr,ts) in enumerate(StratifiedKFold(5,shuffle=True,random_state=20270102).split(N,y)):
        r,t=trial(tr,ts,810101+k)
        rows.extend(r);pred.append(t)
        a=pd.DataFrame(rows);a.to_csv(root/'nested-scores.csv',index=False)
        u=pd.concat(pred)
        u.to_csv(root/'nested-pred.csv',index=False)
        m=a.groupby('method')[['f1','ap','auc','r90']].mean()
        m['pool']=[f1_score(u.label,u[n+'_pred']) for n in m.index]
        m=m.sort_values('pool',ascending=False)
        m.to_csv(root/'nested-mean.csv')
        print(k,m.head(5).round(5).to_string(),flush=True)
    assert np.array_equal(np.sort(u.row),N)
