from large import *
from scipy.optimize import nnls
def matrix(data,models,suffix):
    vals=[]
    for k in models:
        v=data[k+'_'+suffix]
        if k in ('rf','extra','xgb','light','mlp','mlp_shape'):
            v=logit(np.clip(v,.001,.999))
        if k in ('weak','inter3','rich3','lr','linear'):v=np.clip(v,-10,10)
        vals.append(v)
    return np.column_stack(vals)
def combine(data,models):
    y=Y[full]
    raw=matrix(data,models,'dev')
    std=StandardScaler().fit(raw)
    z=std.transform(raw)
    def objective(a):
        margin=z@a[:-1]+a[-1]
        p=expit(margin)-y
        return np.sum(np.logaddexp(margin,0)-y*margin)+5*a[:-1]@a[:-1],np.r_[z.T@p+10*a[:-1],p.sum()]
    sol=minimize(objective,np.zeros(z.shape[1]+1),method='L-BFGS-B',bounds=[(0,None)]*z.shape[1]+[(None,None)],jac=True)
    assert sol.success
    print('blend weights',dict(zip(models,sol.x[:-1].round(3).tolist())))
    tr=sol.x[-1]+z@sol.x[:-1]
    te=sol.x[-1]+std.transform(matrix(data,models,'test'))@sol.x[:-1]
    return tr,te
def run():
    data={**dict(np.load(root/'full.npz')),**dict(np.load(root/'rich.npz'))}
    mix={}
    def put(k,pair):
        mix[k+'_dev'],mix[k+'_test']=pair
        y=Y[full];v=pair[0]
        print(k,round(average_precision_score(y,v),6),round(f1_score(y,v>=threshold(y,v,frac)),6),round(threshold(y,v,frac),5))
    base=['linear','rbf','lr','rf','extra','xgb','light','hist','mlp']
    special=['inter3','rich3','all5','all25','both5','both25','pulse25','weak','mlp_shape']
    put('raw_stack',combine(data,base))
    put('shape_only',combine(data,special))
    put('together',combine(data,base+special))
    # Use mid-strength candidates as the reference population to normalize scales.
    mid=(X[full,2]>.6)&(X[full,2]<1.8)
    key=['inter3','all5','both25','mlp','xgb','weak','rich3']
    dev=matrix(data,key,'dev'); ts=matrix(data,key,'test')
    scale=StandardScaler().fit(dev[mid]);z=[scale.transform(v) for v in (dev,ts)]
    for k,w in dict(checked=[2,1,1,2,1,0,0],checks=[2,1,1,0,0,0,0],skip_neighbors=[2,0,0,2,1,0,0],
                     skip_shape=[0,1,1,2,1,0,0],rich=[0,0,0,2,1,0,2],ml=[0,0,0,2,1,0,0]).items():
        put(k,[v@w/sum(w) for v in z])
    for k in ['all5','both25','inter3','rich3']:
        put(k,[data[k+'_'+s] for s in ['dev','test']])
    np.savez_compressed(root/'mix.npz',**mix)
if __name__=='__main__':run()
