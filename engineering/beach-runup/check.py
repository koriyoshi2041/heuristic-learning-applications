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

"""Recompute headline comparisons offline, using only the Python standard library."""
from pathlib import Path
import csv,math,statistics
base=Path(__file__).resolve().parent
def read(f):
 with (base/f).open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
def check(k,v,b,tol=.00055):
 print(k,round(v,5))
 assert abs(v-b)<tol,(k,v,b)
avg=statistics.mean
for name,v in [('Stockdon2006_m',.4149),('per_m',.3736)]:
 check(name,avg(float(i[name]) for i in read('Runup/site.csv')),v)
