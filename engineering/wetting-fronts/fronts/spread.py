"""A geometrical front-propagation experiment. Periodic domain. No measured curve in generator."""
from locked import *
from scipy.spatial import cKDTree
import csv
from collections import defaultdict

def summary(a):
 return np.mean(a),np.std(a,ddof=1),*np.quantile(a,[.025,.975])
def save(fn,head,z):
 with open(fn,'w',newline='') as w:
  t=csv.writer(w);t.writerow(head.split());t.writerows(z)
def fronts(rep,side,res,kmax):
 rng=np.random.default_rng(77109+rep)
 N=rng.poisson(side**2)
 grid=(np.indices((res,res)).transpose(1,2,0).reshape(-1,2)+.5)*side/res
 x=side*rng.random((N,2))
 tree=cKDTree(x,boxsize=side)
 r,i=tree.query(grid,k=kmax+1)
 near=r[:,0]
 # A unit mean intensity, v=1. Diffusive radius sqrt(t), continuous germ generation rate=1 up to time 3.
 yield 'uniform',near,0
 yield 'diffusion',near**2,0
 mark=rng.gamma(4/3,.75,size=N)
 for ell in [0,1,4,8,16]:
  if ell==0: v=np.sqrt(mark)
  else:
   patch=rng.gamma(4/3,.75,size=(side//ell,side//ell))
   v=np.sqrt(patch[tuple((x/ell).astype(int).T)])
  times=(r[:,:kmax]/v[i[:,:kmax]]).min(1)
  # Certify closest arrival against all omitted sites. Recompute any ambiguous pixels exactly.
  idx=np.where(r[:,kmax]/v.max()<times)[0]
  for base in range(0,len(idx),96):
   h=idx[base:base+96]
   dx=np.abs(grid[h,None,0]-x[None,:,0]);dy=np.abs(grid[h,None,1]-x[None,:,1])
   times[h]=np.sqrt(((np.minimum(dx,side-dx)**2+np.minimum(dy,side-dy)**2)/(v[None,:]**2)).min(1))
  yield ('independent' if ell==0 else 'patch'+str(ell)),times,len(idx)
 # The marginal rate is shared across all cells in a large patch. Keep each patch causally separate.
 nv=rng.gamma(4/3,.75,size=(side//4,side//4))
 yield 'isolated',near/np.sqrt(nv[tuple((grid/4).astype(int).T)]),0
 # Constant emission in real time. Stop at 3, beyond all shape test quantiles.
 def born():
  stop=3.;tmin=np.full(len(grid),np.inf)
  pts=side*rng.random((rng.poisson(side**2*stop),2))
  birth=rng.uniform(0,stop,len(pts))
  nei=cKDTree(pts,boxsize=side)
  rs,ids=nei.query(grid,k=kmax+1)
  tmin=(rs[:,:kmax]+birth[ids[:,:kmax]]).min(1)
  left=np.where(rs[:,kmax]<tmin)[0]
  for h,nb in zip(left,nei.query_ball_point(grid[left],r=tmin[left])):
   dx=np.abs(grid[h]-pts[nb])
   tmin[h]=(np.linalg.norm(np.minimum(dx,side-dx),axis=1)+birth[nb]).min()
  return tmin,len(left)
 t,c=born();yield 'continuous',t,c
 # Triangular lattice, pitch 1, height sqrt(3)/2. Torus chosen to fit an integer number of cells.
 u=np.indices((side,side)).reshape(2,-1).T.astype(float)
 u[:,0]+=.5*(u[:,1]%2);u[:,1]*=np.sqrt(3)/2
 sizes=side*np.array([1,np.sqrt(3)/2]);vgrid=(grid*sizes/side+rng.uniform(0,1,2))%sizes
 yield 'triangular', cKDTree(u,boxsize=sizes).query(vgrid)[0],0

def run():
 u=np.arange(0.0,3.001,.025)
 sc=[];lines=[];ticks=[];groups=defaultdict(list)
 for res,num in [(128,24),(256,6)]:
  for rep in range(num):
   for key,t,redo in fronts(rep,64,res,32):
    traj=np.sort(t);t50,t90=np.quantile(t,[.5,.9]);z=1-np.searchsorted(traj,t50*u,side='right')/len(traj)
    groups[(res,key)].append(z)
    d=[np.mean(abs(z[u>1]-curve(u[u>1],m))) for m in models]
    sc.append([res,rep,key,t50,t90,t90/t50,redo,*d])
  print('completed',res,flush=True)
 save('runs.csv','res rep case t50 t90 ratio fallback '+' '.join(models),sc)
 for (res,key),z in groups.items():
  a=np.array([x[5] for x in sc if x[0]==res and x[2]==key])
  err=np.mean([x[7:] for x in sc if x[0]==res and x[2]==key],0)
  ticks.append([res,key,len(a),*summary(a),*err])
  for j,s in enumerate(u):lines.append([res,key,s,*summary(np.array(z)[:,j])])
  print(res,key,np.round([np.mean(a),*err],4),flush=True)
 save('sim.csv','res case n ratio sd p025 p975 '+' '.join(models),ticks)
 save('coverage.csv','res case u mean sd p025 p975',lines)
if __name__=='__main__':run()
