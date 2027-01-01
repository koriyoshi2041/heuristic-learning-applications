from rule import *
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier,HistGradientBoostingClassifier,ExtraTreesClassifier,GradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.base import clone
from sklearn.exceptions import ConvergenceWarning
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
import warnings
warnings.filterwarnings('ignore',category=ConvergenceWarning)
warnings.filterwarnings('ignore',message='X does not have valid feature names.*')
def family():
    return dict(linear=SVC(kernel='linear'),rbf=SVC(),lr=LogisticRegression(),
        rf=RandomForestClassifier(n_estimators=240,n_jobs=2,random_state=19),
        extra=ExtraTreesClassifier(n_estimators=240,n_jobs=2,random_state=19),
        xgb=XGBClassifier(n_estimators=120,learning_rate=.07,max_depth=4,n_jobs=2,random_state=19),
        light=LGBMClassifier(n_estimators=100,num_leaves=12,n_jobs=2,random_state=19,verbosity=-1),
        hist=HistGradientBoostingClassifier(max_iter=90,early_stopping=False,random_state=19),
        mlp=MLPClassifier(hidden_layer_sizes=(50,),random_state=19,max_iter=1000),
        lr_shape=LogisticRegression(),mlp_shape=MLPClassifier(hidden_layer_sizes=(50,),random_state=19,max_iter=1000))
def train(est,x,y,q):
    f=make_pipeline(StandardScaler(),clone(est)).fit(x,y)
    if hasattr(f,'decision_function'):return f.decision_function(q)
    return f.predict_proba(q)[:,1]
def pair(name,est,tr,ts,prior):
    x=X[tr];q=X[ts];y=Y[tr]
    if name.endswith('_shape'):
        x=np.column_stack([x,vector(x),hand(x)])
        q=np.column_stack([q,vector(q),hand(q)])
    v=np.empty(len(y))
    for a,b in fold(y):
        v[b]=train(est,x[a],y[a],x[b])
    r=train(est,x,y,q)
    return v,r
def run(tr,tag):
    data={}
    for k,est in family().items():
        print(tag,k,flush=True)
        v,r=pair(k,est,tr,test,frac)
        data[k+'_dev']=v;data[k+'_test']=r
        np.savez_compressed(root/(tag+'.npz'),**data)
if __name__=='__main__':
    run(small,'small')
    run(full,'full')
