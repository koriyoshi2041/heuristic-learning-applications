"""Independent zero-padded FFT simulation using only NumPy. Grid coordinates are (row,column)."""
from pathlib import Path
import numpy as np,json,csv
from functools import lru_cache
root=Path(__file__).resolve().parent
spec=json.loads((root/'spec.json').read_text())
K=np.asarray(spec['kernel']).reshape(25,25)
F,P=map(lambda k:np.asarray(spec[k],int),('ones','partial'))
H=.15+.042*np.sqrt(1-2**(-.25));L=.3-H
M=12
def kernel(d):
    k=K*(1-d);k[M,M]=d
    return k
def matrix(k,q,r):
    z=q[:,None]-r[None]
    return k[tuple((np.clip(z,-M,M)+M).transpose(2,0,1))]
def ring(d):
    k=kernel(d);B=matrix(k,P,P); a=matrix(k,P,F).sum(1)
    al=(H-a[0])/B[0].sum()
    assert abs(B.sum(1)*al+a-H).max()<1e-14
    return B,al
def state(N,d):
    f=np.zeros((N,N));f[tuple((F+N//2).T)]=1.;f[tuple((P+N//2).T)]=ring(d)[1]
    return f
def fire(f,start,n=1,offset=(0,0)):
    y,x,v=np.asarray(spec['seed']).T
    q=np.array([y,x],int)+np.array(start)[:,None]; assert n in (1,4)
    for i in range(n):
        ix=tuple((q+len(f)//2+(np.array(offset)[:,None] if i==0 else 0)))
        assert not f[ix].any()
        f[ix]=v
        q=np.stack([-q[1],q[0]])
def measure(f,c=(0,0)):
    y,x=np.nonzero(f)
    return f[y,x][(y-len(f)//2-c[0])**2+(x-len(f)//2-c[1])**2<=400].sum()
@lru_cache(None)
def fftk(d,h,w):
    b=np.zeros((h,w));b[:25,:25]=kernel(d)
    return np.fft.rfft2(np.roll(b,(-M,-M),axis=(0,1)))
def advance(f,d,n):
    # Dynamic cropping with 12 blank cells on each side, so support cannot wrap.
    for _ in range(n):
        y,x=np.nonzero(f)
        if not len(y):break
        a,b=y.min()-M,x.min()-M
        h,w=map(int,((np.array([np.ptp(y),np.ptp(x)])+1+2*M+7)//8*8))
        assert min(a,b)>=0 and max(a+h,b+w)<=len(f)
        box=f[a:a+h,b:b+w]
        z=np.fft.irfft2(np.fft.rfft2(box)*fftk(d,h,w),s=(h,w))
        g=2*np.maximum(0,1-((z-.15)/.042)**2)**4-1
        box[:]=np.clip(box+.1*g,0,1)
def reading(f,d):
    g=f.copy();fire(g,(-60,-23)); advance(g,d,208)
    return tuple(map(float,[measure(g,(58,23)),measure(g),g.sum()]))
def trace():
    N=256;d=.01
    f=np.zeros((N,N));fire(f,(-28,-11),4);advance(f,d,300)
    t=state(N,d)
    print('write',f.sum(),np.max(abs(f-t)),reading(f,d),flush=True)
    print('empty',reading(np.zeros_like(f),d),flush=True)
    rows=[]
    for mode in ('clean','single','random','cloud','drop','erase'):
        a=f.copy();rand=np.random.default_rng(73041)
        if mode=='single':a[tuple(P[0]+N//2)]+=.05
        if mode=='random':a[tuple((P+N//2).T)]+=rand.uniform(-.03,.03,len(P))
        if mode=='cloud':a=np.clip(a+rand.uniform(-1.e-4,1.e-4,a.shape),0,1)
        if mode=='drop':a[tuple(P[0]+N//2)]=0.
        if mode=='erase':a[:]=0.
        last=0
        for n in [0,100,1000,3000,10000]:
            if mode=='cloud' and not last and n:a0=a.copy()
            if n>last:
                if mode=='cloud' and not last:
                    pad=np.zeros((N+64,N+64));pad[32:-32,32:-32]=a
                    advance(pad,d,1)
                    assert np.sum(pad)==np.sum(pad[32:-32,32:-32]) or abs(np.sum(pad)-np.sum(pad[32:-32,32:-32]))<1e-12
                    a=pad[32:-32,32:-32].copy();last+=1
                advance(a,d,n-last)
            last=n
            r=[mode,n,float(np.max(abs(a-t))),float(a.sum())]
            if n==10000:
                r+=list(reading(a,d));print(r,flush=True)
            rows.append(r)
    with (root/'hold.csv').open('w',newline='') as fp:
        w=csv.writer(fp);w.writerow(['mode','wait','max_error','mass','remote','local','total_read']);w.writerows(rows)
def sweeps():
    out=[]
    for d in (0,.008,.009,.00918,.00919,.0092,.0094,.0096,.0098,.010,.0102,.0103):
        N=128;B,al=ring(d);t=state(N,d)
        x=H-.15;sl=-16*x/(.042**2)*(1-(x/.042)**2)**3
        ev,v=np.linalg.eigh(np.eye(8)+.1*sl*B)
        a=t.copy();a[tuple((P+N//2).T)]+=1e-5*v[:,-1]
        advance(a,d,100);p=np.linalg.norm(a-t)/1e-5
        out.append([d,al,ev[-1],ev[-1]**100,p])
    with (root/'sweep.csv').open('w',newline='')as fp:
        w=csv.writer(fp);w.writerow(['d','alpha','gain','predicted_100','actual_100']);w.writerows(out)
if __name__=='__main__':
    sweeps();trace()
