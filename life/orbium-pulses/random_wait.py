from confirm import *
def test():
    rng=np.random.default_rng(1212027)
    # A later interval on the same free glide, distinct from pilot and from secondary-pulse trials.
    starts=np.sort(rng.choice(np.arange(3001,4301),72,replace=False))
    waits=rng.integers(32,57,size=len(starts))
    h=confirm(starts,grid_noise=.005,initial_seed=984)
    rows=[]
    for j,(t,w) in enumerate(zip(starts,waits)):
        for mode,dt in (('early',w),('late',w+96)):
            sub=h[dt:dt+28,j]
            osc=np.ptp(sub[:,:,3],axis=0)
            angles=np.degrees(np.arctan2(*(sub[-1,:,:2]-sub[0,:,:2]).T))
            speed=np.linalg.norm(sub[-1,:,:2]-sub[0,:,:2],axis=1)/27
            for k,label in enumerate(('minus','plus','blank')):
                pred='minus' if osc[k]>.075 else 'plus'
                rows.append(dict(start=t,window=mode,wait=dt,stimulus=label,amplitude=osc[k],decision=pred,
                    abs_angle_error=abs(angles[k]-angles[2]),speed=speed[k],mass=round(sub[:,k,2].mean(),6)))
    with open(ROOT/'random_wait.csv','w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
    for mode in ('early','late'):
        r=[x for x in rows if x['window']==mode and x['stimulus']!='blank']
        print(mode,len(r),sum(x['stimulus']==x['decision'] for x in r),sum(x['decision']=='minus' for x in rows if x['window']==mode and x['stimulus']=='blank'),np.median([x['abs_angle_error'] for x in r]),np.percentile([x['abs_angle_error'] for x in r],95),min(x['speed'] for x in r),max(x['speed'] for x in r))
if __name__=='__main__': test()
