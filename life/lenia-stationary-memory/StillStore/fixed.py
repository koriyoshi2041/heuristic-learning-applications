from core import *
import core
standard=core.sim
exact=ct.CDLL(str(here/'consistent.dylib')).run
exact.argtypes=standard.argtypes;exact.restype=ct.c_int
core.sim=exact
def impact(off,n=208,travel=57,num=4):
 f=np.zeros((n,n));p=np.array([-travel,-round(travel*.39)+off])
 for i in range(0,4,4//num):
  seed(f,np.linalg.matrix_power(np.array([[0,-1],[1,0]]),i)@p,i)
 return f
if __name__=='__main__':
 print('Kernel',np.max(abs(kernel.reshape(25,25)-np.rot90(kernel.reshape(25,25)))))
 f=ring(4,1.5,.65,0)
 t=0
 for i in [125,250,500,2000,10000]:
  old=f.copy();out,rc=roll(f,i-t);t=i
  print(t,rc,f.sum(),loc(f),out.min(),out.max(),np.max(abs(f-old)),flush=True)
