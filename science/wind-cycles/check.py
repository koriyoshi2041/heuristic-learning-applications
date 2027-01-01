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

for filename,n,values in [('2020',732,[4.234055,4.220987,4.221259]),('2022',727,[4.107158,4.093733,4.093473]),('new',730,[4.130352,4.117935,4.117410])]:
    d=rows(filename+'.csv')
    assert len(d)==len(set(r['issue_utc'] for r in d))==n
    if filename=='new':
        assert all(r['issue_utc'][-2:] in ('06','18') for r in d)
    for k,t in zip(['latest','fixed','latitude'],values):
        v=sqrt(mean(float(r[k]) for r in d))
        close(v,t)
        print(filename,k,v)
