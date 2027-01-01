from thermal import *
import csv
def library():
    yield 'no_dir',('none',)
    yield 'clock+two_POA',('clock',)
    yield 'no_heat',('unheated',)
    yield 'instant',('dir',1,0,1)
    yield 'linear',('dir',1,1,1)
    yield 'linear2',('dir',1,1,2)
    for order in [1,2]:
        for p in [0.5,1,1.5]:
            for k in [0.25,0.5,1.,2.]:
                yield f'p{p}_tau{k}_h{order}',('dir',p,k,order)
def select(arr):
    s=Data(arr)
    p=json.loads(Path(arr+'_params.json').read_text())
    s.state(p['mean_dyn'])
    ix=np.flatnonzero(s.score)
    fit=s.yrs[ix]==2015
    y=s.d[ix]
    rec={}; dev=[]
    for name,args in library():
        X=s.feats(ix,*args)
        w=np.linalg.lstsq(X[fit],y[fit],rcond=None)[0]
        e=X@w-y
        rec[name]=(args,w.tolist())
        dev.append((name,rmse(e[fit]),rmse(e[~fit])))
        print(arr,name,*np.round(dev[-1][1:],4),flush=True)
    for kind in ['static','constant','dyn','angle']:
        a,b=[s.predict(p[i+'_'+kind],kind)[ix] for i in ['1','2']]
        e=a-b-y
        dev.append((kind,rmse(e[fit]),rmse(e[~fit])))
    with open(arr+'_dev.csv','w') as f:
        csv.writer(f).writerows([['model','2015','2016']]+dev)
    Path(arr+'_forms.json').write_text(json.dumps(rec,indent=2))
if __name__=='__main__':
    for arr in ['Fixed','SAT']:select(arr)
