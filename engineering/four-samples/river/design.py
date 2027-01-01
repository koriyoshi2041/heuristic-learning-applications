"""Matched evaluation across sampling designs. Keep a common random third for evaluation per site."""
import pandas as pd,numpy as np
s=pd.read_csv('slope20.csv')
v=pd.read_csv('river.csv')
rng=np.random.default_rng(1203)
out=[]
B=300
for d in s.itertuples():
 f=v[v.site==d.site]
 X=np.log((f.Q/f.W).values);Y=np.log(f.qs.values)
 n=len(X)
 order=rng.random((B,n)).argsort(axis=1)
 val=order[:,:n//3];bag=order[:,n//3:]
 pool=np.take_along_axis(bag,X[bag].argsort(axis=1),axis=1)
 n0=pool.shape[1];k=n0//4
 def sub(a,m):
  return np.take_along_axis(a,rng.random(a.shape).argsort(axis=1)[:,:m],axis=1)
 for m in [2,4,8,12]:
  opts={'random':bag[:,:m],'strata':np.hstack([sub(a,1) for a in np.array_split(pool,m,axis=1)]),'edges':np.hstack([pool[:,:m//2],pool[:,-m//2:]])}
  if k>=m//2:
   opts['tails']=np.hstack([sub(pool[:,:k],m//2),sub(pool[:,-k:],m//2)])
   opts['center']=sub(pool[:,k:-k],m)
  for design,idx in opts.items():
   assert np.all(np.diff(np.sort(idx,axis=1),axis=1)>0)
   a=X[idx];b=Y[idx];xa=a.mean(1,keepdims=True);ya=b.mean(1,keepdims=True)
   p=((a-xa)**2).sum(1,keepdims=True)
   h=((a-xa)*(b-ya)).sum(1,keepdims=True)
   def loss(b0):return abs(ya+b0*(X[val]-xa)-Y[val]).mean()
   raw=np.divide(h,p,out=np.full_like(p,d.common),where=p>1.e-9)
   blend=(h+d.penalty*d.common)/(p+d.penalty)
   out.append(dict(site=d.site,group=d.group,size=m,design=design,ss=p.mean(),weight=(p/(p+d.penalty)).mean(),common=loss(d.common),blend=loss(blend),local_clip=loss(np.clip(raw,0,6)),half=loss((np.clip(raw,0,6)+d.common)/2),ridge1=loss((h+d.common)/(p+1)),local=loss(raw)))
o=pd.DataFrame(out)
o.to_csv('design_sites.csv',index=False)
def tab(x):
 return x.groupby(['size','design','group']).mean(numeric_only=True).groupby(['size','design']).mean()
r=tab(o);r.to_csv('design_scores.csv');print(r.round(4).to_string())
u=o[o['size']<=4].pivot(index=['group','site'],columns=['size','design'],values='blend').groupby(level=0).mean()
diff=[]
for k in [2,4]:
 for scheme in ['center','edges','tails','random']:
  a=(u[k,scheme]-u[k,'strata']).values
  l,h=np.quantile(rng.choice(a,size=(10000,len(a))).mean(1),[.025,.975])
  diff.append([k,scheme,len(a),a.mean(),l,h,(a>0).sum()])
t=pd.DataFrame(diff,columns='size vs groups minus_strata low high wins_strata'.split())
t.to_csv('design_ci.csv',index=False);print(t.round(4))
