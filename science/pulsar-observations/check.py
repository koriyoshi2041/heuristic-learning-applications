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

d=rows('confirmed-rows.csv')
assert len(d)==len({x['row'] for x in d})==17898
assert len({x['fold'] for x in d})==5
for k,ref in [('raw8',.8880407),('raw30',.92083597),('phys30',.92598425),('joint_ref',.93165354)]:
    guesses=[r for r in d if float(r[k])>=0]
    t=sum(int(r['label']) for r in guesses)
    count=sum(int(r['label']) for r in d)
    f=2*t/(len(guesses)+count)
    print(k,f)
    close(f,ref)
