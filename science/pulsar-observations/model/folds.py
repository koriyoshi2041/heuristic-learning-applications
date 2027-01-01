from common import *
from lattice import features
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.svm import SVC
from scipy.special import logit
from scipy.spatial import cKDTree
from xgboost import XGBClassifier
def fixed():
    folds=[j for _,j in StratifiedKFold(5,shuffle=True,random_state=20270101).split(N,y)]
    for k in range(5):
        a=folds[k];b=folds[(k+1)%5]
        c=np.concatenate([folds[(k+j)%5] for j in range(2,5)])
        assert len(set(c)|set(b)|set(a))==len(N)==len(c)+len(b)+len(a)
        yield c,b,a
def targeted(x,f):
    m,s,a,b,u,v,h,t=x.T
    z=(255-m)/s
    A=(a*a+1)/(b+3);B=(h*h+1)/(t+3)
    p=f[:,38];D=f[:,87]
    gap=np.arcsinh(t-h*h)
    # Ties between background skewness, concentration, and dispersion.
    return np.column_stack([np.clip(a,-.5,2.5),np.clip(p,-.6,1.5),f[:,22],f[:,26],f[:,43],
      f[:,9],f[:,15],np.clip(z,1,6),np.arcsinh(b),A,(a-p),np.log(s),s/m,
      D,gap,B,np.log(v),np.log1p(u),f[:,58],f[:,64],np.clip(h,-3,8),np.arcsinh(t),
      (a-1)*gap,A*B,p*np.log1p(u),p*np.log(v),f[:,43]*B,f[:,26]*D,(s-45)*gap])
def models(X0,x,y0,seed):
    scale=StandardScaler().fit(X0)
    A=np.clip(scale.transform(X0),-6,6);B=np.clip(scale.transform(x),-6,6)
    v={}
    for key,m in [('lr',LogisticRegression(C=.2,max_iter=800)),('rbf',SVC(C=3,gamma='scale')),
                  ('xgb',XGBClassifier(n_jobs=1,n_estimators=130,max_depth=3,learning_rate=.06,random_state=seed)),
                  ('hist',HistGradientBoostingClassifier(max_iter=90,max_leaf_nodes=12,learning_rate=.06,early_stopping=False,random_state=seed)),
                  ('nn',MLPClassifier((24,),random_state=seed,alpha=.25,max_iter=130))]:
        m.fit(A,y0)
        v[key]=m.decision_function(B) if hasattr(m,'decision_function') else logit(np.clip(m.predict_proba(B)[:,1],.0001,.9999))
    return v
def distance(a,b,y0):
    t=StandardScaler().fit(a);x=np.clip(t.transform(a),-6,6);q=np.clip(t.transform(b),-6,6)
    d=[cKDTree(x[y0==k]).query(q,k=20)[0] for k in [0,1]]
    return np.log(d[0][:,:8].mean(1)/d[1][:,:8].mean(1))
def recombine(v,k,idx):
    a=np.column_stack([v[n] for n in k])
    return np.clip((a-a[idx].mean(0))/a[idx].std(0),-6,6).mean(1)
def one(tr,v,t,seed):
    j=np.r_[v,t];F=features(X);A=targeted(X,F);R={}
    mid=np.flatnonzero((X[v,2]>.4)&(X[v,2]<1.8))
    for tag,x in [('raw',X),('target',A),('mom',F)]:
        p=models(x[tr],x[j],y[tr],seed)
        R.update({tag+'_'+q:s for q,s in p.items()})
        R[tag]=recombine(p,list(p),mid)
    R['near_raw']=distance(X[tr],X[j],y[tr])
    R['near_profile']=distance(A[tr,:13],A[j,:13],y[tr])
    R['near_joint']=distance(A[tr,:21],A[j,:21],y[tr])
    R['rawbase']=recombine(R,['raw']*5+['near_raw'],mid)
    R['momentbase']=recombine(R,['mom']*5+['near_joint'],mid)
    R['physical']=recombine(R,['target']*3+['mom']*2+['raw']*2+['near_profile','near_joint'],mid)
    R['simple']=recombine(R,['target_lr','target_xgb','target_nn','near_profile'],mid)
    R['combined']=recombine(R,['raw','target','mom'],mid)
    R['profile']=F[j,38]
    R['skew']=X[j,2]
    d=pd.DataFrame(dict(row=t,label=y[t],fold=seed))
    rows=[]
    for k,s in R.items():
        cut=threshold(y[v],s[:len(v)])
        a=s[len(v):];d[k]=a;d[k+'_pred']=(a>=cut).astype(int)
        rows.append(dict(fold=seed,model=k,**score(y[t],a,cut)))
    return d,rows
def summarize(results):
    assert np.array_equal(np.sort(results.row),N)
    rows=[]
    for k in results:
        if not k.endswith('_pred'):continue
        tp=np.sum((results[k]==1)&(results.label==1))
        fp=np.sum((results[k]==1)&(results.label==0))
        fn=1639-tp
        rows.append([k[:-5],tp,fp,fn,2*tp/(2*tp+fp+fn)])
    d=pd.DataFrame(rows,columns='model tp fp fn global_f1'.split())
    a=pd.read_csv(root/'foldmetrics.csv').groupby('model')[['f1','ap','auc','r90']].mean()
    h=d.join(a,on='model').sort_values('global_f1',ascending=False)
    h.to_csv(root/'summary.csv',index=False)
    print(h.head(7).round(6).to_string(index=False))
if __name__=='__main__':
    preds=[];rows=[]
    for k,(tr,v,t) in enumerate(fixed()):
        r,q=one(tr,v,t,k);preds.append(r);rows.extend(q)
        pd.concat(preds).to_csv(root/'predictions.csv',index=False)
        a=pd.DataFrame(rows)
        a.to_csv(root/'foldmetrics.csv',index=False)
        print(k,a[a.model.isin(['rawbase','physical','momentbase','combined'])].groupby('model').f1.mean().round(6).to_dict(),flush=True)
    summarize(pd.concat(preds))
