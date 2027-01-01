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

from math import hypot
d=rows('results/o3.csv')
seen=[]
for rule,goal in [('network',52),('cap',58)]:
    threshold=float(next(r['threshold'] for r in rows('results/summary.csv') if r['bank']=='joint' and r['rule']==rule))
    v=[r for r in d if r['bank']=='joint' and r['rule']==rule]
    seen.append({r['event'] for r in v})
    assert len(v)==len(seen[-1])==70
    count=0
    for r in v:
        h,l=float(r['H']),float(r['L'])
        z=hypot(h,l) if rule=='network' else hypot(min(h,2*l),min(l,2*h))
        close(z,float(r['score']),.00001)
        err=abs(float(r['t'])-float(r['true']))
        count+=int(z>threshold and min(err,32-err)<=.1)
    print(rule,count)
    assert count==goal
assert seen[0]==seen[1]
