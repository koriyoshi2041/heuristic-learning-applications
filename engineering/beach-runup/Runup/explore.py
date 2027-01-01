import pandas as pd,numpy as np,models
d=pd.read_csv('power18.csv')
d=d[d['Lab/field']=='F'].reset_index(drop=True)
x=d.Beach.replace(dict(DELILAH='DUCK',DUCK82='DUCK',DUCK94='DUCK',SANDYDUCK='DUCK')).values
source=d.Dataset.values
H,T,b,D,k,z=d.iloc[:,4:10].astype(float).values.T
sand=D<.002
L=9.81*T**2/(2*np.pi); A=(H*L)**.5; s=H/L; u=b/s**.5
M={}
for label in ['Stockdon2006','Power2018','Holman1986','Nielsen2009','Ruggiero2001','Vousdoukas2012','Atkinson2017','Senechal2011']:
 with np.errstate(all='ignore'):
  M[label]=getattr(models,label)(Hs=H,Tp=T,beta=b,r=k).R2
M['stock19']=A*1.1*(.35*b+.5*np.sqrt(.563*b*b+.004))
if __name__=='__main__':
 for l,p in M.items():
  print(l,np.isfinite(p).sum(), np.nanmin(p),np.nanmax(p),[round(np.nanmean(abs(p[i]-z[i])),3) for i in [sand,~sand,H>0]])
 print(pd.DataFrame(dict(site=x,H=H,b=b,s=s,xi=u,D=D,r=z,z=z/H,a=z/A,St=M['Stockdon2006']/z,P=M['Power2018']/z)).groupby('site').mean().round(3).to_string())
