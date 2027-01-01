"""Exploratory search for other ring geometries. Only stability, no claim of write/read."""
import numpy as np,itertools as it,csv
from pathlib import Path
from replicate import K,H,L
def screen(R,shift):
    ix=np.arange(shift,1.55*R+1)
    obs=np.array([(y,x) for y in ix for x in ix if y>=x and y*y+x*x<(1.55*R)**2])
    candidates=np.unique((obs**2).sum(1)); candidates=candidates[(candidates>=.17**2*R**2)&(candidates<.50**2*R**2)]
    s=np.arange(-R,R+1)/R;y,x=np.meshgrid(s,s);r=np.hypot(y,x);t=(4*r*np.maximum(1-r,0))**4
    norm=t.sum()
    def kmat(a,b):
        r=np.linalg.norm(a[:,None]-b[None,:],axis=-1)/R
        return (4*r*np.maximum(1-r,0))**4/norm
    if R==13:assert np.max(abs(t[1:-1,1:-1]/norm-K))<1e-15
    def take(n):
        x=np.arange(-R+shift,R+.1,1);y,x=np.meshgrid(x,x)
        return np.stack([y[y*y+x*x==n],x[y*y+x*x==n]],1)
    y2=(obs**2).sum(1)
    orbs={n:take(n)for n in candidates}
    power={n:kmat(obs,orbs[n]).sum(1)for n in candidates}
    for i,n in enumerate(candidates):
        S=orbs[n]
        if len(S)>8:continue
        B=kmat(S,S);lam=np.linalg.eigvalsh(B)
        dc=-lam[0]/(1-lam[0]);v=power[n];a=np.zeros_like(v)
        if dc<1.e-6:continue
        for m in candidates[i+1:]:
            a=a+power[m];inside=(y2>n)&(y2<=m);outside=(y2!=n)&~inside
            b=v[y2==n][0];u=a[y2==n][0]
            if u>H:break
            if u+b<H:continue
            def check(d):
                alpha=(H-(1-d)*u)/((1-d)*b+d)
                if not 0<alpha<1:return -1
                q=(1-d)*(a+alpha*v)+d*inside
                return min((H-q[inside]).min(),(q[inside]-L).min(),np.maximum(L-q[outside],q[outside]-H).min())
            if check(0)<=0 or check(dc)<=0:continue
            delta=dc*1.05
            if check(delta)<1e-6:continue
            out=[R,shift,n,m,len(S),sum(len(orbs[u])for u in candidates if n<u<=m),dc,delta,check(delta)]
            yield out
def verify(row):
    R,c,n,m,count,full,dc,d1,_=row
    x=np.arange(-2*R,2*R)+c;y,x=np.meshgrid(x,x);rr=y*y+x*x
    p=rr==n;one=(rr>n)&(rr<=m);f=one.astype(float)
    Y,X=np.meshgrid(np.arange(-2*R,2*R),np.arange(-2*R,2*R))
    q=np.hypot(Y,X)/R;g=np.fft.ifftshift((4*q*np.maximum(1-q,0))**4);g/=g.sum()
    assert p.sum()==count and one.sum()==full
    meas=[]
    for d in [dc*.95,d1]:
        z=g*(1-d);z[0,0]+=d;kf=np.fft.rfft2(z)
        def k(a):return np.fft.irfft2(kf*np.fft.rfft2(a),s=z.shape)
        B=z[tuple((np.argwhere(p)[:,None]-np.argwhere(p)[None]).transpose(2,0,1))]
        val=(H-k(f)[p][0])/B.sum(1)[0]
        T=f+p*val
        def step(x):
            return np.clip(x+.1*(2*np.maximum(0,1-((k(x)-.15)/.042)**2)**4-1),0,1)
        assert abs(T-step(T)).max()<1e-10
        eig,v=np.linalg.eigh(B);a=T.copy();a[p]+=1e-5*v[:,0]
        for i in range(100):a=step(a)
        ratio=np.linalg.norm(a-T)/1e-5
        meas+=[(1-.1*90.35208478127*eig[0])**100,ratio]
    assert meas[1]>1>meas[3]
    return meas
if __name__=='__main__':
    found=[]
    for R,c in it.product(range(7,27),[0,.5]):
        for row in screen(R,c):
            row.extend(verify(row));found.append(row);print(row,flush=True)
    with Path(__file__).with_name('other_rings.csv').open('w',newline='') as fp:
        w=csv.writer(fp);w.writerow('R offset inner_sq outer_sq partial full d_crit d_used margin predicted_low measured_low predicted_high measured_high'.split());w.writerows(found)
