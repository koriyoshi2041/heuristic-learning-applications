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
for f,c,t in [('summary','abs_K',.575),('kielce_scores','mae_K',.958)]:
 check(f,float(next(i for i in read('Boiling/'+f+'.csv') if i['model']=='Signed_series')[c]),t)

for name,key,goal in [('summary','abs_K',.921),('kielce_scores','mae_K',.554)]:
 check(name,float(next(i for i in read('Boiling/'+name+'.csv') if i['model']=='Rohsenow')[key]),goal)
