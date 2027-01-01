"""Independent double-precision FFT verification of two.json in the unbounded plane.

Run ../.venv/bin/python fft-check.py. Only recipe.json and two.json are inputs.
Each case is simulated independently. At each step the array is zero-padded
by the full radius of the discrete kernel, preventing circular wraparound.
"""
from pathlib import Path
from functools import lru_cache
from itertools import product
import hashlib, json, platform
import numpy as np
import scipy
from scipy.fft import rfft2, irfft2
root = Path(__file__).resolve().parent
raw = {name:(root/name).read_bytes() for name in ("recipe.json","two.json")}
recipe, boards = [json.loads(x) for x in raw.values()]
kernel = np.asarray(recipe["kernel"], dtype=np.float64).reshape(25,25)
threshold = 0.6 * recipe["mass"]
first, last = 266, 340
window = list(range(287,319))
steps = np.arange(first,last+1)
assert sorted(map(int,boards)) == list(range(16))
assert np.isclose(kernel.sum(),1.0) and np.all(kernel >= 0)
@lru_cache(None)
def spectrum(h,w):
    k = np.zeros((h,w))
    k[:25,:25] = kernel
    return rfft2(np.roll(k,(-12,-12),axis=(0,1)))
def launch(a,b,p):
    x,y,v = [],[],[]
    for j,dx,dy in ((0,0,a),(2,p['dx']+b,p['dy'])):
        for x0,y0,density in recipe['seeds'][j]:
            x.append(x0+dx);y.append(y0+dy);v.append(density)
    assert len(set(zip(x,y))) == len(v)
    return np.array(x,dtype=int),np.array(y,dtype=int),np.array(v,dtype=np.float64)
def run(a,b,p):
    x,y,v=launch(a,b,p)
    values=np.zeros(len(steps))
    for clock in range(1,last+1):
        if not len(x):break
        if clock>=first:values[clock-first]=v[x*x+y*y<=400].sum()
        if clock==last:break
        x0,y0=x.min()-12,y.min()-12
        h,w=(int(((z+24+15)//16)*16) for z in (np.ptp(y)+1,np.ptp(x)+1))
        field=np.zeros((h,w))
        field[y-y0,x-x0]=v
        u=irfft2(rfft2(field)*spectrum(h,w),s=(h,w))
        response=1-np.square((u-.15)/.042)
        np.maximum(response,0,out=response)
        np.square(response,out=response)
        np.square(response,out=response)
        field+=.2*response-.1
        np.clip(field,0.,1.,out=field)
        row,col=np.nonzero(field)
        v=field[row,col]
        x,y=col+x0,row+y0
    return values
def span(valid):
    i=302-first
    if not valid[i]:return None
    j=i
    while i>0 and valid[i-1]:i-=1
    while j+1<len(steps) and valid[j+1]:j+=1
    return [int(steps[i]),int(steps[j])]
def main():
    details={}
    for tv in range(16):
        o=boards[str(tv)]
        m=np.array([run(a,b,o) for a,b in product([0,1],repeat=2)])
        expected=np.array([(tv>>i)&1 for i in range(4)])
        actual=m>=threshold
        valid=actual==expected[:,None]
        detail=dict(expected=expected.tolist(),mass_302=m[:,302-first].tolist(),actual_302=actual[:,302-first].astype(int).tolist(),
            errors_302=np.abs(m[:,302-first]-o['mass']).tolist(),
            window_from_two=o['window'],measured_window_around_302=span(valid.all(axis=0)),
            mass_by_input=m.tolist())
        details[str(tv)]=detail
        print(tv,detail['actual_302'],detail['measured_window_around_302'],max(detail['errors_302']),flush=True)
    mass=np.array([d['mass_by_input'] for d in details.values()])
    expected=np.array([d['expected'] for d in details.values()])
    valid=(mass>=threshold)==expected[:,:,None]
    signed=(mass-threshold)*(2*expected[:,:,None]-1)
    summary=dict(implementation='Independent SciPy float64 zero-padded FFT per input; no translation reuse',
        python=platform.python_version(),scipy=scipy.__version__,numpy=np.__version__,sha256={n:hashlib.sha256(d).hexdigest() for n,d in raw.items()},
        clock_origin=1,threshold=threshold,radius=20,stored_steps_inclusive=[first,last],input_order=['00','01','10','11'],
        pass_at_302=int(valid[:,:,302-first].sum()),cases_at_302=64,
        max_absolute_mass_error_at_302=max(max(d['errors_302']) for d in details.values()),
        min_signed_margin_302=float(signed[:,:,302-first].min()),
        checked_window=[287,318],passed_cases_in_window=int(valid[:,:,287-first:319-first].sum()),cases_in_window=64*32,
        min_signed_margin_in_window=float(signed[:,:,287-first:319-first].min()),
        common_interval_around_302=span(valid.all(axis=(0,1))),
        failed_cases_in_window=[[int(i),format(j,'02b'),int(steps[k])] for i,j,k in np.argwhere(~valid) if 287<=steps[k]<=318],
        details=details)
    (root/'fft-check.json').write_text(json.dumps(summary,indent=1)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='details'}),flush=True)
if __name__=='__main__':main()
