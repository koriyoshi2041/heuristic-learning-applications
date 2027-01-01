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
t=read('boiling/long_pointwise')
check(len(set(x['case'] for x in t))==11,'microchannel count')
for k,fun,g in [('U',lambda x:2**(-x*x),.02696866),('linear',lambda x:max(1-.5*x,0),.03687445),('G',lambda x:(1+(2**.75-1)*x*x)**(-4/3),.07158474)]:
    close('Shape MAE / '+k,nested(t,['group','case'],lambda x:abs(fun(float(x['u']))-float(x['z']))),g,1e-6)
for f,m,k,g in [('long_early',None,'U',2.21),('long_early',None,'W',2.17),('long_early_frames','5','U',10.28),('long_early_frames','5','linear',5.67),('long_early_frames','10','U',3.86)]:
    a=[x for x in read('boiling/'+f) if x['model']==k and x.get('frames')==m]
    check(len(a)==11,'forecast count')
    close('Early MAE K / '+(m or '25%')+' / '+k,nested(a,['group'],lambda x:float(x['maeK'])),g,.006)
for w,k,g in [('5','RC',2.31459),('5','U',2.74981),('10','U',1.99490)]:
    a=[x for x in read('boiling/prior_per_event') if x['model']==k and x['approach']=='cross_R' and x['frames']==w and x['clock']=='grid']
    check(len(a)==11,'thermal prior')
    close('Exploratory cross-device / '+k+' / '+w,nested(a,['group'],lambda x:float(x['maeK'])),g,1e-5)
