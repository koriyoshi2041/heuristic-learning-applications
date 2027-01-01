from assess import *
from scipy.special import ndtr
def simple_fit(tr):
 def f(b):return P+b[0]+.25*C-np.logaddexp(0,2*(b[1]-U))
 b=least_squares(lambda b:weight[tr]*(f(b)-y)[tr],[-1,2]).x
 return f(b),b
def probe():
 h,b=simple_fit(Q>0)
 print('simple_full',b,np.exp(b))
 joint=pd.read_csv('joint.csv')
 keys=['R75','R75-scale','Power4','R75-adjusted','GB','GB-rel','nosat','Ups']
 refs=[]
 for tag,mask in [('all',Q>0),('gravel',d50>=.002),('sand',d50<.002),('partial',U<0),('int',(U>=0)&(U<1.9)),('high',U>=1.9)]:
  refs+=paired(joint,mask,'simple',keys,tag)
 rr=pd.DataFrame(refs,columns='set candidate other groups rows MAE_candidate MAE_other delta ci_low ci_hi wins'.split())
 rr.to_csv('simple_paired.csv',index=False)
 print(rr.iloc[:8].round(4))
 for tag,mask in [('all',Q>0),('partial',U<0),('intermediate',(U>=0)&(U<1.9)),('high',U>=1.9)]:
  stats=[]
  for s in np.unique(sites[mask]):
   i=mask&(sites==s)
   if i.sum()<5 or np.std(A[i])<.10 or np.ptp(C[i])>1e-6 or np.ptp(K[i])>1e-6:continue
   x=A[i]-np.mean(A[i]);obs=x@y[i]
   stats.append([groups[i][0],s,i.sum(),x@x/len(x),obs/len(x),x@joint.simple.values[i]/len(x),x@joint.R75.values[i]/len(x)])
  r=pd.DataFrame(stats,columns='group site n xx xy simple R75'.split())
  r.to_csv('elasticity_'+tag+'.csv',index=False)
  if len(r)==0:continue
  d=r[['xx','xy','simple','R75']].groupby(r.group).mean().values
  rng=np.random.default_rng(499)
  boot=d[rng.integers(0,len(d),size=(10000,len(d)))].sum(axis=1)
  print('slope',tag,len(d),r.n.sum(),d.sum(0)[1:]/d.sum(0)[0],np.percentile(boot[:,1]/boot[:,0],[2.5,97.5]))
def trunc():
 # Truncated normal likelihood in log qs, treating the source study limits as fixed bounds.
 lo,hi=np.log(.1),np.log(401.4)
 for name in ['Ups','nosat','simple']:
  for tag,mask in [('all',Q>0),('gravel',d50>=.002)]:
   tr=mask
   if name=='Ups':
    b=solve(tr,'Ups')
    def h(v):return form(v,'Ups')
   elif name=='nosat':
    b=linear(reg(U,C,o=P),tr)
    def h(v):return P+v[0]+v[1]*U+v[2]*C
   else:
    b=simple_fit(tr)[1]
    def h(v):return P+v[0]+.25*C-np.logaddexp(0,2*(v[1]-U))
   def loss(b):
    mu=h(b[:-1])[tr]
    sd=np.exp(b[-1])
    a,c=(lo-mu)/sd,(hi-mu)/sd
    Z=np.where(a<0,ndtr(c)-ndtr(a),ndtr(-a)-ndtr(-c))
    return np.average(.5*((y[tr]-mu)/sd)**2+b[-1]+np.log(np.maximum(Z,1e-250)),weights=weight[tr]**2)
   ini=np.r_[b,.4]
   bounds=[(-12,12)]*len(b)+[(-1,2)]
   if name=='Ups':bounds[1]=(.1,6)
   z=minimize(loss,ini,method='L-BFGS-B',bounds=bounds,options={'maxiter':300})
   print('trunc',name,tag,z.success,z.fun,np.round(z.x,4))
def one_random():
 d=pd.read_csv('joint.csv')
 weights={}
 for k in ['simple','Ups','R75-scale']:
  h=0*y
  for j in range(7):
   tr=(df.fold!=j).values;te=~tr
   qh=simple_fit(tr)[0] if k=='simple' else nested(k,tr,te)
   h[te]=latent(qh,tr)
  weights[k]=h
 print('simple weights',np.unique(weights['simple']))
 # Average all possible reference observations within each site with equal probability.
 data={}
 for k in ['simple','Ups','R75-scale']:
  r=y-d[k].values
  for typ,w in [('adj',weights[k]),('none',0*y),('full',0*y+1)]:
   ee=[]
   for s in np.unique(sites[N>=10]):
    i=sites==s
    a=r[i,None]-w[i,None]*r[i]
    er=np.abs(a)
    val=(er.sum()-np.trace(er))/(i.sum()*(i.sum()-1))
    ee.append([groups[i][0],s,val])
   data[k+'-'+typ]=pd.DataFrame(ee,columns=['group','site','MAE']).groupby('group').MAE.mean()
 print('all anchor errors',pd.DataFrame(data).mean())
 pd.DataFrame(data).to_csv('all_anchor_groups.csv')
if __name__=='__main__':probe();trunc();one_random()
