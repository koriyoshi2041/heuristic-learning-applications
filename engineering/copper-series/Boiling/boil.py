"""Saturated pool boiling on bare copper. Run: python3 boil.py
Dependencies: numpy, pandas, scipy. Public input re-downloaded if absent.
q in MW/m² in all regressions, T in K. SI in raw correlations.
"""
from pathlib import Path
import hashlib, urllib.request
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from itertools import product

RAW=Path('boiling_curve_literature_data.csv')
URL='https://uc-datahub-jyoti.s3.us-east-2.amazonaws.com/Boiling_Curve_Dataset/'+RAW.name
if not RAW.exists(): urllib.request.urlretrieve(URL, RAW)
assert hashlib.sha256(RAW.read_bytes()).hexdigest()=='89ba6501b81be0e7b00386b092b70eb3ecfc6960a5b64fbfac52bc2318cbd7bd'
d=pd.read_csv(RAW)
d['c']=d.paper_id.str.split('_').str[:2].str.join('_')+'_'+d.curve_id
d['group']=d.paper_id.str.split('_').str[0].replace({**{x:'Ljubljana' for x in ('berce','hadzic','moze')},'allred':'Purdue','mchale':'Purdue'})
d['q']=d.heat_flux_W_m2/1e6
d['Tt']=d.wall_superheat_K
assert (len(d),d.paper_id.nunique(),d.c.nunique(),d.group.nunique())==(350,10,13,6)
p=101325/22064000
pg=.1+.3*p**.15
def raw(q):
    # Water at 101325 Pa, rounded saturation properties.
    mu,kl,cp,hfg,rl,rv,sigma,g=2.82e-4,.679,4217.,2257000.,958.4,.598,.0589,9.80665
    Q=q*1e6
    A=mu*hfg*np.sqrt(g*(rl-rv)/sigma)*(cp/(.013*hfg*(cp*mu/kl)))**3
    C=55*p**.12*(-np.log10(p))**(-.55)*18.01528**(-.5)
    G=5600*(1.73*p**.27+(6.1+.68/(1-p))*p**2)
    return {'Rohsenow_raw':(Q/A)**(1/3),'Cooper_raw':Q**.33/C,'Gorenflo_raw':Q/(G*(Q/2e4)**(1-pg))}
def families(q,t,x):
    """Fit only local calibration segment. All candidate parameter grids shared."""
    def pfit(e):
        a=q**e
        return x**e*((a@t)/(a@a))
    def ploss(e):
        a=q**e
        return np.sum((a*((a@t)/(a@a))-t)**2)
    def linear(e,f):
        a,r=q**e,q**f
        z=r-a*((a@r)/(a@a))
        y=x**f-x**e*((a@r)/(a@a))
        return pfit(e),z@t,z@z,y
    base,u,v,y=linear(1/3,1)
    def m(R):return base+R*y
    def two(e,f):
        b,a,c,z=linear(e,f)
        return b+a/c*z
    res={k:{'-':pred} for k,pred in raw(x).items()}
    for k,e in [('Rohsenow',1/3),('Cooper',.330),('Gorenflo',pg),('Stephan_water',.327),('Mostinski',.3)]:
        res[k]={'-':pfit(e)}
    res['Free_power']={'-':pfit(minimize_scalar(ploss,bounds=(0,1),method='bounded').x)}
    res['Affine']={'-':two(0,1)}
    res['Free_series']={'-':m(u/v)}
    res['Pos_series']={'-':m(max(0,u/v))}
    res['Shifted_Rohsenow']={'-':two(0,1/3)}
    res['Shared_power']={round(float(e),3):pfit(e) for e in np.arange(.15,.651,.005)}
    res['Shared_R']={round(float(R),3):m(R) for R in np.arange(0,8.001,.125)}
    # Controls for shrinking a free power exponent towards a common value.
    E=np.arange(.0,1.0001,.001)
    D=q[:,None]**E
    B=(t@D)/(D**2).sum(axis=0)
    L=((t[:,None]-D*B)**2).sum(axis=0)
    res['Shrink_power']={}
    for c,w in product((.25,.30,1/3,.35,.375,.4,.45,.5),(1,3,10,30,100,300,1000,3000,10000)):
        ix=np.argmin(L+w*(E-c)**2)
        res['Shrink_power'][(round(c,4),w)]=pfit(E[ix])
    res['R_series']={}
    res['Signed_series']={}
    for R0,w in product((0,.5,1,1.5,2,2.5,3,4),(.005,.01,.025,.05,.1,.2,.4,1,10)):
        r=(u+w*R0)/(v+w)
        res['R_series'][(R0,w)]=m(max(0,r))
        res['Signed_series'][(R0,w)]=m(r)
    return res,(u,v)
def run(lo=.15,hi=.5,cap=np.inf,omit=(),split='group',save=False):
    rows=[]; params=[]; curve_tables=[]; ncal=0; final=[]
    for key,g in d[~d.paper_id.str.split('_').str[0].isin(omit)].groupby('c'):
        ca=g[(g.q>=lo)&(g.q<=hi)]
        ts=g[(g.q>hi)&(g.q<=cap)]
        if len(ca)<2 or not len(ts):continue
        x=ts.q.to_numpy()
        res,(u,v)=families(ca.q.to_numpy(),ca.Tt.to_numpy(),x)
        ncal+=len(ca)
        curve_tables.append((key,g[split].iloc[0],res,ts,ca,u,v))
    groups=np.array([g for _,g,*_ in curve_tables])
    ids=np.unique(groups)
    weights=np.stack([(groups==g)/(groups==g).sum() for g in ids])
    for model in curve_tables[0][2]:
        # All hyperparameters selected on errors in other groups, equally weighted.
        grid=list(curve_tables[0][2][model].keys())
        mae=np.array([abs(np.stack(list(r[model].values()))-ts.Tt.to_numpy()).mean(axis=1) for _,_,r,ts,*_ in curve_tables])
        loss=weights@mae
        final.append({'model':model,'hyper':str(grid[loss.mean(axis=0).argmin()])})
        for i,(k,g,res,ts,ca,u,v) in enumerate(curve_tables):
            train=loss[ids!=g].mean(axis=0)
            z=grid[train.argmin()]
            result=res[model][z]
            details={'curve':k,'group':g,'model':model,'hyper':str(z),'n_cal':len(ca),'n_test':len(ts)}
            if model in ('R_series','Signed_series'):
                R0,w=z
                R=(u+w*R0)/(v+w)
                if model=='R_series': R=max(0,R)
                a=ca.q.to_numpy()**(1/3)
                A=(a@(ca.Tt.to_numpy()-R*ca.q.to_numpy()))/(a@a)
                assert A>0 and (A/(3*ts.q.max()**(2/3))+R)>0 if save else True
                params.append(dict(**details,R=R,A=A))
            rows.extend([{**details,'q_MW_m2':q,'dT_K':t,'pred_K':pred} for q,t,pred in zip(ts.q,ts.Tt,result)])
    rawdf=pd.DataFrame(rows)
    rawdf['abs_K']=abs(rawdf.pred_K-rawdf.dT_K)
    rawdf['abs_pct']=100*rawdf.abs_K/rawdf.dT_K
    rawdf['sq_K2']=rawdf.abs_K**2
    m=rawdf.groupby(['model','group','curve'])[['abs_K','abs_pct','sq_K2']].mean()
    grp=m.groupby(['model','group']).mean()
    summary=grp.groupby('model').mean()
    summary['rmse_K']=np.sqrt(summary.pop('sq_K2'))
    summary['curve_mae_K']=m.abs_K.groupby('model').mean()
    summary['obs_mae_K']=rawdf.groupby('model').abs_K.mean()
    summary=summary.sort_values('abs_K')
    G=grp.abs_K.unstack(0)
    count=int(rawdf[rawdf.model=='R_series'].shape[0])
    if save:
        pd.DataFrame(final).to_csv('frozen.csv',index=False)
        rawdf.to_csv('predictions.csv',index=False,float_format='%.9g')
        pd.DataFrame(params).to_csv('parameters.csv',index=False,float_format='%.9g')
        m.abs_K.unstack(0).to_csv('curves.csv',float_format='%.9g')
        G.to_csv('groups.csv',float_format='%.9g')
        summary.to_csv('summary.csv',float_format='%.9g')
        print(summary.round(4).to_string())
        print(pd.DataFrame(params).round(3).to_string())
        print(G[['Rohsenow','Shared_power','Shrink_power','Shared_R','R_series']].round(3).to_string())
    return dict(lo=lo,hi=hi,cap=cap,omit='+'.join(omit),split=split,ncal=ncal,ntest=count,ncurves=len(groups),ngroups=len(ids),**summary.abs_K.to_dict())
if __name__=='__main__':
    tests=[run(save=True)]
    for l,h in product([.10,.15,.20,.25],[.4,.5,.6]):
        if (l,h)!=(.15,.5):tests.append(run(l,h))
    tests.extend([run(cap=1.),run(split='paper_id'),run(omit=['shi']),run(omit=['mchale','berce']),run(omit=['hadzic','mchale'])])
    pd.DataFrame(tests).to_csv("sensitivity.csv",index=False,float_format='%.9g')
    print(pd.DataFrame(tests).iloc[:,:9].join(pd.DataFrame(tests)[['Rohsenow','Shared_power','Shrink_power','R_series']],rsuffix='_').round(3).to_string())
