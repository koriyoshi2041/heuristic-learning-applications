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

"""Offline checks built on per-observation records. Only the Python standard library is needed."""
from pathlib import Path
import csv,statistics as st
from math import log,exp,isclose
root=Path(__file__).resolve().parent
def rows(name,**where):
 with (root/(name+'.csv')).open(encoding='utf-8-sig') as f:
  return [r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in where.items())]
def check(tag,v,expected,tol=0.000501):
 assert abs(v-expected)<tol,(tag,v,expected)
 print(tag,round(v,6))
def male(a,pred,obs='obs',ln=True):
 def val(z):return float(z) if ln else log(float(z))
 return st.mean(abs(val(r[pred])-val(r[obs])) for r in a)
a=rows('beam3/reserve_predictions',study='SK08')
assert len(a)==32
for k,v in [('Vu_Niwa',22.55),('Vu_Strain',30.56),('Vu_Phoeuk25',23.93),('Vu_Einc',17.53)]:
 check(k,100*st.mean(abs(float(z[k])/float(z['Vu'])-1) for z in a),v,.0051)
def effect(grp):
 def avg(g,k):return st.mean(float(z[k]) for z in a if z['series']==grp and z['grade']==g)
 u=avg('L','Vu')
 return 1-avg('H','Vu')/u,(avg('L','Vcr')-avg('H','Vcr'))/u
v=[effect(s) for s in sorted(set(z['series'] for z in a))]
assert len(v)==8 and all(i-j>j>0 for i,j in v)
peak,cr=map(st.mean,zip(*v))
check('peak gap',peak,.301495)
check('cracking gap',cr,.060521)
check('reserve share',1-cr/peak,.799265)
from predict import beam,river
for z in a:
 p=beam(*(float(z[k]) for k in ['b','d','ad','rho_percent','fc','eps_micro']))
 assert abs(p['peak_kN']-float(z['Vu_Einc']))<1e-4
