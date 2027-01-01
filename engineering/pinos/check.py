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
a=rows('los_pinos/block5',test=True)
assert len(a)==181
for k,v in [('persistence',.481),('delta3',.397),('ARX',.426)]:check('Pinos '+k,male(a,k,'M',False),v)
for k,v in [('processedQ1',.859),('rawQ1',.305),('processedQ5',.483),('rawQ5',.504)]:
 a=rows('los_pinos/'+k,test=False)
 e=[log(float(z['M'])/float(z['static'])) for z in a]
 # Scale on X estimated from the same training data using a log-linear curve.
 x=[log(float(z['X'])) for z in a];y=[log(float(z['M'])) for z in a]
 slope,intercept=st.linear_regression(x,y)
 p=[log(float(z['prevM']))-intercept-slope*log(float(z['prevX'])) for z in a]
 check(k+' coefficient',sum(b*c for b,c in zip(e,p))/sum(b*b for b in p),v)
