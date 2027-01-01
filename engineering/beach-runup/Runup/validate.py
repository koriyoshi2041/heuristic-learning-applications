from wedge import *
def newmodel(X):
 X=X.copy()
 X['V']=1.0
 return X
M['fitfree']=np.zeros_like(H)
M['fithomog']=np.zeros_like(H)
for k0 in set(x):
 train=x!=k0
 for label,X,v in [('fitfree',np.log(np.c_[H,T,b]),np.log(z)),('fithomog',np.log(np.c_[H/L,b]),np.log(z/L))]:
  X=X.copy();v=v.copy()
  ew=np.zeros_like(z)
  test=X[~train].copy()
  for k1 in set(x):
   i=x==k1
   X[i]-=X[i].mean(axis=0);v[i]-=v[i].mean()
   ew[i]=1/i.sum()**.5
  coef=np.linalg.lstsq((ew[:,None]*X)[train],(ew*v)[train],rcond=None)[0]
  M[label][~train]=np.exp(test@coef)*(L[~train] if label=='fithomog' else 1)
a=score(M)
a.to_csv('site.csv')
external=pd.read_csv('lidar_runup_data_for_GP_training.csv')
h,t,slope,Y=external.iloc[:,1:].values.T
l=9.81*t*t/2/np.pi
k0=['Stockdon2006','Holman1986','Ruggiero2001','Vousdoukas2012','Atkinson2017','Senechal2011','Nielsen2009']
m2={k:getattr(models,k)(Hs=h,Tp=t,beta=slope).R2 for k in k0}
m2['stock19']=np.sqrt(h*l)*1.1*(.35*slope+.5*np.sqrt(.563*slope**2+.004))
m2['W']=(h*h*l*slope)**(1/3);m2['per']=m2['W']/t**(1/3);m2['A']=np.sqrt(h*l);m2['H2L']=(h*h*l)**(1/3)
m2['PoateTp']=.33*h*t*slope**.5
m2['base']=h**0;m2['powerH']=h
for label,X,v,Xe in [('fitfree',np.log(np.c_[H,T,b]),np.log(z),np.log(np.c_[h,t,slope])),('fithomog',np.log(np.c_[H/L,b]),np.log(z/L),np.log(np.c_[h/l,slope]))]:
 ew=np.zeros_like(z)
 for k1 in set(x):
  i=x==k1
  X[i]-=X[i].mean(axis=0);v[i]-=v[i].mean();ew[i]=1/i.sum()**.5
 coef=np.linalg.lstsq(ew[:,None]*X,ew*v,rcond=None)[0]
 m2[label]=np.exp(Xe@coef)*(l if label=='fithomog' else 1)
ext=score(m2,np.repeat('Narrabeen',len(h)),Y).iloc[0]
S=pd.DataFrame({k:[a[k].mean(),a[k+'_m'].mean(),ext.get(k),ext.get(k+'_m'),np.mean(abs(v-z)) if k not in ['base','W','A','per','H2L','fitfree','fithomog','powerH'] else np.nan,np.mean(abs(grouped(x,v,z)-z)) if k not in ['fitfree','fithomog'] else np.nan] for k,v in M.items()},index=['local_ln','local_m','N_ln','N_m','raw_m','LOSO_m']).T
print(S.round(4).to_string())
S.to_csv("runup.csv")
print(len(Y),np.min(Y),np.median(Y))
