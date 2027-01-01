"""Separate cracking and post-cracking contributions to the matched contrast."""
from statistics import mean,median
from collections import Counter
from csv import DictReader,DictWriter
from pathlib import Path
folder=Path(__file__).resolve().parent
d=[r for r in DictReader((folder/'reserve_predictions.csv').open()) if r['study']=='SK08']
assert len(d)==32
for g in 'HL': print(g,Counter(z['mode'] for z in d if z['grade']==g))
rows=[]
for series in sorted(set(r['series'] for r in d)):
 def val(g,k):return mean(float(r[k]) for r in d if r['series']==series and r['grade']==g)
 z={'series':series}
 for label,cr,peak in [('obs','Vcr','Vu'),('model','Vcr_implicit','Vu_Einc')]:
  for g in 'HL':
   z[label+'_'+g+'_cr']=val(g,cr)
   z[label+'_'+g+'_peak']=val(g,peak)
   z[label+'_'+g+'_after']=val(g,peak)-val(g,cr)
  # Dimensionless contributions refer to the same low-shrinkage peak.
  for k in ('peak','cr','after'):
   z[label+'_'+k]=(z[label+'_L_'+k]-z[label+'_H_'+k])/z[label+'_L_peak']
  assert abs(z[label+'_cr']+z[label+'_after']-z[label+'_peak'])<1e-8
  z[label+'_share']=z[label+'_after']/z[label+'_peak'] if z[label+'_peak'] else 0
 rows.append(z)
with (folder/'partition.csv').open('w') as f:
 w=DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for z in rows:
 print(z['series'],*[round(z[k],4) for k in ['obs_peak','obs_cr','obs_after','obs_share','model_peak','model_cr','model_after']])
def summary(exclude='',tag='obs'):
 q=[r for r in rows if r['series']!=exclude]
 a,b,c=[mean(z[tag+'_'+k] for z in q) for k in ['peak','cr','after']]
 return a,b,c,c/a
for name in ['obs','model']:
 j=[summary(r['series'],name)[3] for r in rows]
 print(name,summary('',name),min(j),max(j))
