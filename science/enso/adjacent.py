from archive import *
def same_start(x,l,radius,decay=0.,direction=0):
 # x[target,lead-1]. U = target-lead is invariant along each diagonal.
 t=np.arange(len(x));total=np.zeros(len(x));den=np.zeros(len(x))
 for delta in range(-radius,radius+1):
  if direction*delta<0:continue
  if not 1<=l+delta<=23:continue
  ok=(t+delta>=0)&(t+delta<len(t))
  wt=np.exp(-decay*abs(delta));total[ok]+=wt*x[t[ok]+delta,l+delta-1];den[ok]+=wt
 return (total/den).reshape(-1,12)
def dev():
 p,r,w,y=load();x=p.reshape(-1,23)
 for l in [3,6,9,12,15,18,20]:
  print('lead',l)
  for d in [0,-1,1]:
   for n in [0,1,2,3,5]:
    f=same_start(x,l,n,0,d)
    print('%d:%d=%.3f'%(d,n,skill(f[:16],y[:16]).mean()),end=' ')
   print()
if __name__=='__main__':dev()
