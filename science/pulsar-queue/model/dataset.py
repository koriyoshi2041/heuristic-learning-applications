import numpy as np,pandas as pd
from zipfile import ZipFile
from pathlib import Path
from sklearn.metrics import average_precision_score,precision_recall_curve,f1_score,roc_auc_score
root=Path(__file__).resolve().parent
with ZipFile(root.parent/'htru.zip') as f:
    A=pd.read_csv(f.open('HTRU_2.csv'),header=None).to_numpy()
X=A[:,:8];Y=A[:,8].astype(int); frac=1639/17898
N=np.arange(len(Y))
prev=np.random.default_rng(20270101)
rng=np.random.default_rng(19680224)
legacy=np.hstack([prev.choice(N[Y==j],200,replace=False) for j in [0,1]])
test=np.hstack([rng.choice(np.setdiff1d(N[Y==j],legacy),round(.3*sum(Y==j)),replace=False) for j in [0,1]])
full=np.setdiff1d(N,test)
small=np.hstack([rng.choice(full[Y[full]==j],200,replace=False) for j in [0,1]])
assert len(test)==5369 or len(test)==5370
assert not set(full)&set(test) and set(small)<=set(full)
assert not set(legacy)&set(test)
def old(x,c=.8):
    m,s,a,b,u,v,h,t=x.T
    return a+c*(np.clip((v-20)/25,0,1)-np.clip((v-75)/30,0,1))
def weights(y,prior=frac):
    return np.where(y,prior/y.mean(),(1-prior)/(1-y.mean()))
def summarize(y,s,t):
    p=s>=t
    return dict(ap=average_precision_score(y,s),auc=roc_auc_score(y,s),cut=t,
        tp=(p&y.astype(bool)).sum(),fp=(p&(y==0)).sum(),f1=f1_score(y,p))
if __name__=='__main__':
    print(len(legacy),len(small),len(full),len(test),np.bincount(Y[test]),len(set(small)&set(legacy)))
    z=X[small];y=Y[small]
    m,s,a,b,u,v,h,t=z.T
    df=pd.DataFrame(z,columns=list('msabuvht'))
    df['label']=y
    df['old']=old(z,.4)
    df['shape']=b-a*a
    df['d_shape']=t-h*h
    df['q']=v**2/(255-u)/u
    df['bimodal']=(a**2+1)/(b+3)
    df['dm_bi']=(h**2+1)/(t+3)
    df['snr']=(255-m)/s
    df['snr_dm']=(255-u)/v
    print(df[y==0].nlargest(20,'old').round(2).to_string())
    print(df[y==1].nsmallest(25,'old').round(2).to_string())
    print(df[(a>.45)&(a<1.5)].groupby('label').quantile([.1,.25,.5,.75,.9]).round(3).to_string())
