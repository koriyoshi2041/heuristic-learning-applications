from explore import *
W=(b*H*H*L)**(1/3)
def score(P,xx=x,y=z):
 out=[]
 for k in sorted(set(xx)):
  i=xx==k
  Y=y[i]
  row={'site':k,'n':len(Y)}
  for m,p in P.items():
   yy=p[i]
   a=np.log(yy/Y)
   e=np.abs(a[:,None]-a[None,:])
   l=np.abs((yy/Y)[:,None]**(-1)*yy[None,:]-Y[None,:])
   ii=~np.eye(len(yy),dtype=bool)
   row[m]=e[ii].mean();row[m+'_m']=l[ii].mean()
  out.append(row)
 return pd.DataFrame(out).set_index('site')
M['PoateTp']=.33*b**.5*H*T
M['W']=W
M['per']=W/(T**(1/3))
M['powerH']=H
M['base']=H**0
M['A']=A
M['H2L']=(H*H*L)**(1/3)
def grouped(x,features,y):
 out=np.zeros(len(y))
 for k in np.unique(x):
  i=x==k
  avg=np.mean([np.mean(np.log(y[x==j]/features[x==j])) for j in np.unique(x) if j!=k])
  out[i]=features[i]*np.exp(avg)
 return out
if __name__=='__main__':
 a=score(M);a['sand']=[k not in ['CHESIL','LOEBAR','HAYLING','SLAPTON'] for k in a.index]
 print(a[['n','W','Power2018','Holman1986','Stockdon2006','PoateTp','H2L']].round(3).to_string())
 print(pd.DataFrame({k:[a[k].mean(),a[a.sand][k].mean(),a[~a.sand][k].mean(),a[k+'_m'].mean(),np.mean(abs(grouped(x,v,z)-z))] for k,v in M.items()},index=['maeln','sand','gravel','m','LOSO_m']).T.round(3))
