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

"""Rebuild headline comparisons from the saved predictions and raw group summaries."""
from pathlib import Path
import csv,statistics,math,gzip,io,os
from collections import defaultdict
os.chdir(Path(__file__).resolve().parent)
def read(name):
 fn=gzip.open if name.endswith('.gz') else open
 with fn(name,'rt',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def check(value,expected,tol=.0006):
 assert abs(value-expected)<tol,(value,expected)
mean=statistics.mean
s=read('location/modes.csv')
def gap(col):return sum(float(i[col])*(1 if i['series']=='G' else -1)/4 for i in s)
check(gap('Vu')-gap('transformed'),94.951)
w=[float(i['gap']) for i in read('location/repeats.csv')]
check(min(w),19.451);check(max(w),170.451)
r=read('location/geometry.csv')
assert all((float(i['L'])<=float(i['dp']))==(i['mode']=='SC') for i in r)

for k,goal in [('Vcr',105.625),('gate',23.625)]:
 assert len(r)==8
 check(mean(abs(float(i[k])-float(i['Vu'])) for i in r),goal)
