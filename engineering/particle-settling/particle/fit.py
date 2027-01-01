from data import *
from itertools import combinations
B=bb(D)
St=stokes(D)
w=np.array([1/(mat==m).sum() for m in mat])
one=np.ones_like(D)
X={'offset':one,'size':np.log(D/60),'elong':np.log(I/L),'flat':np.log(S/I),'round':np.log(C),
   'projection_cv':projstd/proj, 'diameter_cv':Ds/D,'round_cv':Cs/C,'min_max':np.log(mn/mx),
   'fill':np.log(D/D1),'axis':np.log(S/L),'thickness':np.log(S/D),'shape':np.log(S/np.sqrt((L**2+I**2+S**2)/3)),
   'center':np.log(proj/D),'deviation':np.log(proj**2/(mn*mx)),'aspect':np.log(L*S/I**2)}
def err(v,k):
    return np.mean(abs(np.log(v[k]/y[k])))
def mac(v,groups):
    return np.mean([err(v,mat==m) for m in groups])
def estimate(base,names,train):
    k=np.isin(mat,list(train))
    A=np.column_stack([X[s] for s in names])
    h=np.sqrt(w[k])
    c=np.linalg.lstsq(A[k]*h[:,None],h*np.log(y[k]/base[k]),rcond=1e-10)[0]
    return base*np.exp(A@c),c
def cv(base,names,groups=density):
    v=np.ones_like(y); pars=[]
    for m in groups:
        k=mat==m
        pred,c=estimate(base,names,[j for j in groups if j!=m])
        v[k]=pred[k];pars.append(c)
    return v,np.array(pars)
if __name__=='__main__':
    def show(name,v):
        print('%26s'%name, 'macro %.4f MAPE %.1f'%(mac(v,density),np.mean(abs(v/y-1))*100),'by mat',*(round(err(v,mat==m),3) for m in density))
    for name,v in [('stokes',St), ('BB',B),('Komar',komar(D)), ('BB-D2',bb(D2)),('BB-ell',bb(D,ell=True))]:
        show(name,v)
        show(name+'*k',cv(v,['offset'])[0])
    for s in X:
        v,c=cv(B,[s]);show(s,v);print(' ',c.ravel().round(3))
    for top in [1,2,3]:
        ans=[]
        for names in combinations(X,top):
            v,c=cv(B,names)
            ans.append((mac(v,density),names))
        for _,names in sorted(ans)[:4]:
            v,c=cv(B,names);show('+'.join(names),v); print(c.round(2))
