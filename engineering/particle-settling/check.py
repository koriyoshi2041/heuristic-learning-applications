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

import math
v=rows('particle/pred.csv')
materials=set(i['material'] for i in v)
assert len(materials)==4
for k,t in [('BB_scale',.3681182),('BB_skew',.3509474),('BB_nested',.37058)]:
    score=mean(mean(abs(math.log(float(x[k])/float(x['speed_mm_s']))) for x in v if x['material']==m) for m in materials)
    print(k,score)
    close(score,t,.00001)
