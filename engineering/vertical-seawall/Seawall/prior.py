from imp import *
def eur(x):return np.log10(np.where(x<1.35,.011*np.exp(-2.2*x),.0014*x**-3))
def straight(x):return np.log10(.011)-2.2*x/np.log(10)
def mixed(x,w=.5):return w*straight(x)+(1-w)*eur(x)
def fit(t,z,l):
 def balanced_fit(X,b):
  w=np.sqrt(1/pd.Series(l).map(pd.Series(l).value_counts()).values)
  return np.linalg.lstsq(X*w[:,None],b*w,rcond=None)[0]
 slope,intc=balanced_fit(np.c_[t,t**0],z)
 w=balanced_fit((straight(t)-eur(t))[:,None],z-eur(t))[0]
 return slope,intc,w
def metrics(pred,y):return np.round([np.mean(pred-y),np.mean((pred-y)**2)**.5,np.mean(abs(pred-y)),np.mean(abs(pred-y)<np.log10(2))],4)
if __name__=='__main__':
 print('old fit',fit(x,A,g))
 trn=np.zeros_like(A); wgt=trn.copy(); off=trn.copy(); rescl=trn.copy()
 for k in np.unique(g):
  i=g==k
  a,b,w=fit(x[~i],A[~i],g[~i]); print(k,a,b,w)
  trn[i]=a*x[i]+b;wgt[i]=mixed(x[i],w)
  off[i]=B[i]+np.mean(A[~i]-B[~i]);rescl[i]=C[i]+np.mean(A[~i]-C[~i])
 for label,val in dict(Eur=B,SE=C,EurOff=off,SEOff=rescl,straight=straight(x),**{'half':mixed(x)},exp_fit=trn,mix_fit=wgt).items():
  print(label,metrics(val,A),np.round([metrics(val[g==k],A[g==k])[1] for k in np.unique(g)],3))
