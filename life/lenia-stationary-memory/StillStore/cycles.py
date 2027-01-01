from fixed import *
def cycles(mode,wait,sequence):
 core.sim=exact if mode=='consistent' else standard
 n=1040 if '0' in sequence else 280
 f=np.zeros((n,n));O=np.array([n//2]*2);P=O+[58,23]
 for j,bit in enumerate(sequence):
  if int(bit):
   w=impact(0,n,58,4);assert not (w*f).any();f+=w
  out,rc=roll(f,240+wait,[O,P]);assert not rc
  seed(f,(-60,-23));read,rc=roll(f,208,[O,P]);assert not rc
  result=dict(mode=mode,index=j,wait=wait,write=int(bit),memory=float(out[-1,0]),read=float(read[-1,1]),local=float(read[-1,0]),total=float(f.sum()))
  print(json.dumps(result),flush=True)
  if bit=='0':roll(f,80)
if __name__=='__main__':
 cycles('consistent',100,'101')
 cycles('standard',100,'101')
 cycles('consistent',1000,'111')
