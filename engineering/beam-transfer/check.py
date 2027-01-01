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

"""Recompute the main comparisons directly from predictions, using the Python standard library."""
from pathlib import Path
from statistics import mean
import os, csv, hashlib, math, sys
from collections import defaultdict
os.chdir(Path(__file__).resolve().parent)
def check(ok,what):
    if not ok: raise ValueError(what)
def close(what,v,goal,margin):
    check(abs(v-goal)<=margin,(what,v,goal))
    print('%-38s %.7g'%(what,v))
def read(filename):
    with open(filename+".csv",encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def nested(rows,levels,fun):
    if not levels: return mean(fun(x) for x in rows)
    bins=defaultdict(list)
    for x in rows: bins[x[levels[0]]].append(x)
    return mean(nested(y,levels[1:],fun) for y in bins.values())
def diff(x,k,obs='y'):
    return abs(float(x[k])-float(x[obs]))
beam=read('beam/external_predictions')
check(len(beam)==20 and all(r['new']==r['no_top'] for r in beam),'beam table')
for k,g in [('new',12.10),('C',12.70),('Niwa',15.58),('Phoeuk',10.30),('no_size',14.03)]:
    close('Beam MAPE % / '+k,100*mean(diff(r,k,'Vu')/float(r['Vu']) for r in beam),g,.006)
tr=read('beam/traces')
for k,g in [('primary',66.04),('matched_high',60.79),('matched_low',53.96),('sh612_i0',17.89)]:
    def peak(top): return max(float(r['V']) for r in tr if r['label']==k and r['top']==str(top))
    close('FE peak difference kN / '+k,peak(1)-peak(0),g,.01)
