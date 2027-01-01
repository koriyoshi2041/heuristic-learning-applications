from thermal import *
import csv
from sklearn.ensemble import HistGradientBoostingRegressor
def machine(s,ix):
    direction=[s.v*np.sin(s.r),s.v*np.cos(s.r)]
    feat=[s.a,s.g,s.v,*direction,s.x,s.hour,s.dg]
    for tau in [4,12]:
        kk=np.where(s.reset,0,np.exp(-1/tau))
        feat.extend(filt(x,kk) for x in [s.g,s.v,*direction,s.dg])
    return np.stack([x[ix] for x in feat],axis=1).astype('float32')
def setup(arr):
    par=json.loads(Path(arr+'_params.json').read_text())
    forms=json.loads(Path(arr+'_forms.json').read_text())
    s=Data(arr,2015,2016);s.state(par['mean_dyn'])
    ix=np.flatnonzero(s.score)
    h=1 if arr=='Fixed' else 2
    chosen=forms[f'p0.5_tau0.5_h{h}']
    for name,args in [('cold',('unheated',0.5,0.5,h)),('now',('dir',0.5,0,h))]:
        w=np.linalg.lstsq(s.feats(ix,*args),s.d[ix],rcond=None)[0]
        forms[name]=(args,w.tolist())
    use=dict(chosen=chosen,h1=forms['p0.5_tau0.5_h1'],cold=forms['cold'],now=forms['now'],no_dir=forms['no_dir'],clock=forms['clock+two_POA'],linear=forms['linear'])
    Path(arr+'_rule.json').write_text(json.dumps(use,indent=2))
    mdl=HistGradientBoostingRegressor(max_iter=110,learning_rate=0.08,max_leaf_nodes=23,l2_regularization=2,early_stopping=False,random_state=412)
    mdl.fit(machine(s,ix),s.d[ix])
    return par,use,mdl
def year(arr,yr,par,use,mdl):
    s=Data(arr,yr,yr+1);s.state(par['mean_dyn'])
    ix=np.flatnonzero(s.score)
    if not len(ix): print(arr,yr,"no valid readings");return []
    # keep auxiliary weather and measured channels for replicate checks, never feed measured module temperature to any regressor
    keep=np.where(s.reset,0,np.exp(-1/5))
    xwind=filt(s.v*np.sin(s.r),keep)
    nwind=filt(s.v*np.cos(s.r),keep)
    tab=dict(date=s.dt[ix],g=s.g[ix],dg=s.dg[ix],air=s.a[ix],e=xwind[ix],n=nwind[ix],v=filt(s.v,keep)[ix],x=s.x[ix],y1=s.t1[ix],y2=s.t2[ix],y=s.d[ix],age=s.age[ix])
    pred={'zero':np.zeros(len(ix))}
    result=[]
    def score(name,a,b):
        result.append([arr,yr,name,len(ix),rmse(a-b-s.d[ix]),rmse(np.r_[a-s.t1[ix],b-s.t2[ix]]),rmse((a+b)/2-s.y[ix]),np.mean(a-b-s.d[ix])])
    f=s.a[ix]+s.g[ix]/(25+6.84*s.v[ix])
    score('Faiman',f,f)
    for kind in ['static','constant','dyn','angle']:
        a,b=[s.predict(par[i+'_'+kind],kind)[ix] for i in ['1','2']]
        pred[kind]=a-b
        score(kind,a,b)
        if kind=='angle': mid=(a+b)/2
    for m,(args,w) in use.items():
        pred[m]=s.feats(ix,*args)@w
    args,w=use['chosen']
    # Incorrect wind timing control. Only score minutes at least 60 min into a continuous segment separately, too.
    pred['lag60']=s.feats(ix,*args,theta=np.roll(s.r,60))@w
    pred['tree']=mdl.predict(machine(s,ix))
    for name,val in pred.items():
        if name not in ['static','constant','dyn','angle']:
            score(name,mid+0.5*val,mid-0.5*val)
    print(arr,yr,len(ix),[(x[2],round(x[4],4),round(x[-1],3)) for x in result],flush=True)
    np.savez(f'{arr}{yr}.npz',**tab,**pred)
    return result
def run(arr):
    par,use,mdl=setup(arr)
    with open(arr+'_test.csv','w') as f:
        writer=csv.writer(f);writer.writerow('array year model n gap_RMSE pair_RMSE avg_RMSE gap_bias'.split())
        for yr in (2017,2018,2019,2020):
            writer.writerows(year(arr,yr,par,use,mdl));f.flush()
if __name__=='__main__':
    for arr in ['Fixed','SAT']:run(arr)
