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

p=[x for x in rows("results/params.csv") if x['method']=='rule']
assert len(p)==2
for r in p:
    n,period={'51Peg':(37,4.22897),'Proxima':(160,11.18468)}[r['star']]
    assert int(r['n'])==n
    close(float(r['period']),period,5e-6)
    print(r['star'],r['period'])
fixed={r['JD']:float(r['v'])-float(r['prediction']) for r in rows('results/predictions.csv') if r['method']=='rule' and r['set']=='ELODIE'}
new={r['JD']:float(r['obs'])-float(r['pred']) for r in rows('results/online.csv') if r['method']=='rule'}
assert set(fixed)==set(new) and len(fixed)==116
for d,v in [(fixed,39.41),(new,12.76)]:
    score=sqrt(mean(e**2 for e in d.values()))
    close(score,v,.005)
    print(score)
