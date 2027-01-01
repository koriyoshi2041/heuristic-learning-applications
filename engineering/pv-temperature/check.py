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

"""Independent checks of saved tables (no network or dependencies)."""
from pathlib import Path
from math import sqrt,isclose
from statistics import mean,median
import csv,os
os.chdir(Path(__file__).resolve().parent)
def read(p):
    with open('pv/'+p) as f:return list(csv.DictReader(f))
for arr in ('Fixed','SAT'):
    rows=read(arr+'_test.csv')
    for s in read('summary.csv'):
        if s['array']!=arr or s['change']!='0': continue
        use=[r for r in rows if r['model']==s['model'] and (s['phase']=='all' or (s['phase']=='2020')==(r['year']=='2020'))]
        n=sum(int(r['n']) for r in use)
        assert n==int(s['minutes'])
        val=sqrt(sum(int(r['n'])*float(r['gap_RMSE'])**2 for r in use)/n)
        assert isclose(val,float(s['RMSE']),abs_tol=1e-7)

for k,want in [('dyn',.79568),('chosen',.670416),('tree',.633702)]:
    z=next(x for x in read('summary.csv') if x['model']==k and x['array']=='Fixed' and x['phase']=='all' and x['change']=='0')
    close(float(z['RMSE']),want,1e-5)
