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
r=read('Rivers/audit.csv')
for name,t in [('simple',1.202),('R75',1.445),('R75-scale',1.262),('GB4',1.212)]:
 groups={}
 for i in r:groups.setdefault(i['group'],{}).setdefault(i['site'],[]).append(abs(float(i[name])-float(i['y'])))
 check(name,avg(avg(avg(h) for h in g.values()) for g in groups.values()),t)
