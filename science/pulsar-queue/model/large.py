from rule import *
from sklearn.linear_model import LogisticRegression
from scipy.spatial import cKDTree
from scipy.special import logit
def rich(x):
    m,s,a,b,u,v,h,t=x.T
    qa=(1+a*a)/(b+3)
    qd=(1+h*h)/(t+3)
    return np.column_stack([m,s,np.arcsinh(a),np.arcsinh(b),
       np.log(u+.01),v,np.arcsinh(h),np.arcsinh(t),qa,qd,(m-100)/s,
       np.log((255-m)/s), np.log((255-u)/v),
       np.log(v*v/u/np.maximum(255-u,1)), np.arcsinh(t-h*h),np.arcsinh(b-a*a)])
def interactions(x):
    m,s,a,b,u,v,h,t=x.T
    # The same broad DM response can help a weak pulse and hurt a strong one.
    mid=np.exp(-((v-46)/27)**2)
    hi=np.clip((a-.55)/.95,0,1)
    qd=np.clip(((1+h*h)/(t+3)-.8)*8,-1,1)
    q1=np.clip(((1+a*a)/(b+3)-.4)*7,-1,1)
    weight=np.log(v*v/u/np.maximum(255-u,1))
    # Separable slopes for weak and strong candidates, across two curves.
    p=vector(x)
    z=np.column_stack([p,mid,qd,q1,weight, np.exp(-((s-46)/10)**2),np.arcsinh(h),
                       np.log((255-m)/s),np.log((255-u)/v)])
    return np.column_stack([z,z*hi[:,None],np.clip(a,0,4),np.clip(-h,0,1)])
def shape_models(x,y,q):
    out={}
    for k,feat in [('inter',interactions),('rich',rich)]:
        scaler=StandardScaler()
        A=scaler.fit_transform(feat(x));B=scaler.transform(feat(q))
        for c in [.03,.3,3]:
            out[k+str(c)]=LogisticRegression(C=c,max_iter=500).fit(A,y).decision_function(B)
    u=StandardScaler()
    A=u.fit_transform(rich(x));B=u.transform(rich(q))
    for k,ix in [('pulse',[0,1,2,3]),('both',list(range(8))),('all',list(range(16)))]:
        i=cKDTree(A[y==1][:,ix]);j=cKDTree(A[y==0][:,ix])
        s=i.query(B[:,ix],k=25)[0]; r=j.query(B[:,ix],k=25)[0]
        for count in [1,5,25]:
            out[k+str(count)]=np.log((r[:,:count].mean(1)+1e-5)/(s[:,:count].mean(1)+1e-5))
    out['weak']=residual(x,y,q,frac)
    return out
def prepare():
    x=X[full];y=Y[full];q=X[test];data={}
    for a,b in fold(y):
        parts=shape_models(x[a],y[a],x[b])
        for k,v in parts.items():data.setdefault(k+'_dev',np.zeros(len(y)))[b]=v
    for k,v in shape_models(x,y,q).items():data[k+'_test']=v
    np.savez_compressed('rich.npz',**data)
    for k,v in data.items():
        if k.endswith('_dev'):
            print(k,round(average_precision_score(y,v),6),round(f1_score(y,v>=threshold(y,v,frac)),6))
if __name__=='__main__':prepare()
