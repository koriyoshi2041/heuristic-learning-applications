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

d = rows('errors.csv')
ocean=[r for r in rows('ocean.csv') if int(r['main_holdout'])]
assert len(d)==727 and len(ocean)==306
for k,z in [('baseline_mid_ocean',5.957614),('primary_mid_ocean',5.957720)]:
    close(sqrt(mean(float(r[k]) for r in ocean)),z)
for k, ref in [('old_all',4.169933),('forecast_all',4.161871),('FGN_all',4.107158)]:
    v=sqrt(mean(float(r[k]) for r in d))
    close(v,ref)
    print(k,v)
for m in range(1,13):
    month=[r for r in d if int(r['issued_utc'][5:7])==m]
    assert mean(float(r['forecast_all'])-float(r['old_all']) for r in month)<0
