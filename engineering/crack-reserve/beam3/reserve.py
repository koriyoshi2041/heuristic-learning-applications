"""Exploratory decomposition defined after examining the external failure.
All regressions use only the original Nakarai 2016 specimens.
"""
import numpy as np
import pandas as pd
from evaluate import train,test,matrices,folder
from scipy.optimize import brentq
def derive(t):
    W,N,ref,ep=matrices(t)
    d=t.d.to_numpy()
    f=t.fc.to_numpy()
    rho=t.rho_percent.to_numpy()/100
    area=t.b.to_numpy()*d/1000
    # equivalent reinforcement ratio. Force factor x solves x^3=(ref*x)/(ref*x-ep).
    def ratio(strain,eps):
        return np.array([brentq(lambda x:x*x*(x-b/a)-1,max(0,b/a),max(0,b/a)+2) for a,b in zip(strain,eps)])
    eCr=N*ratio(ref,ep)
    prestress=200000*rho*ep*1e-6
    return W,N,area,rho,ep,eCr,prestress
A,base,At,rt,et,Et,pt=derive(train)
X,N,area,r,e,E,p=derive(test)
P=test.copy()
P['Vcr_implicit']=E
P['Vu_Eonly']=E
# Slender-beam peak equation from Phoeuk et al. (2025), ag bounded below by 25 mm.
f=P.fc.to_numpy()
d=P.d.to_numpy()
s=P.ad.to_numpy()
P['Vu_Phoeuk25']=.57*np.clip((2700/d)**(1/3),1,2.7)*np.clip(s**-1.2,.22,1)*(100*np.minimum(r,.06)*np.minimum(f,80))**(1/3)*area
P['Vu_Zsutty']=2.21*(r*f/s)**(1/3)*area
# Compare the implicit solution to using just one step at nominal shear.
P['Vu_Eone']=N*(matrices(test)[2]/(matrices(test)[2]-e))**(1/3)
P['Vu_clip']=np.maximum(test.Vu_Strain,test.Vcr_Strain)
P['Vu_NiwaFloor']=np.maximum(N,test.Vu_Strain)
P['Vu_implicitFloor']=np.maximum(E,test.Vu_Strain)
P['Vu_direct_size_clip']=np.maximum(test.Vu_Size,test.Vcr_Size)
# Three coefficients each. Train on Vpeak/Vcr, peak stress or the measured increment.
def fit(label,left,right,target):
    b=np.linalg.lstsq(left,target,rcond=None)[0]
    print(label,'estimated from N16',b)
    return right@b
R=fit('logR',A,X,np.log(train.Vu/train.Vcr))
P['Vu_Nratio']=N*np.exp(np.maximum(0,R))
P['Vu_Eratio']=E*np.exp(np.maximum(0,R))
inc=fit('increment',A,X,(train.Vu-train.Vcr)/At)
P['Vu_Ninc']=N+area*np.maximum(0,inc)
P['Vu_Einc']=E+area*np.maximum(0,inc)
anch=fit('peak-E',A,X,(train.Vu-Et)/At)
P['Vu_Eresid']=E+area*np.maximum(0,anch)
# Concrete precompression-equivalent stress based on equilibrium with the bottom steel.
Aq=np.column_stack([A[:,:2],pt])
Xq=np.column_stack([X[:,:2],p])
incp=fit('equilibrium',Aq,Xq,(train.Vu-train.Vcr)/At)
P['Vu_Npre']=N+area*np.maximum(0,incp)
P['Vu_Epre']=E+area*np.maximum(0,incp)
# Same inputs, target, feature count and log link as the direct model, without the floor.
P['Vu_Pdirect']=N*np.exp(fit('direct-p',Aq,Xq,np.log(train.Vu/base)))
q=fit('logRp',Aq,Xq,np.log(train.Vu/train.Vcr))
P['Vu_Nlogp']=N*np.exp(np.maximum(0,q))
P['Vu_Elogp']=E*np.exp(np.maximum(0,q))
# Same three coefficients on measured peak; differentiate raw versus log amount.
P['Vu_unfloored']=N+area*fit('peak-N',Aq,Xq,(train.Vu-base)/At)
P['Vu_Nresid']=np.maximum(N,P.Vu_unfloored)
P['Vu_Empirical']=area*np.maximum(0,fit('empirical',A,X,train.Vu/At))
P['Vu_Npre0']=N+area*np.maximum(0,fit('no-prestrain',A[:,:2],X[:,:2],(train.Vu-train.Vcr)/At))
P['Vu_Epre0']=E+area*np.maximum(0,fit('no-prestrain',A[:,:2],X[:,:2],(train.Vu-train.Vcr)/At))
P['Vu_Nlogp0']=N*np.exp(np.maximum(0,fit('no-prestrain-log',A[:,:2],X[:,:2],np.log(train.Vu/train.Vcr))))
# Supplementary reconstructions of published diagonal-crack predictors,
# with more inputs. Use the authors' tabulated steel/concrete data.
# Sato–Kawakane eqs. 11,14, 2008 and Hyodo et al. eqs. 2,8, 2017.
# Assume a singly reinforced cracked section for the flexural strain estimate.
mask=P.study.to_numpy()=='SK08'
es=np.array([187,187,187,187,205,205,205,205,201,201]+[190]*6+[201]*4+[200]*4+[201]*8)
sg=np.array([2.1,2.3,.4,.3,3.5,3.3,.2,.3,2.3,.3,1.6,1.7,1.7,.3,0,.2,1.5,1.6,0,0,1.6,1.7,.4,.3,2.5,2.5,.5,.6,2.5,2.5,.3,.3])
assert len(es)==sum(mask)==len(sg)
s0=np.array([-29,-27,-54,-45,-86,-67,-335,-332,-363,-357,-280,-295,-79,-62,-34,-5,2,-26,-463,-468,-440,-376,-390,-377])
Ec=P.Ec_GPa.to_numpy()*1000
Es=np.r_[es,[200]*len(s0)]*1000
# For SK08 use bottom-fibre stress as the proxy for stress at tension steel.
zero=np.r_[e[mask]-sg/Ec[mask]*1e6,s0]
P['eps0_extra']=zero
P['Es_extra']=Es
k2=np.sqrt(2*r*Es/Ec+(r*Es/Ec)**2)-r*Es/Ec
tau=np.where(mask,.11*Ec**.4*P.ft.to_numpy()**.2*(100*r)**(1/3)*P.d.to_numpy()**(-.4)*(.75+1.4/3),N/area)
er=1e6*tau*1.5/(Es*r*(1-k2/3))
factor=np.array([brentq(lambda x:x*x*(x-b/a)-1,max(0,b/a),max(0,b/a)+2) for a,b in zip(er,zero)])
P['Vcr_paperApprox']=area*tau*factor
P['Vu_paperInc']=P['Vcr_paperApprox']+area*np.maximum(0,inc)
# Eqs. 4 & 5 of Sato & Kawakane are high-strength diagonal-cracking models.
P['Vcr_Fujita']=180*f**(-.5)*d**(-.5)*(100*r)**(1/3)*(.75+1.4/s)*area
P['Vcr_Suzuki']=.66*(d/1000)**(-.4)*(100*r)**(1/3)*(.75+1.4/s)*area
P['Vu_FujitaInc']=P['Vcr_Fujita']+area*np.maximum(0,inc)
P['Vu_SuzukiInc']=P['Vcr_Suzuki']+area*np.maximum(0,inc)
P['Vu_EoneInc']=P['Vu_Eone']+area*np.maximum(0,inc)
for source in ['SK08','JS17']:
    part=P[P.study==source]
    for label in ['Vcr_Niwa','Vcr_implicit','Vcr_paperApprox']+(['Vcr_Fujita','Vcr_Suzuki'] if source=='SK08' else []):
        print('crack control',source,label,'MAPE',100*abs(part[label]/part.Vcr-1).mean(),'exp/cal',(part.Vcr/part[label]).mean())
P.to_csv(folder/'all_stages.csv',index=False)
q=P[P.Vu.notna()].copy()
q['bar']=q.series.map({'I-234':32,'I-250':19,'II-250':25,'III-500':19,'IV-500':22,'V-250':22,'V-500':32,'V-1000':32})
pred=q[[i for i in q if i.startswith('Vu_')]]
err=100*abs(pred.div(q.Vu,axis=0)-1)
def summarize():
    groups=q[['series','grade','Vu']].join(pred).groupby(['series','grade']).mean()
    ratios=groups.xs('H',level=1)/groups.xs('L',level=1)
    col={'MAPE':err.mean(),'groups':err.groupby(q.series).mean().mean(),'ratioMAPE':100*abs(ratios[pred.columns].div(ratios.Vu,axis=0)-1).mean(),'p90':err.quantile(.90),'d_le500':err[q.d<=500].mean()}
    for k in ['d','grade','bar']:
        by=err.groupby(q[k]).mean()
        col.update({k+str(v):by.loc[v] for v in by.index})
    for flag,txt in [(q.fc<120,'f_lt120'),(q.fc>=120,'f_ge120'),(q['mode']!='SCy','no_yield')]:
        col[txt]=err[flag].mean()
    return pd.DataFrame(col)
report=summarize()
print(report.round(2).to_string())
report.to_csv(folder/'reserve_scores.csv')
q.to_csv(folder/'reserve_predictions.csv',index=False)

for other in ['Vu_Niwa','Vu_Eonly','Vu_Eresid','Vu_implicitFloor','Vu_Eratio','Vu_Epre0','Vu_paperInc']:
    delta=err.Vu_Einc-err[other]
    grouped=delta.groupby(q.series).mean()
    print('by series vs',other,'wins',sum(grouped<0),'ties',sum(abs(grouped)<1e-8),'delta',round(delta.mean(),3))
    print('range deleting one series',np.round([min(delta[q.series!=s].mean() for s in grouped.index),max(delta[q.series!=s].mean() for s in grouped.index)],3))
print('SK08 group sizes',q.groupby('series').size().to_dict())
print('SK08 bar sizes',q.groupby('bar').size().to_dict())
print('SK08 depth sizes',q.groupby('d').size().to_dict())
print('SK08 Vu_Einc reserve strictly positive',sum(q.Vu_Einc>q.Vcr_implicit))
print('SK08 actual reserve strictly positive',sum(q.Vu>q.Vcr))
print('SK08 corrected reserve by size')
print(q.assign(measured=(q.Vu-q.Vcr)/(q.b*q.d)*1000,fitted=(q.Vu_Einc-q.Vcr_implicit)/(q.b*q.d)*1000).groupby('d')[['measured','fitted']].mean())

# Recheck the earlier leave-one-mixture-out setting on the 2016 training study.
mix=train.beam.str[-2].to_numpy()
out={}
for hold in np.unique(mix):
    ok=mix!=hold
    take=mix==hold
    z=(train.Vu.to_numpy()-train.Vcr.to_numpy())/At
    inc_fit=np.maximum(0,A[take]@np.linalg.lstsq(A[ok],z[ok],rcond=None)[0])*At[take]
    peak=base[take]*np.exp(A[take]@np.linalg.lstsq(A[ok],np.log(train.Vu.to_numpy()[ok]/base[ok]),rcond=None)[0])
    for name,c in [('Eonly',Et[take]),('Einc',Et[take]+inc_fit),('Eclip',np.maximum(Et[take],peak)),('Strain',peak),('Niwa',base[take])]:
        out.setdefault(name,np.zeros(len(A)))[take]=c
trpred=pd.DataFrame(out)
print('2016 leave-one-mixture-out MAPE',100*(trpred.div(train.Vu,axis=0)-1).abs().mean())
pd.concat([train[['beam','Vcr','Vu']],trpred],axis=1).to_csv(folder/'within2016.csv',index=False)
# Specimen-level reserve bias in MPa. Strictly positive reserve counted only for rounded values.
diag=q[['id','series','grade','fc','d','bar']].copy()
for label,prediction in [('obs',q.Vu-q.Vcr),('estimate',q.Vu_Einc-q.Vcr_implicit),('crack_error',q.Vcr_implicit-q.Vcr)]:
    diag[label]=1000*prediction/(q.b*q.d)
diag['reserve_error']=diag.estimate-diag.obs
diag['peak_error']=diag.crack_error+diag.reserve_error
diag.to_csv(folder/'increments_MPa.csv',index=False)
print('MPa bias',diag[['crack_error','reserve_error','peak_error']].mean())
print('MAE MPa',diag[['crack_error','reserve_error','peak_error']].abs().mean())
print('SK08 5 macro series')
print(err.assign(macro=q.series.str.split('-').str[0]).groupby('macro')[['Vu_Niwa','Vu_Einc','Vu_Eonly','Vu_implicitFloor']].mean())
