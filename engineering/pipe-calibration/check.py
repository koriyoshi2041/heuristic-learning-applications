"""Offline verification using the recorded evaluation units."""
from pathlib import Path
from math import isclose, sqrt
from statistics import mean
import csv

def rows(filename):
    with (Path(__file__).resolve().parent / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def close(x, ref, tol=0.000001):
    if not isclose(x, ref, rel_tol=0, abs_tol=tol):
        raise ValueError((x, ref))

"""Recompute the transfer scores independently using only scalar functions and CSV files."""
import csv,math,statistics,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def pipe(re,q):
    a=1/(1+(re/2720)**9)
    b=1/(1+(re/(320*q))**2)
    cheng=(re/64)**(-a)*(1.8*math.log10(re/6.8))**(-2*(1-a)*b)*(2*math.log10(7.4*q))**(-2*(1-a)*(1-b))
    lo,hi=1,100
    for _ in range(80):
        mid=(lo+hi)/2
        if mid+2*math.log10(1/(7.4*q)+2.51*mid/re)>0: hi=mid
        else:lo=mid
    return cheng,1/mid**2
with open('sand/princeton.csv') as f: rows=list(csv.DictReader(f))
for name,q,n,score in [('Honed',8716,26,.51353),('Commercial',8065,17,.74506)]:
    s=sorted(set((10**float(row['log_Re']),10**(float(row['target'])-2)) for row in rows if row['surface']==name))
    assert len(s)==n
    pred=[pipe(re,q) for re,_ in s]
    gap=[abs(math.log(c/a)) for a,c in pred]
    idx=gap.index(max(gap))
    w=math.log(s[idx][1]/pred[idx][0])/gap[idx]
    errors=[abs(a**(1-w)*c**w/pair[1]-1) for j,(pair,(a,c)) in enumerate(zip(s,pred)) if j!=idx]
    pct=100*statistics.mean(errors)
    assert abs(pct-score)<1e-5
    print(name,n,idx,w,pct)
