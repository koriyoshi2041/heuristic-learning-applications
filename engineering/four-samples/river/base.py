import pandas as pd,numpy as np
f=pd.read_csv('river.csv')
t=pd.read_csv('published.csv')
idx=f.reset_index().set_index('idx')['index'].loc[t['sample']].values
assert np.allclose(f.qs.values[idx],t.obs)
Q,W,S,d16,d50,d84,d90,obs=f['Q W S d16 d50 d84 d90 qs'.split()].values.T
ln=np.log
rho,g,R=2650e3,9.81,1.65
q=Q/W
qstar=q/(g*S*d84**3)**.5
p=np.where(qstar<100,.23,.31)
tau=.015*S/R*qstar**(2*p)/p**2.5
m=(5*S+.06)*(d84/d50)**(4.4*S**.5-1.5)
m2=1.5*S**.75
scale=rho*(g*R*d84**3)**.5
def reck(m):
 return ln(14*scale*tau**2.5/(1+(m/tau)**4))
def basin(s):
 for pattern in ['Chippewa','East-Fork','Fall river','Rio Cordon','Severaisse','Salmon','Sprague River','Squaw Creek','St Louis','Sunlight Creek','Toutle River','San Juan','Williams Fork','Clearwater','Talkeetn']:
  if pattern in s:return pattern
 if s=='East Fork 1976':return 'East-Fork'
 if s=='Cleawater':return 'Clearwater'
 return s
groups=f.site.map(basin).values
sites=f.site.values
y=ln(obs)
if __name__=='__main__':
 print('groups',len(set(groups)))
 for v in [m,m2]:
  res=reck(v)[idx]-ln(t.Recking.values)
  print(np.quantile(res,[0,.1,.25,.5,.75,.9,1]),np.mean(abs(res)<.001),np.mean(abs(reck(v)[idx]-y[idx])))
 print(f.groupby('site').size().describe())
