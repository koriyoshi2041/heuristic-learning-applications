"""JSCE 65 (2009), tables 4-8. Post-hoc checks of location, capacity and force decomposition."""
import numpy as np,pandas as pd,itertools
t=pd.read_csv('table8.csv')
t['L_dp']=t.L/t.dp
t['R']=t.Vu-t.Vcr
t['scale']=t.A*t.fy*(t.d-t.dp)/(3000*t.d)
t['fraction']=t.R/t.scale
t['near']=t.L_dp<=1
t['gate']=t.Vcr+t.near*t.scale
t['always']=t.Vcr+t.scale
t['depth']=t.Vcr+(t.d>=500)*t.scale
t['height_width']=t.Vcr+((t.d>=500)&(t.b==300))*t.scale
t['L_absolute']=t.Vcr+(t.L<=50)*t.scale
t['L_over_d']=t.Vcr+(t.L<=.1*t.d)*t.scale
t['theta_deg']=np.rad2deg(np.arctan2(t.dp,t.L))
f=pd.read_csv('frozen.csv')
t=t.merge(f[['id','transformed','arch']],how='left')
assert (t.near==(t['mode']=='SC')).all()
t.to_csv('geometry.csv',index=False)
a=[]
for tag,c in [('all8',t),('G6',t[t.b==300]),('G500H',t[t.id.str.startswith('G-HAS50-')])]:
 for m in 'Vcr transformed arch always gate depth height_width L_absolute L_over_d'.split():
  if c[m].isna().any():continue
  a.append([tag,m,len(c),abs(c[m]-c.Vu).mean(),100*abs(c[m]/c.Vu-1).mean()])
q=pd.DataFrame(a,columns='set model n MAE MAPE'.split());q.to_csv('scores.csv',index=False)
print(q.round(2))
# F500/G500 identifications from table 7. Exact symmetric decomposition by observed outcome labels.
f=f[f.series.isin(['F','G'])&(f.d==500)].copy()
f['mode']=np.where(f.id.isin(['F-LAS50-2','G-HAS50-1','G-HAS50-2','G-LAS50-2']),'SC','DT')
f['err']=f.Vu-f.transformed
f.to_csv('modes.csv',index=False)
assert len(f)==8
r=[]
for col in ['Vu','transformed','err','Vcr','extra']:
 g=f.groupby(['series','mode'])[col]
 mean=g.mean().unstack()
 w=g.size().unstack()/4
 mix=(w.loc['G']-w.loc['F'])@mean.mean(axis=0)
 within=w.mean(axis=0)@(mean.loc['G']-mean.loc['F'])
 x=f.groupby('series')[col].mean()
 gap=x.loc['G']-x.loc['F']
 assert abs(gap-mix-within)<1e-8
 r.append([col,*mean.values.ravel(),gap,mix,within])
p=pd.DataFrame(r,columns='target F_DT F_SC G_DT G_SC gap composition conditional'.split());print(p.round(3));p.to_csv('account.csv',index=False)
s=[]
for Fh,Fl,Gh,Gl in itertools.product(*[f[(f.series==g)&(f.shrink==sh)].index for g in 'FG' for sh in 'HL']):
 x=f.loc[[Fh,Fl,Gh,Gl]]
 z=x.iloc[2:].mean(numeric_only=True)-x.iloc[:2].mean(numeric_only=True)
 s.append([*x.id,z.Vu,z.transformed,z.err])
w=pd.DataFrame(s,columns='FH FL GH GL peak prediction gap'.split());w.to_csv('repeats.csv',index=False)
print(w.gap.describe())
print(f[['id','Vu','transformed','err','mode']])
