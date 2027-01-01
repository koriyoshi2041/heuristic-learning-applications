import pandas as pd, numpy as np
d=pd.read_csv('source.csv')
for c in d.columns[1:-2]:d[c]=pd.to_numeric(d[c],errors="coerce")
d['grp']=d.Name.astype(str).str.split('-').str[0]
v=d.query('cotad==0 and cotau==0 and b==0 and h>0 and gf==1 and Rc>0 and B==0 and Gc==0 and Bt==0 and h==ht and RF<=3 and CF<=2 and q>=0').dropna(subset=['Hm0 toe','Tm-1,0 toe'])
if __name__=='__main__':
 print(len(v),v.q.eq(0).sum())
 for n,g in v.groupby('grp'):
  print(n,len(g),','.join(map(str,g.RF.unique())),g.CF.mean().round(2), g.q.eq(0).sum(),g.m.min(),g.m.max(),str(g.Remark.dropna().tolist()[:1])[:50],str(d.query("grp==@n").Reference.dropna().tolist()[:1])[:160])
v=v[(v.q>0)&v.Remark.isna()].copy()
v['group']=v.grp.replace({'225':'224'})
H=v['Hm0 toe']; L=9.81*v['Tm-1,0 toe']**2/(2*np.pi)
D=v.h/H; S=H/L; r=v.Rc/H; u=D**2*S; m=1/v.m
E0=.047*np.exp(-(2.35*r)**1.3)
E1=.05*np.exp(-2.78*r)
E2=np.sqrt(L/v.h)*np.where(r<1.35,.011*np.exp(-2.2*r),.0014*r**-3)
E=np.where((m<.002)|(v.h/v['Hm0 deep']>4),E0,np.where(u>.23,E1,E2))
Q=v.q/np.sqrt(9.81*H**3)
y=np.log(Q)
res=y-np.log(E)
