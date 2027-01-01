from nested import *
from scipy.special import logit
from sklearn.preprocessing import RobustScaler
from sklearn.ensemble import ExtraTreesClassifier
E=pd.read_csv(root/'extra.csv').to_numpy()
All=np.c_[X,E]
selected=All[:,np.array([3,10,21,22,23,30,24,17])-1]
def derived():
    B=blocks()['duty']
    period,snr,dm,width,eff,fitted,delta,chisq,rms,corr,total=E[:,11:].T
    w=128*width;W=width*period
    g=lambda x:np.maximum(1e-8,x)
    smearing=dm/g(period)
    # Relative intrachannel broadening follows DM/P for a fixed receiver.
    profile=E[:,7];p2=E[:,9]
    fit=E[:,8];fit2=E[:,10]
    D=np.column_stack([W,dm/g(W),smearing,delta/g(W),delta/g(dm),delta*snr/g(W),fitted*snr/g(eff),
        rms/g(w),corr*snr,total/g(snr),corr/g(width),corr/g(rms),rms/g(width),w*snr**2,snr/np.sqrt(w),
        snr/g(X[:,2]+.3),snr/g(X[:,5]),dm*snr/g(W),eff/g(W),period/g(snr),period*snr,
        fit/X[:,1]**2,fit2/X[:,1]**2,fit2/g(fit),fit-fit2,profile/g(w),p2/g(w),snr/np.sqrt(g(fit)),
        np.sinh(B[:,29])/g(w),np.sinh(B[:,39])/snr,chisq/g(X[:,5])**2,1000/g(period)])
    return np.column_stack([np.arcsinh(All),B,np.arcsinh(D)])
def family(A,tr,j,seed):
    s=StandardScaler().fit(A[tr]);a=s.transform(A[tr]).clip(-6,6);b=s.transform(A[j]).clip(-6,6)
    data={}
    for k,m in [('xgb',XGBClassifier(n_jobs=1,random_state=seed,learning_rate=.06,n_estimators=170,max_depth=4,subsample=.88,colsample_bytree=.8)),('ext',ExtraTreesClassifier(n_estimators=125,min_samples_leaf=2,max_features=.45,n_jobs=1,random_state=seed)),('nn',MLPClassifier((24,),alpha=.3,max_iter=100,random_state=seed)),('lr',LogisticRegression(C=.3,max_iter=500))]:
        data[k]=logit(np.clip(m.fit(a,y[tr]).predict_proba(b)[:,1],.0001,.9999))
    # fixed blend logits. Extra Trees probabilities shrink towards the centre.
    data['blend']=(3*data['xgb']+1.6*data['ext']+2*data['nn']+data['lr'])/7.6
    return data
def one30(tr,v,t,k):
    j=np.r_[v,t];R={};cuts={}
    for name,A in [('selected',selected),('thirty',All),('orig',X)]:
        z=xgb(A,tr,j);R['mphil_'+name]=z;cuts['mphil_'+name]=.5
        R['cal_'+name]=z
    for name,A in [('raw30',All),('phys30',derived())]:
        d=family(A,tr,j,k)
        R.update({name+'_'+a:s for a,s in d.items()})
    R['our30']=(R['raw30_blend']+2*R['phys30_blend'])/3
    rows=[];p=pd.DataFrame(dict(row=j,part=['val']*len(v)+['test']*len(t),label=y[j],split=k,**R))
    for name,z in R.items():
        cut=cuts.get(name,threshold(y[v],z[:len(v)]))
        rows.append(dict(split=k,method=name,**score(y[t],z[len(v):],cut)))
    return rows,p
if __name__=='__main__':
    rows=[]
    for k in range(511683,511688):
        r,t=one30(*split(k),k)
        rows.extend(r);t.to_csv(root/f'thirty-{k}.csv',index=False)
        a=pd.DataFrame(rows)
        a.to_csv(root/'thirty-scores.csv',index=False)
        q=a.groupby('method')[['f1','tp','fp','fn','ap','auc','r90']].mean().sort_values('f1',ascending=False)
        q.to_csv(root/'thirty-mean.csv')
        print(k,q.head(6).round(5).to_string(),flush=True)
