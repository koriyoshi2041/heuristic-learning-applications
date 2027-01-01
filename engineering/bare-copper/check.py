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
for k,r in [('Activation',.160),('Rohsenow',.190),('Series_frozen',.212)]:
 q=read('boiling/predictions',phase='added',model=k)
 assert len(q)==16
 def teamerr(team):
  a=[v for v in q if v['team']==team]
  return st.mean(st.mean(abs(float(v['measured'])-float(v['predicted'])) for v in a if v['curve']==cv) for cv in set(v['curve'] for v in a))
 test(k,st.mean(teamerr(t) for t in set(v['team'] for v in q)),r)
from formulas import sediment,peak_after_crack,bare_copper,oxide_contrast
assert abs(bare_copper(800,[(160,6),(440,8)])-10)<1e-9
