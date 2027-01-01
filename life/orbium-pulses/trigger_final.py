from trigger import *
def run():
    rng=np.random.default_rng(2124)
    ts=np.sort(rng.choice(np.arange(6801,8301),64,replace=False))
    delays=rng.integers(22,27,size=len(ts))
    rows=[]
    # Use same starts, same perturbations, same noise across delay controls.
    for label,waits in [('fixed',np.full(len(ts),24)),('random',delays),('late',delays+120)]:
        obs,z,v=trials(ts,waits,[(0,0,1.4,-.28)],noise=.005,grid_seed=779)
        alive,dead=outcome(obs)
        angles=np.degrees(np.arctan2(v[...,0],v[...,1]))
        print(label,alive.sum(0).ravel(),dead.sum(0).ravel(),np.median(np.abs(angles[:,:2]-angles[:,2:])),flush=True)
        for i,t in enumerate(ts):
            for k,sig in enumerate(['minus','plus','blank']):
                rows.append(dict(start=t,condition=label,wait=waits[i],first=sig,
                  alive=int(alive[i,k,0]),dead=int(dead[i,k,0]),prior_mass=z[i,k,0],
                  prior_rg=z[i,k,1],prior_angle=angles[i,k],prior_speed=np.linalg.norm(v[i,k]),
                  mass100=obs[-1,i,k,0,2],dist32=np.linalg.norm(obs[-1,i,k,0,:2]-obs[-33,i,k,0,:2])))
    with open(ROOT/'trigger_final.csv','w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
if __name__=='__main__': run()
