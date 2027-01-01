from run import *
from scipy.special import expit
from itertools import chain
# all same flow ties resolved by fixed seed order, never by measured sediment
df=pd.read_csv('predictions.csv')
def anchor(a,quantile=.5,seed=302,random=False):
 rng=np.random.default_rng(seed)
 if random:ranks=rng.random(len(f))
 else:
  target=pd.Series(a).groupby(sites).transform('quantile',q=quantile).values
  ranks=np.abs(a-target)+rng.random(len(f))*1.e-11
 return pd.Series(ranks).groupby(sites).transform('idxmin').values.astype(int)
def within(x):return x-bysite(x,'mean')
def fit(tr,x):return np.linalg.lstsq(x[tr]*weight[tr,None],within(y)[tr]*weight[tr],rcond=None)[0]
def mod():
 fix={}
 for name,cols in {
 'q':[A],'Q':[H],'QW':[H,G],'R':[reck(m2)],
 'q-S':[A,A*bysite(C)],'q-T':[A,A*bysite(T)],
 'q-rel':[A,A*bysite(X)],
 'q-qstar':[A,A*bysite(B)],
 'q-T-S':[A,A*bysite(T),A*bysite(C)],
 'q-grad':[A,A*bysite(D)],
 'q-Z':[A,Z**2],
 'q-V':[A,V**2],
 'q-all':[A,A*bysite(C),A*bysite(X),A*bysite(D),Z**2],
 'QW-T':[H,G,A*bysite(T)],
 }.items():
  x=design(*map(within,cols));fix[name]=x
 out={k:df[k].values for k in ['R74','R75','R74-scale','R75-scale','Power4','Power8','GB','GB-rel','Eff4b','R-refit4']}
 out['const']=0*y
 co=[]
 for name,x in fix.items():
  val=0*y
  for j in range(7):
   tr=(df.fold!=j).values;te=~tr
   b=fit(tr,x);val[te]=x[te]@b
   co.append([name,j,*b])
  out[name]=val
 pd.DataFrame(co).to_csv('within_coef.csv',index=False)
 return out
def mixed(h):
 # out-of-fold predictions of systematic error at a site, used for shrinkage
 r=y-h
 b=bysite(r,'mean')
 e=(r-b)**2
 out=0*y
 for j in range(7):
  tr=(df.fold!=j).values;te=~tr
  wa=weight[tr]**2
  sig2=np.average((e*N/(N-1))[tr],weights=wa)
  v=np.average((b**2-e/(N-1))[tr],weights=wa)
  out[te]=max(v,0)/(max(v,0)+sig2)
 return out
def predict(out,idx0):
 res={}
 for k,h in out.items():res[k]=h+y[idx0]-h[idx0]
 return pd.DataFrame(res)
def err(pred,idx0):
 inds=(N>=10)&(idx0!=np.arange(len(f)))
 return score(pred.loc[inds].reset_index(drop=True),y[inds],sites[inds],groups[inds])
def main():
 idx0=anchor(A)
 out=mod()
 p=predict(out,idx0)
 print(err(p,idx0).round(3).to_string())
 p.insert(0,'anchor_row',idx0);p.to_csv('anchor_predictions.csv',index=False)
 err(p.iloc[:,1:],idx0).to_csv('anchor_metrics.csv')
 print(pd.read_csv('within_coef.csv').groupby('0').mean().round(3))
if __name__=='__main__':main()
