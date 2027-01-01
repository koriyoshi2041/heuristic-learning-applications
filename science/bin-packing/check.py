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

from collections import defaultdict
d=defaultdict(dict)
for r in rows('bins.csv'):
    d[r['group'],r['instance']][r['method']]=int(r['bins'])
assign=rows('placements.csv')
assert len(assign)==160
for r in assign:
    seq=list(map(int,r['placements'].split()))
    assert len(seq)==dict(OR1=120,OR2=250,OR3=500,OR4=1000)[r['group']]
    assert len(set(seq))==d[r['group'],r['instance']][r['method']]
for k,goal in [('OR1',(1033,1035,2,14)),('OR2',(2116,2117,2,14)),('OR3',(4149,4139,11,6)),('OR4',(8209,8172,18,2)),('U1000',(41086,40949,81,17))]:
    v=[(a['Fun'],a['Local']) for (g,n),a in d.items() if g==k]
    assert len(v)==(100 if k=='U1000' else 20)
    z=(sum(a for a,b in v),sum(b for a,b in v),sum(b<a for a,b in v),sum(a==b for a,b in v))
    print(k,z)
    assert z==goal
