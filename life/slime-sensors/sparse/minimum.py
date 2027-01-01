import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import warnings,sys,json,numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csr_matrix
warnings.filterwarnings("ignore",message="Unrecognized options detected.*")
# Minimum robust cover. A row is one comparison. Compress duplicates and discard supersets.
def minimum(rows):
 n=rows.shape[1]
 if len(rows)==0:return [],[],0,0
 masks={int.from_bytes(r,'little')for r in np.packbits(rows,axis=1,bitorder='little')}
 essential=[]
 for a in sorted(masks,key=lambda x:(x.bit_count(),x)):
  if not any((m&a)==m for m in essential):essential.append(a)
 m=np.array([[(mask>>i)&1 for i in range(n)]for mask in essential],dtype=np.int8)
 free=np.ones(len(m),dtype=bool); greedy=[]
 while free.any():
  i=m[free].sum(axis=0).argmax();greedy.append(int(i));free[m[:,i]>0]=False
 sol=milp(np.ones(n),integrality=np.ones(n),bounds=Bounds(0,1),constraints=LinearConstraint(csr_matrix(m),1,np.inf),options=dict(threads=1,mip_rel_gap=0))
 assert sol.success and abs(sol.mip_dual_bound-sol.fun)<1e-5
 ids=np.flatnonzero(sol.x>.5).tolist()
 assert rows[:,ids].any(axis=1).all() and len(ids)==round(sol.fun)
 return ids,greedy,len(essential),round(sol.mip_dual_bound)
def test(m):
 cases=m['cases'];q=np.array([c['q']for c in cases]);idx=m['id'];count=len(idx)
 # Report all complementary two-wall shortcuts. Check against any other calibration state, including
 # helpful singles, neutral singles, neutral or helpful adjacent pairs, and no openings.
 pos=[j for j,x in enumerate(cases)if x['twins']]
 negatives=np.array([j for j,x in enumerate(cases)if x['gain']==0])
 if not pos:return
 eps=.001
 for mode in ['alarm','shorter','which']:
  good=[];bad=[];constraints=[];owner=[];stops=[]
  for j in pos:
   others=[0] if mode=='alarm' else negatives if mode=='shorter' else np.flatnonzero(np.arange(len(cases))!=j)
   gap=np.abs(q[others]-q[j]).max(axis=1)
   mark=np.argmin(gap)
   if gap[mark]<=2*eps+1e-9:
    bad.append([cases[j]['doors'],cases[others[mark]]['doors'],gap[mark].item()]);continue
   good.append(cases[j]['doors'])
   constraints.extend(np.abs(q[others]-q[j])>2*eps+1e-9)
   stops.append(len(constraints))
  matrix=np.array(constraints,dtype=bool).reshape(-1,count)
  ids,g,irred,bound=minimum(matrix)
  def score(ids):
   if not len(matrix):return 0
   yes=matrix[:,ids].any(axis=1)
   return int(np.logical_and.reduceat(yes,[0]+stops[:-1]).sum())
  rg=np.random.default_rng(8756+m['seed']);k=len(ids)
  strongest=np.argsort(-np.abs(q[0]),kind='stable')[:k]
  rand=np.mean([score(rg.choice(count,k,replace=False))for _ in range(64)])
  assert score(ids)==len(good)
  yield dict(seed=m['seed'],W=m['W'],lift=m['lift'],mode=mode,meters=count,states=len(cases),targets=len(pos),separable=len(good),k=k,lower=bound,greedy=len(g),chosen=[idx[i]for i in ids],largest=score(strongest),random=rand,valid=good,ambiguous=bad,rows=len(matrix),essential=irred)
for line in sys.stdin:
 m=json.loads(line)
 for row in test(m):
  print(json.dumps(row,separators=(',',':')),flush=True)
