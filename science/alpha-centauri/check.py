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

d=rows('recovery.csv')
checks=0
for r in rows('results/holdout.csv'):
    k=r['method']
    if k not in ('local','D12','GP') or r['world'] not in ('dev','move','fast'): continue
    sub=[x for x in d if x['method']==k and x['world']==r['world']]
    assert len(sub)==2048
    v=mean(float(x['score'])>float(r['threshold']) and int(x['matched'])==1 for x in sub)
    close(v,float(r['recovered']))
    if r['world']=='dev': close(v,{'local':.615234375,'D12':.3916015625,'GP':.67138671875}[k])
    checks+=1
    print(r['world'],k,v)
assert checks==9
