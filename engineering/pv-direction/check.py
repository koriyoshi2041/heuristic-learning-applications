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

"""Independent checks of saved tables (no network or dependencies)."""
from pathlib import Path
from math import sqrt,isclose
from statistics import mean,median
import csv,os
os.chdir(Path(__file__).resolve().parent)
def read(p):
    with open('pv/'+p) as f:return list(csv.DictReader(f))
for name,pairs,ok in [('Fixed',31,29),('SAT',36,31)]:
    t=[r for r in read('probe_months.csv') if r['array']==name and r['strategy']=='information' and r['month']<'2020']
    assert (len(t),sum(float(r['right']) for r in t))==(pairs,ok)
    print(name,ok,pairs,mean(float(r['rmse']) for r in t))
