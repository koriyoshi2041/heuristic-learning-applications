"""Read out the previous pulse by applying an identical second pulse."""
from confirm import *
def trials(starts,delays,stimuli,noise=0,grid_seed=119):
    rng=np.random.default_rng(grid_seed)
    a=begin(); pos=0; chunks=[]; blank=[]; vcontrol=[]
    for t,d in zip(starts,delays):
        a,_=roll(a,int(t)-pos); pos=int(t)
        b=pulse(a,P)
        if noise:
            r=rng.normal(0,noise,size=(1,N,N))
            b=np.where(b>1e-6,np.clip(b+r,0,1),b)
        c,h=roll(b,int(d))
        vcontrol.append((h[-1,:,:2]-h[-17,:,:2])/16)
        blank.append(h[-1,:,2:])
        # The read pulse is identical in local coordinates. Each pattern is centered separately.
        chunks.append(np.stack([pulse(e[None],stimuli) for e in c]))
    arr=np.stack(chunks)
    arr=arr.reshape(-1,N,N)
    tracks=[]
    for j in range(0,len(arr),12):
        _,his=roll(arr[j:j+12],100)
        tracks.append(his)
    obs=np.concatenate(tracks,axis=1).reshape(101,len(starts),3,len(stimuli),5)
    return obs, np.stack(blank), np.stack(vcontrol)
def outcome(obs):
    mass=obs[-1,:,:,:,2]
    dist=np.linalg.norm(obs[-1,:,:,:,:2]-obs[-33,:,:,:,:2],axis=-1)
    return (mass>40)&(mass<110)&(dist>10),mass<1e-8
def pilot():
    stimuli=[(0,0,w,s*absamp) for w,absamp,s in product([1.4,2.0,2.6,3.2],[.08,.13,.18,.23,.28,.33,.38,.43,.48],[-1,1])]
    starts=np.array([1951,1997,2106,2138,2219,2276,2341,2468])
    delays=np.array([32,36,40,44,48,52,56,60])
    obs,z,v=trials(starts,delays,stimuli)
    alive,dead=outcome(obs)
    np.savez_compressed(ROOT/'trigger_pilot.npz',stimuli=stimuli,starts=starts,delays=delays,alive=alive,dead=dead,blank=z,v=v)
    for j in np.argsort(-np.abs(alive[:,0].astype(int).sum(0)-alive[:,1].sum(0)))[:15]:
        print(j,stimuli[j],alive[:,:,j].sum(0),dead[:,:,j].sum(0))
if __name__=='__main__': pilot()
