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
for site,score in [('1L',.812),('Pil',1.302)]:
 q=read('boiling/lee_combined',geometry=site,basis='constant',term='both')
 assert len(q)==4
 test(site,st.mean(abs(float(t['a'])+float(t['b'])*float(t['q'])-float(t['delta'])) for t in q),score)
from formulas import sediment,peak_after_crack,bare_copper,oxide_contrast
assert abs(oxide_contrast(750,[(200,-3),(400,-1)])-2.5)<1e-9
