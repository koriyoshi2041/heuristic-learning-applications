"""Exploratory. Add compressed steel to the transformed section; do not fit any new parameters."""
from leverage import *
import statistics
def compute(r,with_top):
 b,h,s,f,rho,pr=(r[k] for k in ['b','d','ad','fc','rho_percent','compression_percent'])
 rho/=100
 dp=40 if h==234 else steel[h][0]
 Es={234:194,250:201,500:201,1000:204}[h]*1000
 x=200000*rho/(4700*math.sqrt(f))
 y=(Es/(4700*math.sqrt(f))-1)*pr/100 if with_top else 0
 delta=dp/h
 k=math.sqrt((x+y)**2+2*(x+y*delta))-x-y
 if k<=delta:k=math.sqrt(x*x+2*x)-x;y=0
 ratio=2*y*(k-delta)/(k*k)
 z=1-(k/3+ratio*delta)/(1+ratio)
 B=k*(1+ratio)*math.sqrt(f)*z*s/(s*s+z*z)
 return max(r['Vcr'],b*h*.001*1.1951293457553254*B*(f/30)**.5*(3/max(3,s))**8.623762942001722*(250/h)**.25)
for r in d:
 assert math.isclose(r['arch'],compute(r,False))
 r['transformed']=compute(r,True)
save('crack_predictions',d)
for stage in ['BG','B','G','F']:
 cases=[r for r in d if r['series'] in stage]
 for m in ['arch','transformed','N_floor']:
  print(stage,m,round(100*mean(abs(t[m]/t['Vu']-1) for t in cases),3),round(mean(t[m]-t['Vcr'] for t in cases),2))
for D in [250,500,1000]:
 def avg(g,m):return mean(t[m] for t in d if t['series']==g and t['d']==D)
 print(D,[round(avg('G',m)-avg('F',m),2) for m in ['Vu','arch','transformed','Vcr']])
groups=[]
for stage,depth in [('BG',0),('B',0),('G',0),('G',250),('G',500),('G',1000),('F',0)]:
 cases=[r for r in d if r['series'] in stage and (not depth or r['d']==depth)]
 for m in ['arch','transformed','N_floor','P_floor','path','Vcr']:
  groups.append(dict(series=stage,depth=depth,n=len(cases),model=m,MAPE=100*mean(abs(t[m]/t['Vu']-1) for t in cases),MAE=mean(abs(t[m]-t['Vu']) for t in cases),estReserve=mean(t[m]-t['Vcr'] for t in cases),obsReserve=mean(t['extra'] for t in cases),wins_over_Niwa=sum(abs(t[m]-t['Vu'])<abs(t['N_floor']-t['Vu']) for t in cases)))
save('stiffness_scores',groups)
