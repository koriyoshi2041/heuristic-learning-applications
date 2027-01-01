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

v=[r for r in rows('sand/predictions.csv') if r['set']=='sand']
assert len(v)==362 and len(set(r['r_k'] for r in v))==6
for key,value in [('colebrook',9.1117654),('cheng',1.4242883),('shear',1.3586566)]:
    score=100*mean(abs(float(r[key])/float(r['f'])-1) for r in v)
    close(score,value,1e-5)
    print(key,score)
