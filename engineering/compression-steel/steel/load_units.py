"""PF21 consistency check using force equilibrium, no fitting to model errors."""
from pathlib import Path
from csv import DictReader,DictWriter
import statistics
root=Path(__file__).resolve().parent
p=root/'pf_input.csv'
data=list(DictReader(p.open()))
stats=[]
for div in [1,2]:
 for t in data:
  v=float(t['u_table'])/div
  demand=float(t['s'])*v # M/d, since the shear span is s*d and M=V*a.
  capacity=3*490.9*472/1000
  stats.append(dict(id=t['id'],divisor=div,V=v,minimum_tension_kN=demand,tension_limit_kN=capacity,ratio=demand/capacity,required_stress_MPa=demand*1000/(3*490.9)))
 x=[r for r in stats if r['divisor']==div]
 print(div,sum(r['ratio']>1 for r in x),max(r['ratio'] for r in x),max(r['required_stress_MPa'] for r in x))
with (root/'force_check.csv').open('w') as f:
 w=DictWriter(f,fieldnames=list(stats[0]));w.writeheader();w.writerows(stats)
