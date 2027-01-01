from simulated import *
import simulated
from functools import lru_cache
# A learned covariance control, supplied with the same no-planet development examples.
dev_examples,_=simulate(174,'dev',768)
D=np.cov(dev_examples[:,:768]);D=.8*D+.2*np.diag(np.diag(D))
A=solve_triangular(cholesky(D,lower=True),np.eye(n),lower=True)
learn=proj(A@B)@A
prior=transform
simulated.transform=lambda m,g='dev':learn if m=='empirical' else prior(m,g)
methods=['D12','night','smooth4','local','GP','empirical','oracle']
a,p=simulate(45629,'dev',2048)
cut={}
for k in methods:cut[k]=evaluate(k,a,p,'dev')[0]['threshold']
print('thresholds',cut,flush=True)
pd.DataFrame([cut]).to_csv('results/thresholds.csv',index=False)
table=[];bands=[];real_data={'frequency':freq};pred={}
for num,world in enumerate(['dev','move','fast']):
 a,p=simulate(27001+num,world,2048);N=len(p);bank={}
 for k in methods:
  r,log,ph=evaluate(k,a,p,world,cut[k] if k!='oracle' else cut['GP'])
  r.update(world=world,N=N);table.append(r)
  if num==0:real_data[k]=ph
  bank[k]=((log[:,4]>r['threshold'])&(log[:,5]>0))
  pred[world+'_'+k]=log
  print(world,k,*[round(r[q],4) for q in ['false_alarm','recovered','matched','observed_period','observed_tail']],flush=True)
 rng=np.random.default_rng(774)
 for name,ok in bank.items():
  if name=='local':continue
  delta=bank['local'].astype(float)-ok
  lo,hi=np.quantile(delta[rng.integers(N,size=(3000,N))].mean(1),[.025,.975])
  bands.append([world,name,delta.mean(),lo,hi])
 # New phases, known frequency, same no-planet samples. Search still covers the whole interval.
 rng=np.random.default_rng(93027+num);target=3.235741
 a[:,N:2*N]=a[:,:N]+.51*np.cos(2*np.pi*(t-t0)[:,None]/target+rng.uniform(0,2*np.pi,N))
 for k in methods:
  r,log,ph=evaluate(k,a,np.full(N,target),world,cut[k])
  r.update(world=world+'_fixed',N=N);table.append(r);pred[world+'_fixed_'+k]=log
 pd.DataFrame(table).to_csv('results/holdout.csv',index=False)
pd.DataFrame(bands,columns=['world','competitor','delta','lo','hi']).to_csv('results/paired.csv',index=False)
pd.DataFrame(real_data).to_csv('results/observed_spectrum.csv',index=False)
np.savez_compressed('results/injections.npz',**pred)
