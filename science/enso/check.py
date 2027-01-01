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

from statistics import correlation
from collections import defaultdict
groups=defaultdict(list)
for r in rows("predictions.csv"):
    if 2002<=int(r["year"])<=2017:
        groups[r["start_month"],r["lead"]].append(r)
assert len(groups)==192 and all(len(g)==16 for g in groups.values())
for k,ref in [('CNN',0.3906),('rule',0.4067),('season_ridge',0.4093)]:
    v=mean(correlation([float(r[k]) for r in g],[float(r["GODAS"]) for r in g]) for g in groups.values())
    close(v,ref,0.00005)
    print(k,v)
