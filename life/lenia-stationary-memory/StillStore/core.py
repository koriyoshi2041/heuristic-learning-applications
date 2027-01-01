from pathlib import Path
import ctypes as ct,numpy as np,json,itertools
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
cfg=json.loads((here.parent/'FullAdder'/'recipe.json').read_text())
kernel=np.array(cfg['kernel'])
sim=ct.CDLL(str(here.parent/'FullAdder'/'sim.dylib')).run
D=np.ctypeslib.ndpointer(dtype='float64',flags='C_CONTIGUOUS')
sim.argtypes=[ct.c_int,ct.c_int,D,D,ct.c_int,ct.c_int,D,D,np.ctypeslib.ndpointer(dtype='int32'),ct.c_int]
sim.restype=ct.c_int
def roll(f,steps,cam=None):
 h,w=f.shape
 if cam is None:cam=np.array([h//2,w//2])
 cam=np.array(cam,dtype=float).reshape(-1,2);out=np.zeros((steps+1,len(cam)));ex=np.zeros(4,dtype='int32')
 rc=sim(w,h,f,kernel,steps+1,len(cam),cam,out,ex,1)
 return out,rc
def ring(r,s,a,mode=0,n=100):
 y,x=np.indices((n,n),dtype=float)-n//2;d=np.sqrt(y*y+x*x)
 if mode==0:f=(abs(d-r)<s)*float(a)
 else:
  f=a*np.exp(-.5*((d-r)/s)**2);f[f<1e-5]=0
 return f
def seed(f,off=(0,0),rot=0):
 C=np.array(f.shape)//2
 x,y,m=np.array(cfg['seeds'][0]).T
 d=np.stack([y+171,x+67]).astype(int)
 y,x=(np.linalg.matrix_power(np.array([[0,-1],[1,0]]),rot)@d+(C+np.array(off))[:,None])
 assert not f[y,x].any()
 f[y,x]=m
def loc(f):
 y,x=np.nonzero(f);p=np.stack([y,x],1)-np.array(f.shape)//2
 return np.average(p,0,weights=f[y,x]) if len(x) else np.zeros(2)
thresh=cfg['mass']*.6
