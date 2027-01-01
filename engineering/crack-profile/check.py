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
test=lambda f:[x for x in read('cracks/'+f) if x['beam'] in ['R2','R3','R4','R5']]
check(sum(int(x['n']) for x in test('support'))==3953 and len(test('profile_pred'))==1052,'DIC count')
for k,g in [('Pivot',.030973),('sec',.031824),('ratio',.033146)]:
    close('DIC MAE mm / '+k,nested(test('profile_pred'),['beam','stage','crack'],lambda x:diff(x,k,'obs')),g,1e-6)
