"""Physics and transfer audit. Requires NumPy, pandas and SciPy. Units K and MW/m²."""
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
from pathlib import Path
from os import chdir
chdir(Path(__file__).resolve().parent)
raw=pd.read_csv('original.csv')
curves={}
teams={}
for (paper,run),g in raw.groupby(['paper_id','curve_id']):
    key='_'.join(paper.split('_')[:2]+[run])
    curves[key]=np.c_[g.heat_flux_W_m2/1e6,g.wall_superheat_K]
    a=paper.split('_')[0]
    teams[key]='Ljubljana' if a in ['berce','hadzic','moze'] else ('Purdue' if a in ['mchale','allred'] else a)
add=pd.read_csv('added.csv')
for key,g in add.groupby('curve'):curves[key]=g[['q','dT']].to_numpy()
k25=pd.read_csv('kielce2025.csv')
curves['Kielce25']=k25[['q_MW_m2','dT_K']].to_numpy()
print('max discrepancies q,T, 2021 vs 2025',abs(curves['Kielce21']-curves['Kielce25']).max(0))
def predict(q,t,z,pressure=101325):
    def power(e):
        a=q**e
        A=(a@t)/(a@a)
        return A*z**e,((t-A*a)**2).sum()
    def scaled(x,y):return (x@t)/(x@x)*y
    def fit2(u,v,alpha=0,b0=0):
        a,r=q**u,q**v
        c=r-a*(a@r)/(a@a)
        B=(c@t+alpha*b0)/(c@c+alpha)
        return scaled(a,z**u)+B*(z**v-scaled2(a,r,z**u)),B
    def scaled2(a,r,y):return (a@r)/(a@a)*y
    R=power(1/3)[0]
    Braw,rb=fit2(1/3,1)
    Bfreeze,bf=fit2(1/3,1,.2,1.5)
    E=np.linspace(0,1,1001)
    V=q[:,None]**E
    coeff=t@V/np.sum(V**2,axis=0)
    L=((t[:,None]-V*coeff)**2).sum(axis=0)
    ef=E[np.argmin(L+300*(E-.375)**2)]
    e=minimize_scalar(lambda e:power(e)[1],bounds=(0,1),method='bounded').x
    out=dict(Rohsenow=R,Cooper=power(.33)[0],Stephan=power(.327)[0],Gorenflo=power(.1+.3*(pressure/22064000)**.15)[0],
             Mostinski=power(.3)[0],Shifted=fit2(0,1/3)[0],Power=power(e)[0],Power_reg=power(ef)[0],Linear=fit2(0,1)[0],
             Series_free=Braw,Series_frozen=Bfreeze,Series_zero=fit2(1/3,1,.05,0)[0],
             Activation=scaled(np.sqrt(q+.2),np.sqrt(z+.2)))
    return out,dict(Braw=rb,Bfrozen=bf,efree=e,ereg=ef)
rows=[];params=[]
for k,d in curves.items():
    q,t=d.T
    if k in teams:phase='development'; team=teams[k]
    elif k=='Kielce21':phase='duplicate';team='Kielce'
    elif k=='Kielce25':phase='previous';team='Kielce'
    elif k=='Beihang22':phase='high';team='Beihang'
    else:phase='added';team=k.split('_')[0]
    ca=(q>=.15)&(q<=.5)
    te=q>.5
    if k=='Beihang22':ca=np.arange(len(q))<2;te=~ca
    assert ca.sum()>=2
    out,p=predict(q[ca],t[ca],q[te],623*133.322 if team=='Rashid24' else 101325)
    ident=dict(phase=phase,team=team,curve=k)
    params.append(dict(**ident,ncal=ca.sum(),ntest=te.sum(),**p))
    for model,y in out.items():
        for x,a,b in zip(q[te],t[te],y):
            rows.append(dict(**ident,model=model,q=x,measured=a,predicted=b,error=b-a,absK=abs(b-a)))
df=pd.DataFrame(rows); df.to_csv('predictions.csv',index=False,float_format='%.9g')
pa=pd.DataFrame(params);pa.to_csv('parameters.csv',index=False,float_format='%.9g')
c=df.groupby(['phase','team','curve','model']).absK.mean().unstack()
s=c.groupby(['phase','team']).mean()
c.to_csv('curves.csv',float_format='%.7g');s.to_csv('teams.csv',float_format='%.7g')
print(c[c.index.get_level_values(0)!='development'].round(3).to_string())
print(s.groupby('phase').mean().round(3).to_string())
print(pa.tail(7).round(3).to_string())
# Within-source fixed-flux contrasts. Difference later minus first.
comparisons=[('berce_2024_ref_run1','berce_2024_ref_run5'),('hadzic_2022_ref_run1','hadzic_2022_ref_run5'),('moze_2022_ref_run1','moze_2022_ref_run3'),('Rashid24_1','Rashid24_2'),('Rashid24_1','Rashid24_3')]
contrast=[]
for first,last in comparisons:
    g,h=curves[first],curves[last]
    q=np.arange(200,901,50)/1000
    q=q[(q>=max(g[:,0].min(),h[:,0].min()))&(q<=min(g[:,0].max(),h[:,0].max()))]
    def side(points):
        # Separate calibration and test using interpolation within each segment only
        x,y=points.T; z=np.full(len(q),np.nan)
        for subset,mask in ((x<=.5,q<=.5),(x>.5,q>.5)):
            z[mask]=np.interp(q[mask],x[subset],y[subset],left=np.nan,right=np.nan)
        return z
    t0,t1=side(g),side(h)
    ok=np.isfinite(t0)&np.isfinite(t1)
    q,t0,t1=q[ok],t0[ok],t1[ok]
    dT=t1-t0
    ca=q<=.5
    for name,expo in [('fixed_R',1),('fixed_A',1/3),('fixed_offset',0),('same',None)]:
        if expo is None:b=0;exp=0
        else:
            exp=expo; v=q[ca]**exp;b=(v@dT[ca])/(v@v)
        for x,a,y,dt,test in zip(q,t0,t1,dT,~ca):
            contrast.append(dict(first=first,last=last,q=x,before=a,after=y,change=dt,model=name,coefficient=b,pred=b*x**exp,test=test,absK=abs(dt-b*x**exp),equiv_mmCu=.38*dt/x,effective_factor=(a/y)**3))
co=pd.DataFrame(contrast);co.to_csv('contrast.csv',index=False,float_format='%.8g')
print(co[co.test].groupby(['last','model']).absK.mean().unstack().round(3))
print(co[(co.model=='fixed_R')&co.q.isin([.25,.6,.8])].round(3).to_string(index=False))
# Independent nucleation images on porous copper and oxide, ONB only.
pix=pd.read_csv('lee_pixels.csv')
surfs={};rawlee=[];nsd={}
for s in pix.itertuples():
    nsd[s.surface]=10**((46.8-s.NSD_y)*3/(681.5-46.8))
    xl=np.fromstring(s.fig11_x,sep=' ');yl=np.fromstring(s.fig11_y,sep=' ')
    xh=np.fromstring(s.fig10_x,sep=' ');yh=np.fromstring(s.fig10_y,sep=' ')
    q=np.r_[.4*(520-yl)/(520-58),3*(794.5-yh)/(794.5-74.5)]
    t=np.r_[25*(xl-162.3)/(792.3-162.3),40*(xh-152.5)/(1133.5-152.5)]
    assert np.all(np.diff(q)>0)
    surfs[s.surface]=(q,t)
    rawlee.extend(dict(surface=s.surface,fig=11 if j<6 else 10,q=v,dT=u,NSD_ONB_mm2=nsd[s.surface]) for j,(v,u) in enumerate(zip(q,t)))
pd.DataFrame(rawlee).to_csv('lee_measurements.csv',index=False,float_format='%.7g')
out=[]
for geo in ('1L','Pil'):
    met='Cu-'+geo;ox='CuO-'+geo
    ratio=nsd[ox]/nsd[met]
    for q in [.06,.11,.17,.24,.32,.45,.6,.8,.9,1.0,1.05]:
        tc=np.interp(q,*surfs[met]); to=np.interp(q,*surfs[ox])
        rr=ratio**(-1/3)
        out.append(dict(geometry=geo,q=q,N_oxide_over_Cu=ratio,T_Cu=tc,T_oxide=to,delta=to-tc,
         R_shift_K= (to-tc)/q,T_oxide_Nonly=rr*tc,residual_K=to-rr*tc,required_B_K=(to-rr*tc)/q))
lee=pd.DataFrame(out);lee.to_csv('lee_contrast.csv',index=False,float_format='%.7g')
print(lee.round(2).to_string(index=False))
# Recorded-material tolerances and maximum differential drift when sensor mounting changes.
# Cu thermal conductivity nominal 380 W/(m K), depth 4 mm, tolerances ±0.25 mm and ±5% in k.
rmin=(.004-.00025)/(380*1.05);rmax=(.004+.00025)/(380*.95)
print('R range at 4mm if tolerances from Beihang',rmin*1e6,rmax*1e6,'extreme shift K at .8',(rmax-rmin)*.8e6)
# Exploratory two-geometry transfer: learn one heat-flux penalty from the opposite shape only.
# Paired surface data are required. Match at measured oxidized-surface q, interpolate Cu.
pairrows=[]
for geom in ('1L','Pil'):
    ox='CuO-'+geom; cu='Cu-'+geom
    fq,ft=surfs[ox]; u,v=surfs[cu]
    rel=(nsd[ox]/nsd[cu])**(-1/3)
    for q,t in zip(fq,ft):
        if .15<=q<=1.05 and min(u)<=q<=max(u):
            pairrows.append(dict(shape=geom,q=q,oxidized=t,bare=np.interp(q,u,v),rel=rel))
pg=pd.DataFrame(pairrows)
pz=[]
for geom in ('1L','Pil'):
    train=pg[pg['shape']!=geom];test=pg[(pg['shape']==geom)&(pg.q>.5)]
    for effect in ['unchanged','nucleation']:
        for p in [0,1,2]:
            a=train.bare if effect=='unchanged' else train.rel*train.bare
            d=train.oxidized-a
            x=train.q**p
            b=0 if p==0 else (d@x)/(x@x)
            pred=test.bare*(1 if effect=='unchanged' else test.rel)+b*test.q**p
            for idx in pred.index:
                z=test.loc[idx]
                pz.append(dict(held=geom,model=effect+'_'+str(p),b=b,q=z.q,bare=z.bare,observed=z.oxidized,predicted=pred[idx],absK=abs(z.oxidized-pred[idx])))
pz=pd.DataFrame(pz);pz.to_csv('lee_transfer.csv',index=False,float_format='%.8g')
print(pz.groupby(['held','model']).absK.mean().unstack().round(3).to_string())
# Image readout sensitivity. Redraw high-/low-range point groups jointly, preserving splits.
r=np.random.default_rng(2121)
sens=[]
for i in range(400):
    for k in ['Rashid24_1','Rashid24_2','Rashid24_3']:
        q,t=curves[k].T
        cal=q<=.5
        qs=q+r.uniform(-2,2,size=len(q))*.8/623
        ts=t+r.uniform(-2,2,size=len(t))*20/639
        a=qs[cal]**(1/3);z=qs[~cal]**(1/3);c=qs[cal]-a*(a@qs[cal])/(a@a)
        bp=(c@ts[cal]+.3)/(c@c+.2)
        roo=(a@ts[cal])/(a@a)*z
        u=np.sqrt(qs[cal]+.2)
        y={'Rohsenow':roo,'Activation':np.sqrt(qs[~cal]+.2)*(u@ts[cal])/(u@u),'Series_frozen':roo+bp*(qs[~cal]-z*(a@qs[cal])/(a@a))}
        sens.append(dict(trial=i,**{model:np.mean(np.abs(pred-ts[~cal]))for model,pred in y.items()}))
read=pd.DataFrame(sens).groupby('trial').mean().quantile([.025,.5,.975])
print(read.round(4));read.to_csv('digitization.csv',float_format='%.8g')
# Combine activation and series-resistance amplitudes in one local model.
# Calibrate on the matched fluxes of the oxide series. Interpolate Cu on its own branch only.
combo=[];loo=[]
for geom in ('1L','Pil'):
    qu,tu=surfs['Cu-'+geom];qo,to=surfs['CuO-'+geom]
    ca=(qo>=.15)&(qo<=.5);te=(qo>.5)&(qo<=1.05)
    def pair(mask,reference):
        u=qu[reference];v=tu[reference]
        ok=mask&(qo>=min(u))&(qo<=max(u))
        return qo[ok],to[ok]-np.interp(qo[ok],u,v)
    # Use same branch of Cu, keep any oxide points that can be bracketed inside that branch.
    x,y=pair(ca,qu<=.5);z,t=pair(te,qu>.5)
    print(geom,x,y,z,t)
    for omitted in range(len(x)):
        keep=np.arange(len(x))!=omitted
        b,a=np.polyfit(x[keep],y[keep],1)
        loo.append(dict(geometry=geom,omitted_q=x[omitted],a=a,b=b,absK=abs(a+b*z-t).mean()))
    for step in [.5,1.0]:
        rng=np.random.default_rng(2611)
        # Independent uniform perturbations on each already-matched surface temperature.
        yb=y+rng.uniform(-step,step,(5000,len(y)))-rng.uniform(-step,step,(5000,len(y)))
        b,a=np.polyfit(x,yb.T,1)
        print('stress',geom,step,'b',np.quantile(b,[.025,.975]),'constant',np.quantile(a,[.025,.975]))
    # A held-out extrapolation of difference only, separate from absolute predictions.

    for name,f in [('cubic',lambda x:x**(1/3)),('activated',lambda x:(x+.2)**.5),('constant',lambda x:x**0)]:
        for term in ['A','R','both']:
            a,b=np.linalg.lstsq(np.column_stack([f(x)*(term!='R'),x*(term!='A')]),y,rcond=None)[0]
            pred=a*f(z)+b*z
            for q,u,v in zip(z,pred,t):
                combo.append(dict(geometry=geom,basis=name,term=term,ncal=len(x),a=a,b=b,Cu_mm=b*.38,Si_mm=b*.1,q=q,delta=v,prediction=u,absK=abs(v-u)))
cmb=pd.DataFrame(combo);cmb.to_csv('lee_combined.csv',index=False,float_format='%.9g')
print(cmb.groupby(['geometry','basis','term'])[['a','b','Cu_mm','absK']].mean().round(3).to_string())

loo=pd.DataFrame(loo);loo.to_csv('lee_leave_one_out.csv',index=False,float_format='%.8g');print(loo.round(3))
