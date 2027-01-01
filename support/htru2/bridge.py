from pathlib import Path
import os,sys,hashlib
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from common import X,y,N,split,threshold
from sklearn.metrics import f1_score,recall_score,precision_score,balanced_accuracy_score,average_precision_score,roc_auc_score
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
import numpy as np,pandas as pd
import tensorflow as tf
from tensorflow.keras.optimizers.legacy import Adam
from keras.models import Sequential
from keras.layers import Dense,AlphaDropout
from tensorflow.keras.utils import to_categorical
tf.config.experimental.enable_op_determinism()
def source(k,sha):
    b=(root/'source'/k).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
    return b.decode()
# Use only the inspected author definition of new_model. All file I/O and split code below is local.
a=source('adsnn.py','7072bba491210f89c7df1a7f782d6608259f35a3')
b=source('SNNadaboost.py','d385d21f7ebafc3f084133986e3c86960c3bd520')
exec(a[a.index('def new_model'):a.index('model.fit(x, y,')],globals())
# Keep author learning rate, loss, 1/n weights, original copy logic and score. Only bridge compatibility.
b=b.replace('from numpy.core.umath_tests import inner1d','def inner1d(a,b): return np.einsum("ij,ij->i",a,b)')
b=b.replace('y_b = lb.fit_transform(y)','y_b = to_categorical(y,num_classes=2)')
b=b.replace('estimator.fit(X, y_b, sample_weight=sample_weight,','estimator.fit(X, y_b, verbose=0, sample_weight=sample_weight,')
b=b.replace('estimator.predict_proba(X)','estimator.predict(X,verbose=0,batch_size=1024)').replace('y_pred = estimator.predict(X)','y_pred = estimator.predict(X,verbose=0,batch_size=1024)')
b=b.replace('1. / (n_classes - 1)) * proba','1. / (self.n_classes_ - 1)) * proba')
exec(b,globals())
def prep(seed,smote=True,data=X):
    tr,v,t=split(seed)
    sc=StandardScaler().fit(data[tr]);u=sc.transform(data[tr]);z=y[tr]
    if smote:
        u,z=SMOTE(random_state=12,sampling_strategy='minority').fit_resample(u,z)
    return u,z,sc.transform(data[np.r_[v,t]]),v,t
def measure(q,p,cut):
    b=p>cut
    tp=int(sum(b&(q==1)));fp=int(sum(b&(q==0)));fn=int(q.sum()-tp)
    return dict(tp=tp,fp=fp,fn=fn,tn=len(q)-tp-fp-fn,precision=precision_score(q,b,zero_division=0),recall=recall_score(q,b),f1=f1_score(q,b),accuracy=np.mean(q==b),weighted=f1_score(q,b,average='weighted'),macro=f1_score(q,b,average='macro'),neg=f1_score(q,b,pos_label=0),ap=average_precision_score(q,p),auc=roc_auc_score(q,p),binary_auc=balanced_accuracy_score(q,b),cut=cut)
def exact(seed,smote,data=X):
    tf.keras.backend.clear_session()
    tf.keras.utils.set_random_seed(seed)
    u,z,a,v,t=prep(seed,smote,data)
    model=new_model()
    model.fit(u,to_categorical(z),epochs=10,batch_size=100,verbose=0,shuffle=True)
    p0=model.predict(a,verbose=0,batch_size=1024)[:,1]
    bst=AdaBoostClassifier(base_estimator=model,n_estimators=3,epochs=1,learning_rate=.001)
    bst.fit(u,z,64)
    p=bst.predict_proba(a)[:,1]
    b=bst.predict(a)
    assert np.array_equal(b,p>.5)
    return dict(initial=p0,samme_r=p),v,t,bst.estimator_errors_.copy()
def report(seed,k,p,v,t):
    rows=[]
    for name,s in p.items():
        for how,c in [('default',.5),('valid',np.nextafter(threshold(y[v],s[:len(v)]),-np.inf))]:
            rows.append(dict(seed=seed,variant=k,stage=name,gate=how,**measure(y[t],s[len(v):],c)))
    return rows
def main():
    rows=[]
    for seed in range(511683,511688):
        for k,flag in [('train_smote',True),('natural',False)]:
            p,v,t,err=exact(seed,flag)
            d=pd.DataFrame(dict(row=np.r_[v,t],part=['valid']*len(v)+['test']*len(t),label=y[np.r_[v,t]],**p))
            d.to_csv(root/f'keras-{seed}-{k}.csv',index=False)
            rows+=report(seed,k,p,v,t)
            q=pd.DataFrame(rows)
            q.to_csv(root/'keras-scores.csv',index=False)
            r=q.groupby(['variant','stage','gate']).mean(numeric_only=True)
            r.to_csv(root/'keras-mean.csv')
            print(seed,k,err.round(4),r.loc[(k,'samme_r','default'),['precision','recall','f1','accuracy','weighted']].round(5).to_dict(),flush=True)
if __name__=='__main__':main()
