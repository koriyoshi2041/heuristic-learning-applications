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

from itertools import groupby
d=rows('scores.csv')
assert len(set(r['row'] for r in d))==len(d)==5370
for k,goal in [('raw_stack',.9378588862),('together',.9414406658)]:
    ranked=sorted(d,key=lambda r:float(r[k]),reverse=True)
    pos=total=weighted=0
    for _,g in groupby(ranked,key=lambda r:float(r[k])):
        labels=[int(r['label']) for r in g]
        total+=len(labels)
        pos+=sum(labels)
        weighted+=sum(labels)*pos/total
    close(weighted/pos,goal)
    assert sum(int(r['label']) for r in ranked[:268])==265
    print(k,weighted/pos)
