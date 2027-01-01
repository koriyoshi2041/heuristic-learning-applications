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

"""Recompute headline comparisons offline, using only the Python standard library."""
from pathlib import Path
import csv,math,statistics
base=Path(__file__).resolve().parent
def read(f):
 with (base/f).open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
def check(k,v,b,tol=.00055):
 print(k,round(v,5))
 assert abs(v-b)<tol,(k,v,b)
avg=statistics.mean
for loc,n,b,k,w in [('Albula',100,[1.257,.637,.579],24,22),('Erlenbach',235,[.968,.739,.769],73,64)]:
 d=[a for a in read('Erlenbach/memory_'+loc+'.csv') if a['test']=='True']
 assert len(d)==n
 for name,score in zip(['static','ARX','twoStep'],b):
  check(loc+' '+name,avg(abs(math.log(float(i[name])/float(i['obs']))) for i in d),score)
 pairs=read('Erlenbach/matched_'+loc+'.csv')
 assert len(pairs)==2*k
 z=0
 for i,j in zip(pairs[::2],pairs[1::2]):
  assert float(i['prevR'])/float(j['prevR'])>=2-1e-5 and abs(math.log(float(i['static'])/float(j['static'])))<math.log(1.05)+1e-6
  z+=float(i['obs'])>float(j['obs'])
 assert z==w
 print('Matched',loc,z,k)
e=read('Erlenbach/heldout.csv')
check('saturation',avg(abs(math.log(float(i['estimate'])/float(i['kg']))) for i in e),.639)
