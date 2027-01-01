from lattice import *
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier
from scipy.special import logit
from scipy.spatial import cKDTree
def load_previous(seed,tr,j):
    data={}
    for tag in ['dsnn','match','author']:
        t=pd.read_csv(root.parent/'advance'/f'{tag}_{seed}.csv')
        assert set(t.row)==set(j) and not (set(t.row)&set(tr))
        t=t.set_index('row').loc[j]
        assert np.array_equal(t.label,y[j]) and np.all(t.split.iloc[:3580]=='val')
        for col in t.columns[2:]:data[tag+'/'+col]=t[col].to_numpy()
    return data
def models(x,tr,j,seed):
    fit=StandardScaler().fit(x[tr])
    A=np.clip(fit.transform(x[tr]),-7,7);B=np.clip(fit.transform(x[j]),-7,7)
    scores={}
    for name,model in [('svm',SVC(C=4)),('lr',LogisticRegression(C=.3,max_iter=1000)),('xgb',XGBClassifier(n_estimators=180,max_depth=4,learning_rate=.045,n_jobs=1,random_state=seed)),('ext',ExtraTreesClassifier(n_estimators=180,max_features=.4,min_samples_leaf=2,n_jobs=1,random_state=seed)),('mlp',MLPClassifier(hidden_layer_sizes=(32,16),alpha=.15,max_iter=160,random_state=seed))]:
        f=model.fit(A,y[tr])
        if hasattr(f,'decision_function'):s=f.decision_function(B)
        else:s=logit(np.clip(f.predict_proba(B)[:,1],.0005,.9995))
        scores[name]=s
    ds=[cKDTree(A[y[tr]==c]).query(B,k=12)[0] for c in [0,1]]
    scores['knn']=np.log((ds[0].mean(1)+1e-8)/(ds[1].mean(1)+1e-8))
    return scores
def merge(scores,idx):
    a=np.column_stack(list(scores.values()))
    return ((a-a[idx].mean(0))/np.maximum(.00001,a[idx].std(0))).clip(-6,6).mean(1)
def trial(seed):
    tr,va,ts=split(seed);j=np.r_[va,ts];z=X[j];idx=np.where((z[:len(va),2]>.4)&(z[:len(va),2]<1.8))[0]
    p=load_previous(seed,tr,j)
    for label,x in [('raw',X),('mom',features(X))]:
        s=models(x,tr,j,seed)
        p.update({label+'_'+k:v for k,v in s.items()});p[label]=merge(s,idx)
    p['joint']=.5*(p['raw']+p['mom'])
    p['priorMix']=merge({k:v for k,v in p.items() if k in ['raw','mom','match/raw_checks']},idx)
    t=pd.DataFrame(dict(row=j,part=np.where(np.arange(len(j))<len(va),'val','test'),label=y[j],**p));t.to_csv(root/f'first-{seed}.csv',index=False)
    rows=[]
    for name,s in p.items():
        cut=threshold(y[va],s[:len(va)])
        rows.append(dict(seed=seed,model=name,**score(y[ts],s[len(va):],cut)))
    return rows
if __name__=='__main__':
    rows=[]
    for seed in range(511683,511688):
        rows.extend(trial(seed));d=pd.DataFrame(rows)
        d.to_csv(root/'first-scores.csv',index=False)
        t=d.groupby('model')[['f1','ap','auc','tp','fp','fn','r90']].mean().sort_values('f1',ascending=False)
        print(seed,t.head(5).round(5).to_string(),flush=True)
        t.to_csv(root/'first-mean.csv')
