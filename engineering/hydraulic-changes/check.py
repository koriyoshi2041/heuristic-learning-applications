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
for loc,n,ref in [('Albula',100,[1.257,.707,.579,.637,.574]),('Erlenbach',235,[.968,2.141,.769,.739,.712]),('Avancon',859,[2.065,1.078,.892,.863,.856])]:
 a=rows('swiss/dynamics_preds_ln',site=loc)
 assert len(a)==n
 for k,v in zip(['static','persist','memory','arx','change'],ref):check(loc+' '+k,male(a,k,'Y'),v)
for key,power,expected in [('red',1,.463),('tot',2/3,.475)]:
 a=rows('swiss/stress_preds_ln',site='Albula',stress=key)
 v=[float(r['prevY'])+power*(float(r['original'])-float(r['prevX'])) for r in a]
 y=[float(r['obs']) for r in a];assert len(a)==100
 check(key+' ratio',st.mean(abs(i-j) for i,j in zip(y,v)),expected)
 check(key+' kg ratio',sum(map(exp,v))/sum(map(exp,y)),.931 if power==1 else .947)
 check(key+' factor2',st.mean(abs(i-j)<log(2) for i,j in zip(y,v)),.76 if power==1 else .75)
a=rows('swiss/within_preds_ln',hours=1)
assert len(a)==277 and len({r['flood'] for r in a})==102
for k,v in [('prev',1.138),('red_1',.693),('tot_23',.671),('tot_arx',.582)]:check('within '+k,male(a,k),v)
a=rows('swiss/Albula');d={int(z['step']):z for z in a}
valid=[k for k in d if d[k]['early']=='False' and all(k-j in d for j in [1,2,3,4,6,8])]
assert len(valid)==52
for lag,v in [(1,.428),(4,.620),(8,.713)]:
 def state(k):return log(float(d[k]['y']))-2/3*log(float(d[k]['X']))
 check('same dates '+str(6*lag)+'h',st.mean(abs(state(k)-state(k-lag)) for k in valid),v)
from predict import beam,river
red=rows('swiss/stress_preds_ln',site='Albula',stress='red')
tot=rows('swiss/stress_preds_ln',site='Albula',stress='tot')
for r,t in zip(red,tot):
 assert r['time']==t['time']
 pred=river(*(exp(float(g[k])) for g,k in [(t,'prevY'),(r,'prevX'),(r,'original'),(t,'prevX'),(t,'original')]))
 assert abs(log(pred['red_ratio_kg'])-float(r['ratio1']))<1e-9
 assert abs(log(pred['tot_23_kg'])-float(t['ratio2_3']))<1e-9
