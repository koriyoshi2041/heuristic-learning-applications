from fit import *
from sklearn.ensemble import ExtraTreesRegressor
import json
def yu(d):
    ds=d*1e-6*((rhop/rho-1)*g/nu**2)**(1/3)
    cds=432/ds**3*(1+0.022*ds**3)**.54+.47*(1-np.exp(-.15*ds**.45))
    cd=cds/(ds**(-.25)*np.array([float(r[15]) for m in density for r in csvrows('data.zip',m+'_fragments_mean.csv') if r[-1]=='fragment' and 'True' in r[-3:-1]])**(ds**.03)*(S/np.sqrt(L*I))**(ds**.33))**.25
    return 1e3*np.cbrt(nu*g*(rhop/rho-1))*np.sqrt(4*ds/(3*cd))
def by_group(formula):
    v=np.ones_like(y)
    for m in density:
        k=mat==m
        v[k]=formula(m,k)
    return v
history={}
def nested(m,k):
    groups=[j for j in density if j!=m]
    scores={}
    for key in X:
        names=['offset'] if key=='offset' else ['offset',key]
        scores[key]=mac(cv(B,names,groups)[0],groups)
    key=min(scores,key=scores.get)
    names=['offset'] if key=='offset' else ['offset',key]
    v,c=estimate(B,names,groups)
    history[m]={'selected':key,'coefs':c.tolist(),'scores':scores}
    print(m,key,c,sorted(scores.items(),key=lambda a:a[1])[:3])
    return v[k]
def xt(m,k,base=B):
    A=np.column_stack([*X.values(),np.log(rhop/rho-1),np.log(B)])
    reg=ExtraTreesRegressor(n_estimators=100,max_features=1.,min_samples_leaf=6,random_state=11,n_jobs=1)
    reg.fit(A[~k],np.log(y[~k]/base[~k]),sample_weight=w[~k])
    return base[k]*np.exp(reg.predict(A[k]))
P={'stokes':St,'komar':komar(D),'BB':B,'BB-ellipsoid':bb(D,ell=True),'BB-D2':bb(D2),'yu':yu(D),'komar_scale':cv(komar(D),['offset'])[0],'BB_scale':cv(B,['offset'])[0],'BB_cv':cv(B,['offset','projection_cv'])[0],'BB_ratio':cv(B,['offset','min_max'])[0],'BB_skew':cv(B,['offset','deviation'])[0],'BB_nested':by_group(nested),'BB_full':cv(B,list(X))[0],'stokes_full':cv(St,list(X))[0],'BB_trees':by_group(xt),'direct_trees':by_group(lambda m,k:xt(m,k,one))}
with open('selection.json','w') as f: json.dump(history,f,indent=2)
with open('scores.csv','w')as f:
    z=csv.writer(f); z.writerow(['method','macro_ma_log','particle_ma_log','particle_mape','mae_mm_s',*density])
    for method,v in P.items():
        scores=[mac(v,density),np.abs(np.log(v/y)).mean(),np.mean(abs(v/y-1)),abs(v-y).mean()]+[err(v, mat==m) for m in density]
        z.writerow([method,*scores]); print(method,*np.round(scores,4))
with open('pred.csv','w') as f:
    z=csv.writer(f); z.writerow(['material','track','set','run','diameter_um','ECDmin_um','ECDmean_um','ECDmax_um','speed_mm_s',*P])
    z.writerows(zip(mat,idx,subset,run,D,mn,proj,mx,y,*P.values()))
print('All', estimate(B,['offset','deviation'],density)[1])
for m in density:
    for l,h in [(-100,0), (0,.05),(.05,.15),(.15,100)]:
        k=(mat==m)&(X['deviation']>=l)&(X['deviation']<h)
        if np.sum(k):print(m,l,k.sum(), np.round(np.median((B/y)[k]),2),np.round(np.median((P['BB_skew']/y)[k]),2))
print('Re >= 1',np.sum(y*D*1.e-9/nu>=1))
