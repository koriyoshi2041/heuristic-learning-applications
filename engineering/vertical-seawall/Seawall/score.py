from prior import *
df=pd.read_csv('cecioni.csv')
t=df.r.values; z=df.log10_Qstar.values
aa,bb,ww=fit(x,A,g)
for k,p in dict(Eur=eur(t),mixed=mixed(t),exponential=straight(t),CLASHfit=aa*t+bb,oldfit=mixed(t,ww)).items():
 print(k,metrics(p,z),metrics(p[t>3.3],z[t>3.3]))
 df[k]=p
print(pd.DataFrame(dict(x=t,A=z,B=eur(t),C=mixed(t))).groupby(pd.cut(t,[0,1.35,1.6,2,2.5,3.3,4,6]),observed=True).agg({'x':['mean','size'],'A':['mean','std'],'B':'mean','C':'mean'}).round(3))
df.to_csv('fig6_scored.csv',index=False)
# Exact tangency between the two hazards, with no rounded jump.
xc=3/2.2
def tangent(x):
 return np.where(x<=xc,straight(x),straight(xc)-(.5*3*np.log(x/xc)+.5*2.2*(x-xc))/np.log(10))
print("smooth",metrics(tangent(t),z),metrics(tangent(x),A))
