"""Half beam. Plane stress CST bulk, discrete damage joint, steel trusses with slip, condensed exactly.
All dimensions in mm, MPa, N. Positive normal displacement opens joint. No test labels used.
"""
import numpy as np
from scipy.sparse import coo_matrix,bmat,csc_matrix
from scipy.sparse.linalg import splu
from scipy.linalg import solve
from functools import lru_cache
from types import SimpleNamespace
B=300.;H=580.;d=500.;Es=201000.;Ec=46600.;nu=.2;ft=6.4;fc=120.
@lru_cache(maxsize=32)
def mesh(h=35.,top=True,L=50.,foot=850.,lt=120.,E=Ec,cuts=()):
 # Constant inclined cut crosses compression reinforcement at y=515. 
 slope=(1450.-L-foot)/515.
 at=lambda y:foot+slope*y
 y=np.unique(np.concatenate([np.linspace(a,b,1+max(1,round((b-a)/h))) for a,b in [(0.,80.),(80.,515.),(515.,580.)]]))
 n=len(y);nodes=[];tri=[];segments=[];edges=[];num=0
 pre=[q for q in cuts if q<foot];post=[q for q in cuts if q>at(H)]
 assert len(cuts)==len(pre)+len(post)
 cidx=len(pre)
 lines=[-500.+0*y]+[q+0*y for q in pre]+[at(y)]+[q+0*y for q in post]+[1750.+0*y]
 for a,b in zip(lines,lines[1:]):
  assert np.min(b-a)>0
  nx=round(np.mean(b-a)/h)
  X=np.linspace(a,b,nx+1).T;ix=np.arange(num,num+X.size).reshape(X.shape);num+=X.size
  nodes.extend(np.stack((X,np.broadcast_to(y[:,None],X.shape)),axis=-1).reshape(-1,2))
  m=ix[:-1,:-1].ravel();l=m+nx+1
  tri.extend(np.vstack((np.c_[m,m+1,l+1],np.c_[m,l+1,l])))
  edges.append(ix)
 x=np.array(nodes);t=np.array(tri)
 xy=x[t]
 x1,x2,x3=xy[:,:,0].T;y1,y2,y3=xy[:,:,1].T
 A=((x2-x1)*(y3-y1)-(x3-x1)*(y2-y1))*.5
 assert np.min(A)>0
 dx=np.c_[y2-y3,y3-y1,y1-y2]/(2*A[:,None])
 dy=np.c_[x3-x2,x1-x3,x2-x1]/(2*A[:,None])
 G=np.zeros((len(t),3,6))
 G[:,0,0::2]=dx;G[:,1,1::2]=dy;G[:,2,0::2]=dy;G[:,2,1::2]=dx
 D=E/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,.5*(1-nu)]])
 ke=(G.transpose(0,2,1)@D@G)*(B*A[:,None,None])
 dof=np.stack((2*t,2*t+1),axis=2).reshape(-1,6)
 rows=[np.repeat(dof,6,axis=1).ravel()];cols=[np.tile(dof,(1,6)).ravel()];vals=[ke.ravel()]
 fsh=np.bincount(dof.ravel(),weights=((G.transpose(0,2,1)@(D@[-1e-6,-1e-6,0]))*(B*A[:,None])).ravel(),minlength=2*num)
 # Interface normals and tangents, jump right - left. 
 normal=np.array([1.,-slope])/np.hypot(1.,slope);tangent=np.array([slope,1.])/np.hypot(1.,slope)
 constraint=[]
 ids_cut=[cidx]+[q for q in range(len(edges)-1) if q!=cidx]
 for q in ids_cut:
  unit=(normal,tangent) if q==cidx else ([1.,0.],[0.,1.])
  for il,ir in zip(edges[q][:,-1],edges[q+1][:,0]):
   for a,b in unit:constraint.append({2*ir:a,2*ir+1:b,2*il:-a,2*il+1:-b})
 # steel truss nodes continuous across cut; separate constrained axial split can yield at interface.
 nd=2*num;fixed=list(2*edges[-1][:,-1]);capacity=[];rf=[]
 def spring(i,j,k):
  rows.extend([i,i,j,j]);cols.extend([i,j,i,j]);vals.extend([k,-k,-k,k])
 bars=[(80,3*794.2,1183)]+([(515,3*506.7,378)] if top else [])
 for level,area,fy in bars:
  cut=[]
  for side in range(len(edges)):
   row=edges[side][np.where(y==level)[0][0]]
   if side>0 and side!=cidx+1:nd-=1
   ids=np.arange(nd,nd+len(row));nd+=len(row)
   dl=np.diff(x[row,0]);kb=area*Es/dl
   spring(ids[1:],ids[:-1],kb)
   spring(ids,2*row,area*Es*(np.r_[dl,0]+np.r_[0,dl])/(2*lt**2))
   if side==cidx:cut.append(ids[-1])
   if side==cidx+1:cut.append(ids[0])
   if side==len(edges)-1:fixed.append(ids[-1])
   elif side==0 and level==80:spring(ids[:1],2*row[:1],np.array([area*Es/1.]))
   rf.append((ids,dl,area,fy))
  constraint.append({cut[1]:1.,cut[0]:-1.});capacity.append(area*fy)
 # Vertical displacement averaged over bearing footprints by integrating linear shape functions.
 def bearing(j,center):
  c={}
  for ix in edges:
   z=ix[j]
   for i,k in zip(z[:-1],z[1:]):
    x1,x2=x[i,0],x[k,0];lo=max(x1,center-50);hi=min(x2,center+50)
    if lo>=hi:continue
    w=(hi-lo)*.01;h1=(.5*(hi+lo)-x1)/(x2-x1)
    c[2*i+1]=c.get(2*i+1,0.)+w*(1-h1);c[2*k+1]=c.get(2*k+1,0.)+w*h1
  assert abs(sum(c.values())-1)<1e-10
  return c
 c_load=bearing(-1,1500.)
 left_fraction=sum(c_load.get(2*i+1,0) for sub in edges[:cidx+1] for i in sub[-1])
 constraint.extend([{i:-v for i,v in c_load.items()},bearing(0,0.)])
 free=np.setdiff1d(np.arange(nd),fixed)
 K=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(nd,nd)).tocsc()[free][:,free]
 r,i,v=zip(*[(r,i,v) for r,c in enumerate(constraint) for i,v in c.items()])
 J=coo_matrix((v,(r,i)),shape=(len(constraint),nd)).tocsc()[:,free]
 m=J.shape[0]
 system=bmat([[K,J.T],[J,None]],format='csc')
 lu=splu(system)
 rhs=np.zeros((len(free)+m,m))
 rhs[-m:-1,:-1]=np.eye(m-1)
 rhs[:-m,-1]=np.pad(fsh,(0,nd-len(fsh)))[free]
 sol=lu.solve(rhs)
 R=-sol[-m:,:]
 scale=np.linalg.norm(R[:-1,:-1],ord=np.inf)
 sym_err=np.max(abs(R[:-1,:-1]-R[:-1,:-1].T))/scale
 U=np.zeros((nd,m));U[free]=sol[:-m]
 cons=np.max(abs(J@U[free]-rhs[-m:]))
 assert sym_err<1e-7 and cons<1e-6,(sym_err,cons)
 # Return support reaction consistency, integrated active section and slip checks.
 ar=B*np.hypot(1,slope)*.5*(np.r_[np.diff(y),0]+np.r_[0,np.diff(y)])

 n0=n
 if cuts:
  ar=np.r_[ar,np.tile(ar/np.hypot(1,slope),len(cuts))];y=np.tile(y,len(cuts)+1);n=len(y)
 trs=[(np.diff(U[ids],axis=0)/dl[:,None]*Es,fy) for ids,dl,area,fy in rf]
 return SimpleNamespace(R=R,n0=n0,bulk=(U,dof,G,D,A,xy.mean(1)) if h==25 else None,lf=left_fraction,n=n,nb=len(bars),ar=ar,y=y,cap=np.array(capacity),s=slope,nelem=len(t),nodes=num,nd=nd,sym=sym_err,compat=cons,trs=trs,normal=normal,tangent=tangent)
def step(M,deflection,shrink,wprev,damage,plastic,interlock,defect,Gf=0.231,K0=1600.,slip0=.10,tol=5e-6,maxiter=4000,eps=1e-8,aggsize=20.):
 # At equilibrium R maps interface jumps, slider openings, imposed displacement, shrinkage to conjugate forces.
 n=M.n;N=2*n;R=M.R
 free=deflection is None
 if free:R=R-np.outer(R[:,-2],R[-2])/R[-2,-2]
 w=wprev.copy();w[-2:]=0 if free else deflection,shrink
 # effective pre-notch at the bottom, damage retained during unloading
 a=np.maximum(damage, (M.y<defect).astype(float))
 initial=a.copy()
 # trial steel yield with 1D return to admissible domain at the interface
 ii=np.arange(N); a0=ft/K0;wf=Gf/ft-a0/2
 assert wf>0
 v=np.zeros(len(M.cap))
 for it in range(maxiter):
  wn=w[:N:2];ws=w[1:N:2]
  opening=wn.clip(min=0)
  eq=np.sqrt(opening**2+0.5*ws**2)
  ov=(eq-a0).clip(min=0)
  anew=np.maximum(initial,1-a0/np.maximum(eq,a0)*np.exp(-ov/wf))
  # secant iteration, history only accepted after converged displacement increment
  a=anew
  cap=interlock*.18*np.sqrt(fc)/(.31+24*opening/(aggsize+16))
  ratio=abs(ws).clip(min=1e-12)/slip0
  Kagg=a*cap/slip0*(np.tanh(ratio)/ratio)
  kn=K0*np.where(wn<0,1,1-a)
  kt=K0*.5*(1-a)+Kagg
  if interlock==0:
   kn=kn+K0*eps;kt=kt+K0*eps
  mat=R[:N+M.nb,:N+M.nb].copy()
  mat[ii[::2],ii[::2]]+=M.ar*kn
  mat[ii[1::2],ii[1::2]]+=M.ar*kt
  rhs=-(R[:-2,-2:]@w[-2:])
  rhs[:N]-=mat[:N,N:]@plastic
  # enumerate elastic-plastic active states of crossing sections
  q=solve(mat[:N,:N],np.column_stack([rhs[:N],mat[:N,N:]]),assume_a='pos',check_finite=False)
  u=q[:,0];m0=q[:,1:]
  g=mat[N:,:N]@u+mat[N:,N:]@plastic-rhs[N:]
  sch=mat[N:,N:]-mat[N:,:N]@m0
  dp=np.zeros(M.nb)
  if np.any(abs(g)>M.cap):
   for _ in range(18):
    for j in range(M.nb):
     v0=g[j]+sch[j]@dp-sch[j,j]*dp[j]
     dp[j]=-(v0-np.clip(v0,-M.cap[j],M.cap[j]))/sch[j,j]
  qnew=np.r_[u-m0@dp,plastic+dp]
  err=np.max(abs(qnew-w[:-2]))
  residual=mat@w[:-2]+R[:-2,-2:]@w[-2:]
  resid=np.max(abs(residual[:N]))/1000
  if err<tol and resid<.015:break
  w[:-2]=qnew if it<700 else .55*qnew+.45*w[:-2]
 else:
  raise RuntimeError((deflection,shrink,err,resid))
 if free:w[-2]=-(M.R[-2]@w)/M.R[-2,-2]
 F=M.R@w
 tn=kn*wn;ts=kt*ws
 mixed=ts*M.tangent[1]+tn*M.normal[1]
 q=M.n0
 check=(mixed[:q]@M.ar[:q])
 # right face drops relative to left under force; its interface resisting forces equal -mixed
 norm=-M.normal[1]*(M.ar[:q]@tn[:q])/1e3;agg=-M.tangent[1]*(M.ar[:q]@(Kagg[:q]*ws[:q]))/1e3
 V=F[-2]/1000
 info=dict(V=V,pad=M.lf*V,normal=norm,agg=agg,cohesive=-check/1000-norm-agg,balance=abs(F[-2]*(1-M.lf)+check)/1000,
  support=abs(F[-1]-F[-2])/1e3,damage=np.average(a,weights=M.ar),cracked=float(M.ar[a>.99].sum()/M.ar.sum()),imax=it+1,residual=resid,
  max_w=opening.max(),max_s=abs(ws).max(),max_comp=-tn.min(),steel_bottom=-F[N]/(3*794.2),steel_top=-F[N+1]/(3*506.7) if M.nb==2 else 0.,
  slip_top=w[N+1] if M.nb==2 else 0.,axial_max=max(np.max(abs(t@w))/fy for t,fy in M.trs))
 return w,a,w[N:-2].copy(),info
def run(h=40,top=True,L=50.,shrink=100.,defect=0.,interlock=1.,step_mm=.12,last=8.,lt=120.,foot=850.,Gf=.231,K0=1600.,slip0=.10,eps=1e-8,cuts=(),aggsize=20.):
 M=mesh(h,top,L,foot,lt,cuts=cuts)
 n=M.n;w=np.zeros(M.R.shape[1]);a=np.zeros(n);p=np.zeros(M.nb)
 # shrink generates unloaded curvature; find zero-load mean deflection before loading
 for sh in np.linspace(0,shrink,max(2,int(abs(shrink)/100)+1)):
  w,a,p,pre=step(M,None,sh,w,a,p,interlock,defect,Gf,K0,slip0,eps=eps,aggsize=aggsize)
 dep=w[-2]
 series=[];hist=[]
 for dd in np.arange(0,last+step_mm*.5,step_mm):
  w,a,p,info=step(M,dep+dd,shrink,w,a,p,interlock,defect,Gf,K0,slip0,eps=eps,aggsize=aggsize)
  series.append(dict(u=dd,pre=dep,pre_bar=pre["steel_bottom"],pre_damage=pre["damage"],**info))
  hist.append(np.array([M.y,w[:2*n:2],w[1:2*n:2],a]))
 return series,np.array(hist)
if __name__=='__main__':
 import time
 for top in [False,True]:
  t=time.time();S,H1=run(top=top)
  print('time',time.time()-t,'peak',max(S,key=lambda x:x['V']))
  for b in S[::5]:print(' '.join('%s:%.3f'%(k,b[k]) for k in ['u','V','damage','cracked','max_comp','steel_top','agg','max_w','balance','support','imax']))
