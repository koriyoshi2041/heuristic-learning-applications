"""Recreate exploratory comparisons for the no-stirrup slender beam data."""
from pathlib import Path
import subprocess
import hashlib
import zipfile
import os
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from sklearn.ensemble import HistGradientBoostingRegressor
os.chdir(Path(__file__).resolve().parent)
data = Path('ghn9z27z6b.xlsx')
if not data.exists():
    z = data.with_suffix('.zip')
    if not z.exists():
        subprocess.check_call(['curl','-fsSL','--retry','3','https://data.mendeley.com/public-api/zip/ghn9z27z6b/download/1','-o',str(z)])
    with zipfile.ZipFile(z) as file:
        data.write_bytes(file.read(next(i for i in file.namelist() if i.endswith('xlsx'))))
assert hashlib.sha256(data.read_bytes()).hexdigest()=='2011466b526617321f7767bc6ae2bef1ab38d4b4186572c62ec6b3f632aa066d'
t=pd.read_excel(data,header=None,skiprows=7)
t.columns='source id test b h cover d a ad steel pc fy fc Pu'.split()
assert len(t)==608 and len(t[t.ad>=2.5])==502
# 14 near-duplicate test names. Use the full series, not the 1992 reprint.
t=t[(t.ad>=2.5)&~t.source.str.startswith('Drangsholt')].copy().reset_index(drop=True)
t['group']=t.source.str.extract(r'^(\S*?)[., ]')[0].replace({'Salandra':'Ahmad','Cossio':'Siess','Feldman':'Siess'})
g=t.group.to_numpy()
b,d,a,f,As,P=[t[c].to_numpy() for c in 'b d a fc steel Pu'.split()]
r=As/(b*d)
s=a/d
y=P*1000/(b*d)
assert len(t)==488 and len(np.unique(g))==35
assert np.max(abs(s-t.ad))<.05 and np.max(abs(100*r/t.pc-1))<.05
# Nominal stress in MPa. Data do not include aggregate size. Use 25 mm in Phoeuk.
N=.2*(100*r*f)**(1/3)*(1000/d)**.25*(.75+1.4/s)
U=r*200000/(4700*np.sqrt(f))
U0=.02*200000/(4700*np.sqrt(30))
def k(u): return np.sqrt(2*u+u*u)-u
C=N*(k(U)/k(U0))*(U0/U)**(1/3)
base={'Niwa':N,'Compression':C,
      'Zsutty':2.21*(r*f/s)**(1/3)*np.maximum(1,2.5/s),
      'Phoeuk25':.57*np.clip((2700/d)**(1/3),1,2.7)*np.clip(s**-1.2,.22,1)*(100*np.minimum(r,.06)*np.minimum(f,80))**(1/3),
      'Transformed_only':k(U)*np.sqrt(f),
      'Depth_only':N/(.75+1.4/s),'Span_only':N/(1000/d)**.25,
      'Crack_crossover':N*(2/(1+(d/250)*(U0/U)**(4/3)))**.5*(d/250)**.25*(U0/U)**(1/3),
      'Lever_arm':C*(1-k(U)/3)/(1-k(U0)/3),'Lower_power':N*(U/U0)**(1/12),
      'Niwa_fc60':N*np.minimum(1,60/f)**(1/3)}
df=pd.DataFrame({m:v for m,v in base.items() if m not in ['Transformed_only','Depth_only','Span_only']})
X=np.log(np.stack([r/.02,f/30,d/250,s/3],axis=1))
z=np.log(y)
for group in np.unique(g):
    tr=g!=group
    te=g==group
    for name,v in base.items():
        df.loc[te,name+'_fit']=v[te]*np.exp(np.mean((z-np.log(v))[tr]))
    # Size-only correction of Zsutty, free power model, and flexible comparator
    for name,W,offset in [('Size_Zsutty',X[:,2:3],np.log(base['Zsutty'])),('Power',X,0),('Power_knot',np.column_stack([X,np.maximum(X[:,3],0)]),0)]:
        W=np.column_stack([np.ones(len(z)),W])
        beta=np.linalg.lstsq(W[tr],(z-offset)[tr],rcond=None)[0]
        df.loc[te,name]=np.exp((offset+W@beta)[te])
    for name,D,S in [('Implicit_crack',d/250,s-.5),('NoDepth_crack',1,s-.5),('NoSpan_crack',d/250,2.5),('RootDepth_crack',(d/250)**.5,s-.5)]:
        def predict(beta):
            c,h=np.exp(beta)
            a0=c*(f/30)**.5
            return 2*a0/(1+np.sqrt(1+4*h*D*S*(.02/r)*a0))
        beta=least_squares(lambda p:np.log(predict(p)[tr])-z[tr],np.log([3,.5])).x
        df.loc[te,name]=predict(beta)[te]
    model=HistGradientBoostingRegressor(random_state=17,l2_regularization=1,max_iter=70,max_leaf_nodes=8)
    df.loc[te,'HGB']=np.exp(model.fit(X[tr],z[tr]).predict(X[te]))
assert np.isfinite(df.values).all()
ape=abs(df.div(y,axis=0)-1)*100
macro=ape.groupby(g).mean()
tab=pd.DataFrame({'MAPE':ape.mean(),'macro':macro.mean(),'p90':ape.quantile(.9),'over25pct':(df.div(y,axis=0)>1.25).mean()*100,
                   'fc_ge60':ape[f>=60].mean(),'fc_lt60':ape[f<60].mean(),'ad_gt2.7':ape[s>2.7].mean(),
                   'without_two_largest':ape[~np.isin(g,['Kani','Krefeld'])].mean()})
tab.to_csv('scores.csv')
macro.to_csv('groups.csv')
pd.concat([t[['source','group','id','test','Pu']],df.mul(b*d/1000,axis=0)],axis=1).to_csv('pred_kN.csv',index=False)
print(tab.round(3).to_string())
rng=np.random.default_rng(4173)
ix=rng.integers(0,len(macro),(30000,len(macro)))
n=ape.groupby(g).size().to_numpy()
for lhs,rhs in [('Compression','Niwa'),('Compression_fit','Niwa_fit'),('Compression','Phoeuk25'),('Compression','Zsutty'),('Compression','Power')]:
    delta=(macro[lhs]-macro[rhs]).to_numpy()
    print(lhs,rhs,'wins',sum(delta<0),'95% point,macro',np.quantile((delta*n)[ix].sum(1)/n[ix].sum(1),[.025,.975]),np.quantile(delta[ix].mean(1),[.025,.975]))
print('n high strength',sum(f>=60),'n ad>2.7',sum(s>2.7),'k coefficient',np.median(C/(k(U)*np.sqrt(f)*(1000/d)**.25*(.75+1.4/s))))
# Pairwise diagnostic. Reused specimens are not independent.
I,J=np.where(g[:,None]==g)
ix=(abs(np.log(s[I]/s[J]))<.03)&(abs(np.log(f[I]/f[J]))<.1)&(abs(np.log(d[I]/d[J]))<.05)&(abs(np.log(b[I]/b[J]))<.05)&(r[I]>1.5*r[J])&(t.source.to_numpy()[I]==t.source.to_numpy()[J])
i,j=I[ix],J[ix]
pairs=pd.DataFrame(dict(group=g[i],id_hi=t.id.to_numpy()[i],id_lo=t.id.to_numpy()[j],actual=y[i]/y[j],Compression=C[i]/C[j],Niwa=N[i]/N[j]))
pairs.to_csv('pairs.csv',index=False)
print('pairs,groups',len(pairs),pairs.group.nunique())
for m in ['Compression','Niwa']:
    score=abs(pairs[m]/pairs.actual-1)*100
    print(m,score.mean(),score.groupby(pairs.group).mean().mean())
print(pairs.head())
for r0 in [.01,.02,.03]:
    ref=U0*r0/.02
    c2=C*(ref/U0)**(1/3)*k(U0)/k(ref)
    print('rho0',r0,'MAPE',100*abs(c2/y-1).mean())
print(t[['d','ad','pc','fc']].agg(['min','max']))
print(macro[['Niwa','Compression']].round(2))
