from base import *
from sklearn.model_selection import GroupKFold
from sklearn.ensemble import HistGradientBoostingRegressor
from scipy.optimize import least_squares
def bysite(a,meth='median'):
 return pd.Series(a).groupby(sites).transform(meth).values
def design(*v):return np.column_stack(v)
def one(x):return np.ones_like(x)
def linear(spec,train,target=y,w=None):
 offset,X=spec
 if w is None:w=weight
 return np.linalg.lstsq(X[train]*w[train,None],(target-offset)[train]*w[train],rcond=None)[0]
N=bysite(y,'size')
weight=1/np.sqrt(N)
A,B,C,D,E,T,M,H,G,K,F=map(ln,(q,qstar,S,d84/d50,d84/d16,tau,m,Q,W,d84,scale))
P=ln(rho*q*S)
X=T-M
Z=A-bysite(A)
V=H-bysite(H)
L=T-bysite(T)
O=one(Q)
def reg(*xs,o=0):return (o,design(O,*xs))
specs={
 'R74':(reck(m),None),'R75':(reck(m2),None),
 'R74-scale':reg(reck(m)),'R75-scale':reg(reck(m2)),
 'Power4':reg(A,C,K),
 'Power8':reg(H,G,C,K,D,E,ln(d90/d84)),
 'Power4-rel':reg(A,C,K,Z),
 'Power8-rel':reg(H,G,C,K,D,E,ln(d90/d84),Z),
 'Power8-rel2':reg(H,G,C,K,D,E,ln(d90/d84),Z,V),
 'Shields4':reg(X,C,D,o=F),
 'Shields4-rel':reg(X,C,D,Z,o=F),
 'Eff4':reg(X,C,D,o=P),
 'Eff4-rel':reg(X,C,D,Z,o=P),
 'Eff4-Q':reg(X,C,D,V,o=P),
 'Eff4-T':reg(X,C,D,L,o=P),
 'Eff5-rel':reg(X,C,D,E,Z,o=P),
 'Eff5':reg(X,C,D,E,o=P),
 'Eff5b':reg(T,C,D,E,o=P),
 'Eff5b-rel':reg(T,C,D,E,Z,o=P),
 'Eff5b-rel2':reg(T,C,D,E,Z,V,o=P),
 'Eff4b':reg(T,C,D,o=P),
 'Eff4b-rel':reg(T,C,D,Z,o=P),
 'Eff3-rel':reg(X,C,Z,o=P),
 'Eff3':reg(X,C,o=P),
 'Eff2-rel':reg(X,Z,o=P),
 'Eff2':reg(X,o=P),
 'R-offset-rel':reg(Z,o=reck(m)),
 'R-scale-rel':reg(reck(m),Z),
 'R-refit4':None,'R-refit4-rel':None,'R-refit4-relQ':None,
 'GB':None,'GB-rel':None,
}
features=design(H,G,C,K,D,E,ln(d90/d84),T,M,reck(m),reck(m2))
def pred(k,tr,te):
 if k.startswith('GB'):
  d=design(features,Z,V) if k.endswith('rel') else features
  return HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=12,l2_regularization=5,random_state=2026).fit(d[tr],y[tr],sample_weight=weight[tr]**2*50).predict(d[te]),[]
 if k.startswith('R-refit'):
  def f(b,i):return F[i]+b[0]+b[1]*T[i]-np.logaddexp(0,b[2]-b[3]*X[i])+(b[4]*(V if k.endswith('Q') else Z)[i] if len(b)>4 else 0)
  ini=[ln(14),2.5,0,4]+([1] if 'rel' in k else [])
  b=least_squares(lambda b:(f(b,tr)-y[tr])*weight[tr],ini,bounds=([-30,0,-15,0]+([-8] if len(ini)>4 else []),[30,8,15,15]+([8] if len(ini)>4 else []))).x
  return f(b,te),b
 o,d=specs[k]
 if d is None:return o[te],[]
 b=linear((o,d),tr)
 return (o+d@b)[te],b
def score(oo,y=y,sites=sites,groups=groups):
 err=(oo.sub(y,axis=0)).abs()
 row=err.mean()
 site=err.groupby(sites).mean()
 group=site.groupby(pd.Series(groups,index=sites).groupby(level=0).first()).mean()
 return pd.DataFrame({'MALE':group.mean(),'x':np.exp(group.mean()),'site':site.mean(),'row':row,'fac2':(err<ln(2)).mean(),'fac10':(err>ln(10)).mean()}).sort_values('MALE')
def main():
 oof=pd.DataFrame(index=f.index,columns=specs.keys(),dtype=float)
 folds=np.zeros(len(f))
 cf=[]
 for j,(tr,te) in enumerate(GroupKFold(7).split(Q,groups=groups)):
  folds[te]=j
  for k in specs:
   h,b=pred(k,tr,te);oof.loc[te,k]=h;cf.append([j,k,*b])
 print(score(oof).round(3).to_string())
 pd.DataFrame(cf).to_csv('coef.csv',index=False)
 pd.concat([f[['idx','site']],pd.DataFrame({'group':groups,'fold':folds.astype(int),'y':y}),oof],axis=1).to_csv('predictions.csv',index=False)
 score(oof).to_csv('metrics.csv')
if __name__=='__main__':main()
