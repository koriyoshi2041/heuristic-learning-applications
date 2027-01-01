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
    with open(p) as f:return list(csv.DictReader(f))
t=read('pv/diagnostic_events.csv')
for year,count in [('2014',51),('2017',1),('2020',113)]:
    q=[r for r in t if r['day'][:4]==year]
    assert len(q)==count
    print(year,q[0]['first'],q[-1]['last'],min(float(r['power_first']) for r in q),max(float(r['power_first']) for r in q))
assert len(t)==165
k=[x for x in read('pv/diagnose.csv') if x['date']>='2020-04-03']
assert len(k)==109 and abs(mean(float(x['transfer']) for x in k)-.2856)<.0001
raw=Path('transition.csv')
assert raw.is_file()
if raw.exists():
    z=read(raw)
    t={x['']:x for x in z}
    a,b=[t['2020-04-02 15:'+k+':00'] for k in ['25','37']]
    assert round(float(a['T10'])-float(b['T10']),1)==16.9
    u=[t[f'2020-04-02 15:{k}:00'] for k in range(29,39)]
    def gain(data):
        return sum(float(x['D10'])*float(x['D5']) for x in data)/sum(float(x['D5'])**2 for x in data)
    assert abs(gain(u)-.4854)<.0001
    assert gain([t[f'2020-04-02 15:{k}:00'] for k in range(28,38)])>=.5
    print('2020-04-02 15:38',gain(u))
print('OK')
