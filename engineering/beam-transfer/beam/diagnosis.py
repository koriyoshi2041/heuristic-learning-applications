"""Independent stress recovery in the uncracked elastic bulk and force/energy budgets for reference configurations."""
from fem import *
from sweep import dump,baseline
def detail(top,shrink,cuts=()):
 M=mesh(25,top,50,850,120,cuts=cuts)
 U,dof,G,D,A,xy=M.bulk
 w=np.zeros(M.R.shape[1]);a=np.zeros(M.n);p=np.zeros(M.nb)
 out=[]
 states=[]
 for sh in np.linspace(0,shrink,max(2,int(abs(shrink)/100)+1)):
  w,a,p,pre=step(M,None,sh,w,a,p,1.,0.)
 dep=w[-2]
 for dd in np.arange(131 if cuts else 91)*.1:
  w,a,p,z=step(M,dep+dd,shrink,w,a,p,1.,0.)
  plastic=p.copy()
  states.append(w.copy())
  du=U@w
  strain=(G@du[dof][:,:,None]).squeeze(-1)
  stress=(strain+np.r_[shrink*1e-6,shrink*1e-6,0])@D
  sx,sy,tau=stress.T
  tensile=.5*(sx+sy)+np.hypot(.5*(sx-sy),tau)
  compress=.5*(sx+sy)-np.hypot(.5*(sx-sy),tau)
  # Drop 100 mm around interface, loading pads and ends; check elastic assumption elsewhere.
  x,y=xy.T;mask=(x>120)&(x<1640)&(abs(x-850-y*M.s)>100*np.hypot(1,M.s))&((x-1500)**2+(y-H)**2>100**2)
  frac=lambda b:100*A[mask&b].sum()/A[mask].sum()
  out.append(dict(top=top,extra=len(cuts),balance=z["balance"],strength_ratio=z["axial_max"],peak_compression=z["max_comp"],shrink=shrink,u=dd,V=z['V'],tensile_pct=frac(tensile>ft),compress_pct=frac(compress<-fc),max_tension=tensile[mask].max(),max_compression=-compress[mask].min(),cracked=z['cracked'],agg=z['agg'],pad=z['pad'],normal=z['normal'],cohesive=z['cohesive']))
 W=np.array(states);R=M.R[:-1,:];F=W@R.T
 dq=np.diff(W[:,:-1],axis=0);mf=(F[1:]+F[:-1])/2
 work=np.cumsum(dq*mf,axis=0)/1e3
 K=R[:,:-1]
 energy=(.5*(W[:,:-1]@K.T)+W[:,-1:]@R[:,[-1]].T)*W[:,:-1]
 dU=(energy.sum(1)-energy[0].sum())/1e3
 # N mm divided by 1000 gives J. w excludes free shrink DOF in work calculation.
 for j,r in enumerate(out):
  v=work[j-1] if j else np.zeros(len(K))
  r.update(work=v[-1],bulk=dU[j],joint=-sum(v[:2*M.n]),plastic=-sum(v[2*M.n:-1]),difference=v.sum()-dU[j])
 return out
if __name__=='__main__':
 rows=[]
 for sh in [612,-28]:
  for top in [0,1]:
   o=detail(top,sh);rows+=o
   print(max(o,key=lambda r:r['V']),flush=True)
 dump(rows,'stress.csv')
