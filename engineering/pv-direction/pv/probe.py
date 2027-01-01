from thermal import *
import pandas as pd
rng=np.random.default_rng(950)
def design(X,times,criterion,mode='pairs',k=4):
    notused=np.ones(len(times),bool); out=[]
    V=np.eye(X.shape[1])*.05
    for _ in range(k):
        if criterion is None:score=np.sum((X@np.linalg.inv(V))*X,axis=1)
        else:score=criterion
        j=np.argmax(np.where(notused,score,-np.inf))
        assert notused[j]
        out.append(j); V+=np.outer(X[j],X[j])
        notused[np.abs(times-times[j])<=(10 if mode=='pairs' else 0)]=False
    return np.array(out)
def run(arr,yr):
    s=Data(arr,yr,yr+1)
    s.state([25,4,-45,16000])
    ix=np.flatnonzero(s.score); t=s.dt[ix].astype(int)
    prev=np.searchsorted(t,t-10)
    ok=(t[prev]==t-10)&(s.age[ix]>=40)
    month=s.dt[ix].astype('datetime64[M]')
    day=(s.dt[ix].astype('datetime64[D]')-month).astype(int)+1
    y=s.d[ix]
    A=s.feats(ix,'dir',.5,.5,1)
    X=A[:,[-2,-1]]
    DX=X-X[prev];DY=y-y[prev]
    # Two additional nuisance terms for fitting level data
    B=A[:,[0,2,3,5,6]]
    for m in np.unique(month):
        train=(month==m)&(day<=14)&(t%10==0)
        cand=np.where(ok&train)[0]
        test=np.where(ok&(day>14)&(month==m)&(day[prev]>14))[0]
        if len(cand)<60 or len(test)<500:continue
        Xc=DX[cand]; y0=DY[cand]; times=t[cand]
        g=s.g[ix]; v=s.v[ix]
        opts={'light':np.minimum(g[cand],g[prev[cand]]),'speed':abs(v[cand]-v[prev[cand]]),'amplitude':(Xc**2).sum(1),'information':None}
        # Fast exact score for every candidate rule
        z=np.column_stack([DX[test],-DY[test]]);Q=z.T@z/len(z)
        def score(name,w):
            err=np.sqrt(np.r_[w,1]@Q@np.r_[w,1])
            axis=abs(w[0])>abs(w[1])
            angle=np.degrees(np.arctan2(abs(w[0]),abs(w[1])))
            return [arr,str(m),name,len(cand),len(test),float(axis==(arr=='Fixed')),angle if arr=='SAT' else 90-angle,err,*w]
        yield score('zero',np.zeros(2))
        for name,val in opts.items():
            j=design(Xc,times,val)
            w=np.linalg.solve(Xc[j].T@Xc[j]+np.eye(2)*.05,Xc[j].T@y0[j])
            yield score(name,w)
        for rep in range(100):
            j=design(Xc,times,rng.random(len(cand)))
            w=np.linalg.solve(Xc[j].T@Xc[j]+np.eye(2)*.05,Xc[j].T@y0[j])
            yield score('random',w)
        for k in ['level_info','level_random']:
            for rep in range(100 if k=='level_random' else 1):
                j=cand[design(B[cand],times,None if k=='level_info' else rng.random(len(cand)),'level',8)]
                w=np.linalg.solve(B[j].T@B[j]+np.eye(5)*.05,B[j].T@y[j])
                yield score(k,w[-2:])
        w=np.linalg.lstsq(Xc,y0,rcond=None)[0]
        yield score('full_grid',w)
if __name__=='__main__':
    rows=[r for a in ['Fixed','SAT'] for yr in range(2017,2020+(a=='SAT')) for r in run(a,yr)]
    T=pd.DataFrame(rows,columns='array month strategy candidates points right degree rmse E N'.split())
    T.to_csv('probes.csv',index=False)
    T=T.groupby(['array','month','strategy'],as_index=False).mean(numeric_only=True)
    T.to_csv('probe_months.csv',index=False)
    T['split']=np.where(T.month<'2020','2017-19','2020')
    print(T.groupby(['split','array','strategy']).agg({'right':['size','mean'],'degree':'mean','rmse':'mean'}).round(4).to_string())
