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
v=read('steel/crack_predictions',target=True)
assert len(v)==18
for k,r in [('peak_kN',23.42),('Niwa_kN',16.88),('arch',13.39),('transformed',12.07)]:beam(v,k,r)
q=read('steel/pairs',change='FG',d=500,grade='HL')[0]
test('reserve shift',float(q['diff_extra']),122.25)
from formulas import sediment,peak_after_crack,bare_copper,oxide_contrast
tops={234:(40,194),250:(40,201),500:(65,201),1000:(80,204)}
for t in read('steel/crack_predictions',target=True):
 h=int(float(t['d']));dp,Es=tops[h]
 pred=peak_after_crack(float(t['b']),h,float(t['ad'])*h,float(t['rho_percent']),float(t['fc']),float(t['Vcr']),float(t['compression_percent']),dp,Es*1000)
 assert abs(pred-float(t['transformed']))<1e-6
