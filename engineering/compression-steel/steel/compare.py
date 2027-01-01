from frozen3 import beam
from pathlib import Path
from statistics import mean
import csv,math,collections
base=Path(__file__).resolve().parent
def save(name,rows):
 with (base/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def calc():
 data=[];group=collections.Counter()
 for item in csv.DictReader((base/'table.csv').open()):
  r={k:v if k in ['series','shrink'] else float(v) for k,v in item.items()}
  s=r['series'];d=r['d'];f=r['fc'];e=r['eps_micro'];ad=r['ad'];p=r['rho_percent']
  key=s+'-'+r['shrink']+'AS'+str(int(d/10))
  group[key]+=1;r['id']=key+'-'+str(group[key])
  r['target']=s in 'BG'
  r['extra']=r['Vu']-r['Vcr']
  r.update(beam(r['b'],d,ad,p,f,e))
  r['Phoeuk_kN']=.57*min(2.7,max(1,(2700/d)**(1/3)))*max(.22,min(1,ad**-1.2))*(min(p,6)*min(f,80))**(1/3)*r['b']*d/1000
  r['old_kN']=r['Niwa_kN']*math.exp(.38426877-.46438017*math.log(d/190)+.23077207*e/100)
  r['cr_plus']=r['Vcr']+r['reserve_kN']
  data.append(r)
 assert len(data)==34 and sum(k['target'] for k in data)==18
 save('frozen_results',data)
 def select(seq,d=None,g='HL'):
  return [row for row in data if row['series'] in seq and (not d or row['d']==d) and row['shrink'] in g]
 def avg(rows,key):return mean(k[key] for k in rows)
 pairs=[]
 for s,t,d in [('A','B',234)]+[('F','G',h) for h in [250,500,1000]]:
  for g in ['H','L','HL']:
   a=select(s,d,g);b=select(t,d,g)
   row=dict(change=s+t,d=d,grade=g)
   for col in ['Vcr','Vu','extra','peak_kN','reserve_kN','fc','eps_micro']:
    row['prior_'+col]=avg(a,col);row['later_'+col]=avg(b,col);row['diff_'+col]=avg(b,col)-avg(a,col)
   pairs.append(row)
   if g=='HL':print(s+t,d,*(round(row[v],2) for v in ['prior_Vcr','later_Vcr','prior_Vu','later_Vu','prior_extra','later_extra','diff_peak_kN']))
 save('pairs',pairs)
 metrics=[]
 for group,d in [('BG',None),('B',None),('G',None),('G',250),('G',500),('G',1000)]:
  q=select(group,d)
  z=dict(group=group,d=d,n=len(q))
  for k in ['Niwa_kN','Phoeuk_kN','old_kN','peak_kN','cracking_kN','reserve_kN','Vcr','cr_plus']:
   target={'cracking_kN':'Vcr','reserve_kN':'extra'}.get(k,'Vu')
   if target!='extra': z[k+'_pct']=100*mean(abs(t[k]/t[target]-1) for t in q)
   z[k+'_MAE']=mean(abs(t[k]-t[target]) for t in q)
  print(group,d,*[round(z[k],3) for k in z if k.endswith('_pct')])
  metrics.append(z)
 save('frozen_scores',metrics)
 return data
if __name__=='__main__':calc()
