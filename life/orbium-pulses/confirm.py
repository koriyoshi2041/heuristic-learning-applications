from memory import *
import csv
P=[(0,0,1.4,-.2),(0,0,1.4,.2),(0,0,1.4,0.)]
def confirm(starts,grid_noise=0,initial_seed=404):
    rng=np.random.default_rng(initial_seed)
    a=begin(); pos=0; responses=[]; packets=[]
    for t in starts:
        a,_=roll(a,int(t)-pos); pos=int(t)
        b=pulse(a,P)
        if grid_noise:
            r=rng.normal(0,grid_noise,size=(1,N,N))
            b=np.where(b>1e-6,np.clip(b+r,0,1),b)
        packets.append(b)
        if len(packets)==6 or t==starts[-1]:
            _,h=roll(np.concatenate(packets),400)
            responses.append(h.reshape(len(h),len(packets),3,5))
            packets=[]
    return np.concatenate(responses,axis=1)
def rgscore(h,t):
    return h[t:t+28,...,3].ptp(0) if hasattr(h,'ptp') else np.ptp(h[t:t+28,...,3],axis=0)
def metrics(h,t):
    score=rgscore(h,t)
    # threshold fixed from training trajectory only
    valid=((h[:t+28,...,2]>20)&(h[:t+28,...,2]<120)).all(0)
    mask=(score>.075)
    pred=(mask==[True,False,False])&valid
    v=(h[t+27,...,:2]-h[t,...,:2])/27
    heading=np.degrees(np.arctan2(v[...,0],v[...,1]))
    d=abs(heading[:,:2]-heading[:,2:])
    return dict(wait=t,minus_ok=pred[:,0].sum(),plus_ok=pred[:,1].sum(),no_stim_ok=pred[:,2].sum(),
                both_ok=pred[:,:2].all(1).sum(),accuracy=pred[:,:2].mean(),alive=valid[:,:2].sum(),
                median_heading_error=np.median(d),p95_heading_error=np.quantile(d,.95),median_minus=np.median(score[:,0]),
                median_plus=np.median(score[:,1]),median_nostim=np.median(score[:,2]))
def report(h,suffix):
    rows=[metrics(h,t) for t in (0,12,20,32,44,56,68,80,96,128,192,256,320,368)]
    with open(ROOT/f'readout{suffix}.csv','w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]))
        wr.writeheader();wr.writerows(rows)
    for row in rows:
        print(*[round(x,4) for x in row.values()],flush=True)
if __name__=='__main__':
    starts=np.sort(np.random.default_rng(100).choice(np.arange(241,1801),72,replace=False))
    for noise,suffix in [(0.,''),(.005,'_noise')]:
        h=confirm(starts,noise)
        np.savez_compressed(ROOT/f'confirm{suffix}.npz',starts=starts,h=h,pars=P,noise=noise)
        report(h,suffix)
