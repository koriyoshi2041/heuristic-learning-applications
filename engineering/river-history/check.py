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
for s,n,ref in [('GS1',263,[.460,.383,.344,.348,.720,.655,.849]),('GS2',221,[.346,.367,.315,.286,.291,.302,.841])]:
 q=read('state/daily_preds_ln',site=s,train=False)
 assert len(q)==n and len(set(v['date'] for v in q))==n
 b=3.7865128293062114 if s=='GS1' else .3869213697169472
 for row in q:
  vals=[float(row['yp'+str(k)])+b*(float(row['x'])-float(row['xp'+str(k)])) for k in (1,2,4,8)]
  assert abs(st.median(vals)-float(row['median']))<1e-8
 for k,r in zip(['beta1','beta4','mix','median'],ref):
  test(s+' '+k,st.mean(abs(float(t[k])-float(t['y'])) for t in q),r)
 v=read('state/extra_preds_ln',site=s,train=False)
 for k,r in zip(['naive_med','clock_med'],ref[4:6]):test(s+' '+k,st.mean(abs(float(t[k])-float(t['y'])) for t in v),r)
 test(s+' mass',sum(exp(float(t['median'])) for t in q)/sum(exp(float(t['y'])) for t in q),ref[-1])
for k,target in [('h_law',.7842),('swing_law',.7760),('stress_law',.7826),('direct_path',.7447)]:
 if k=='direct_path':
  z=read('state/relax_scores',base='volume',site='Erlenbach',model=k,cohort='all')
 else:z=read('state/stress_scores',base='volume',model=k)
 assert len(z)==4
 test(k,st.mean(float(r['mae']) for r in z),target)
for r in read('state/shutoff'):
 assert float(r['new_in'])==0 and float(r['new_out'])<.1*float(r['old_out'])
from formulas import sediment,peak_after_crack,bare_copper,oxide_contrast
for t in read('state/daily_preds_ln',train=False):
 hist={h*6:(exp(float(t['xp'+str(h)])),exp(float(t['yp'+str(h)]))) for h in [1,2,4,8]}
 b,w=(3.7865128293062114,.6060985801472797) if t['site']=='GS1' else (.3869213697169472,.4664863670502171)
 for wt,k in [(None,'median'),(w,'mix')]:
  assert abs(log(sediment(exp(float(t['x'])),hist,b,wt))-float(t[k]))<1e-8
