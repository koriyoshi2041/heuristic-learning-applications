from fixed import *
N=296;O=np.array([N//2]*2);P=O+[58,23]
def register(mode,initial,write,wait,probe=True):
 core.sim=exact if mode=='consistent' else standard
 f=np.zeros((N,N))
 if initial:f=ring(4,1.5,.65,0,N);roll(f,160)
 if write:
  burst=impact(0,N,58,4)
  assert not (f*burst).any();f+=burst
 out,rc=roll(f,240);assert not rc
 early=f.sum();e=loc(f);out,rc=roll(f,wait);assert not rc
 record=dict(mode=mode,initial=initial,write=write,wait=wait,early=float(early),com=e.tolist(),mem=float(f.sum()),hold=[float(out.min()),float(out.max())],probe=probe)
 if probe:seed(f,(-60,-23))
 out,rc=roll(f,208,[O,P]);assert not rc
 record.update(local=float(out[-1,0]),remote=float(out[-1,1]),all=float(f.sum()))
 return record
if __name__=='__main__':
 qs=[('standard',0,0,0),('standard',0,1,0),('standard',0,1,100),('standard',0,1,200),('standard',0,1,400),('consistent',0,0,0),('consistent',0,1,10000),('consistent',0,1,100,False)]
 with open('register.jsonl','w') as fp:
  for q in qs:
   r=register(*q);print(json.dumps(r),file=fp,flush=True)
