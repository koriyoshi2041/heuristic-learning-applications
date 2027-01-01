"""Independent double-precision implementation for Orbium pulse experiments."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
from itertools import product
import numpy as np
from scipy.fft import rfft2, irfft2

ROOT = Path(__file__).resolve().parent
data = np.load(ROOT/'orbium_seeds.npz')
N = 64
x = np.arange(N)-N//2
Y,X=np.meshgrid(x,x,indexing='ij')
r=np.minimum(np.hypot(Y,X)/float(data['R']),1)
k=(4*r*(1-r))**4
K=rfft2(np.fft.ifftshift(k/k.sum()))
def step(a,kind='lores'):
    u=irfft2(rfft2(a,workers=1)*K,workers=1)
    q=np.maximum(0,1-((u-float(data[kind+'_mu']))/(3*float(data[kind+'_sigma'])))**2)
    return np.clip(a+float(data['dt'])*(2*(q*q)**2-1),0,1)

def begin(kind='lores'):
    a=np.zeros((1,N,N))
    s=data[kind]
    z=(N-s.shape[0])//2
    a[0,z:z+s.shape[0],z:z+s.shape[1]]=s
    return a
def feature(a):
    m=a.sum((1,2))
    ax=(a.sum(1)@x)/np.maximum(1e-9,m)
    ay=(a.sum(2)@x)/np.maximum(1e-9,m)
    rg=np.sqrt(np.maximum(0, (a.sum(1)@(x*x)+a.sum(2)@(x*x))/np.maximum(1e-9,m)-ax**2-ay**2))
    return np.stack([ay,ax,m,rg,(a*a).sum((1,2))],axis=1)
def roll(a,t,kind='lores'):
    rows=[]
    offset=np.zeros((len(a),2))
    for i in range(t+1):
        row=feature(a)
        local=row[:,:2].copy()
        row[:,:2]+=offset
        rows.append(row)
        if i%16==0:
            for j,(y,x0) in enumerate(local):
                if max(abs(y),abs(x0))>4:
                    dy,dx=int(round(y)),int(round(x0))
                    a[j]=np.roll(a[j],(-dy,-dx),(0,1))
                    offset[j]+=[dy,dx]
        if i<t: a=step(a,kind)
    return a,np.asarray(rows)
def pulse(a,pars):
    cy,cx=feature(a)[0,:2]
    return np.stack([np.clip(a[0]+amp*np.exp(-((Y-cy-dy)**2+(X-cx-dx)**2)/(2*w**2)),0,1)
        for dy,dx,w,amp in pars])
def pulse_set():
    return [(0,0,1.,0.)]+list(product(range(-8,9,4),range(-8,9,4),[1.4,2.2],[-.20,.20]))
if __name__=='__main__':
    for kind in ['lores','hires']:
        a,track=roll(begin(kind),160,kind)
        print(kind,track[::20,0],flush=True)
        pars=pulse_set()
        facts=[]
        for i in range(0,len(pars),12):
            _,hist=roll(pulse(a,pars[i:i+12]),400,kind)
            facts.append(hist)
        np.savez_compressed(ROOT/(kind+'_pilot.npz'),history=np.concatenate(facts,axis=1),pars=pars)
