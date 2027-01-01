from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from common import X,y,N,split,score,threshold
from lattice import features
import numpy as np,pandas as pd
from scipy.special import ndtri
from scipy.spatial import cKDTree
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from scipy.special import logit
from xgboost import XGBClassifier
def pulse(z,n,k):
    # Generalised Gaussian peak: E[g^j] = tau * j**(-k) for a sufficiently narrow peak.
    m,s,a,b=z.T
    t=np.geomspace(.15/n,.35,800)
    h=t/(2**k)-t*t
    g=t/(3**k)-3*t*t/(2**k)+2*t**3
    fourth=t/(4**k)-4*t*t/(3**k)+6*t**3/(2**k)-3*t**4-3*h*h
    use=(g>1e-6)&(h>0)
    rr=fourth[use]/g[use]**(4/3)
    assert np.all(np.diff(rr)<0)
    q=b/(np.maximum(abs(a),1e-6)**(4/3))
    u=np.interp(q,rr[::-1],t[use][::-1])
    amp=np.cbrt(abs(a)/np.interp(u,t,g))
    vf=amp**2*np.interp(u,t,h)
    noise=np.sqrt(np.maximum(1-vf,1e-4))
    mid=np.where(a>0,m,255-m)/s-u*amp
    left=mid/noise
    right=(255/s-mid-amp)/noise
    dn=np.maximum(n*u,1)
    ln=ndtri(1-.625/(n*(1-u)+.25))
    rn=ndtri(1-.625/(dn+.25))
    return np.column_stack([np.log(u),u*n,amp,vf,noise,mid,left,right,left-ln,right-rn,(left-ln)**2+(right-rn)**2,amp/noise,amp*np.sqrt(dn)/noise,s*noise,u*amp*s])
def shape(x):
    core=features(x)
    pa=pulse(x[:,:4],128,.5); ma=pulse(x[:,4:],1196,.5)
    box=pulse(x[:,:4],128,0)
    cols=[pa,ma,box,pa-box,pa-ma]
    for i in [0,1,3,4,9,10,11,12,13]:
        cols.append((pa[:,i]*ma[:,i])[:,None])
    return np.c_[core,np.arcsinh(np.column_stack(cols))]
def train(seed):
    tr,v,t=split(seed)
    va=np.r_[v,t]
    sc=StandardScaler().fit(X[tr]);p=sc.transform(X[tr][y[tr]==1])
    near=cKDTree(p).query(p,k=6)[1][:,1:]
    rng=np.random.RandomState(12);k=(y[tr]==0).sum()-len(p)
    row,col=np.divmod(rng.randint(low=0,high=near.size,size=k),near.shape[1])
    new=sc.inverse_transform(p[row]+rng.uniform(size=(k,1))*(p[near[row,col]]-p[row]))
    a=np.r_[X[tr],new];label=np.r_[y[tr],np.ones(k,int)]
    q=np.r_[a,X[va]]
    F=shape(q)
    d={}
    for tag,u in [('raw',q),('shape',F)]:
        norm=StandardScaler().fit(u[:len(a)])
        r=norm.transform(u).clip(-7,7);b=r[:len(a)];c=r[len(a):]
        for key,m in [('logistic',LogisticRegression(C=.1,max_iter=500)),('tree',XGBClassifier(n_jobs=1,n_estimators=155,max_depth=4,learning_rate=.055,random_state=seed)),('mlp',MLPClassifier((20,),max_iter=60,alpha=.35,random_state=seed))]:
            d[tag+'_'+key]=logit(m.fit(b,label).predict_proba(c)[:,1].clip(.0001,.9999))
        d[tag]=(d[tag+'_logistic']+2*d[tag+'_tree']+2*d[tag+'_mlp'])/5
    # Prior odds undo oversampling under an ideal class-independent sampling mechanism.
    d['joint']=(d['raw']+2*d['shape'])/3
    r=[];pred=pd.DataFrame(dict(row=va,label=y[va],part=['valid']*len(v)+['test']*len(t),**d))
    pred.to_csv(root/f'challenge-{seed}.csv',index=False)
    for name,s in d.items():
        for how,cut in [('hard',0.),('prior',-logit(y[tr].mean())),('valid',threshold(y[v],s[:len(v)]))]:
            r.append(dict(seed=seed,model=name,gate=how,**score(y[t],s[len(v):],cut)))
    return r
if __name__=='__main__':
    print('check',shape(X[:5]).shape,flush=True)
    rows=[]
    for seed in range(511683,511688):
        rows.extend(train(seed))
        d=pd.DataFrame(rows);d.to_csv(root/'challenge.csv',index=False)
        m=d.groupby(['model','gate'])[['f1','ap','auc','tp','fp','fn']].mean()
        m.to_csv(root/'challenge-means.csv')
        print(seed,m.loc['joint'].round(5).to_string(),flush=True)
