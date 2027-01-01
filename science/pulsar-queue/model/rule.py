from shape import *
from scipy.special import expit
from scipy.optimize import minimize
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
def hand(x,omit=''):
    a,w,d,q,_,ex=pieces(x)
    return a+.4*w*(omit!='v')+.2*d*(omit!='dm')+.2*q*(omit!='profile')-.3*ex*(omit!='broad')
def vector(x):
    m,s,a,b,u,v,h,t=x.T
    _,w,d,q,q2,ex=pieces(x)
    clip=np.clip
    return np.column_stack([clip(a,0,2),w,d,q,ex,clip((105-m)/30,-1,2),clip((s-45)/12,-2,2),clip((v-55)/35,-1,1),clip((v-75)/20,0,2),clip((h-1)/6,-1,1),clip((3-b)/4,-1,1),clip((t-h*h)/3,-1,1),np.tanh((u-10)/12),clip(a-.5,0,.75),clip((255-m)/s-3,-1,1.5)])
def residual(x,y,q,prior):
    # Center the logistic score on a profile + two shape corrections.
    X1=vector(x);X2=vector(q)
    h=hand(x)
    p0=np.clip((h-1.4)*4,-6,7)
    A=np.column_stack([np.ones(len(y)),X1])
    w=weights(y,prior)
    def objective(a):
        pred=A@a+p0
        pen=4*np.dot(a,a)
        return (w@(np.logaddexp(pred,0)-y*pred)+pen, A.T@(w*(expit(pred)-y))+8*a)
    sol=minimize(objective,np.zeros(A.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':1000})
    assert sol.success
    v=np.column_stack([np.ones(len(q)),X2])@sol.x
    return (hand(q)-1.4)*4+v
def threshold(y,s,p):
    prec,rec,t=precision_recall_curve(y,s,sample_weight=weights(y,p))
    a=2*prec[:-1]*rec[:-1]/(prec[:-1]+rec[:-1]+1e-12)
    # Middle of near-ties to reduce instability of single training candidates.
    return float(np.median(t[a>=a.max()-.002]))
def fold(y):
    return StratifiedKFold(n_splits=5,shuffle=True,random_state=2016).split(np.zeros(len(y)),y)
def predict(tr,ts,p=frac):
    x=X[tr];y=Y[tr]
    parts=np.empty(len(tr))
    for a,b in fold(y):
        parts[b]=residual(x[a],y[a],x[b],p)
    s=residual(x,y,X[ts],p)
    t=threshold(y,parts,p)
    return {'hl':(s,t),'hl_fixed':(s,-.2),'shape':(hand(X[ts]),1.40),
            'old':(old(X[ts]),1.2),'old_low':(old(X[ts],.4),1.2),
            'profile':(X[ts,2],1.2),
            **{'omit_'+k:(hand(X[ts],k),1.4) for k in ['profile','dm','v','broad']}}
if __name__=='__main__':
    x=X[small]; y=Y[small]
    p=np.empty(len(y))
    for a,b in fold(y):p[b]=residual(x[a],y[a],x[b],frac)
    print('small cutoff',threshold(y,p,frac))
    print('small OOF AP',average_precision_score(y,p,sample_weight=weights(y)))
