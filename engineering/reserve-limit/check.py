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

"""Offline numerical audit of central claims using the Python standard library alone."""
import csv,math,statistics as st
from pathlib import Path
from math import log,exp
root=Path(__file__).resolve().parent
def read(name,**match):
 with (root/(name+'.csv')).open(encoding='utf-8-sig') as f:
  return [r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in match.items())]
def test(msg,got,target,tol=.00051):
 if abs(got-target)>tol or not math.isfinite(got):raise ValueError((msg,got,target))
 print(msg,round(got,6))
def beam(q,m,val):
 test(m+' n='+str(len(q)),100*st.mean(abs(float(t[m])/float(t['Vu'])-1) for t in q),val,.0051)
for k,r in [('path',28.14),('Phoeuk_floor',17.51)]:beam(read('beams/primary_predictions',stage='new'),k,r)
for k,r in [('cap',13.85),('Phoeuk_floor',16.84)]:beam([t for t in read('beams/capped_predictions') if t['stage']!='short'],k,r)
