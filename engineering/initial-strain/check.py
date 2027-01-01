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
for name,t in [('0_ultimate_size',18.92),('0_ultimate_size_strain',7.18),('effective_ultimate_free_constant',10.09)]:
 check(name,avg(abs(float(a[name])/float(a['ultimate'])-1)*100 for a in read('Concrete/external.csv')),t,.006)
