from freeze import predict
import csv,statistics as st,math,hashlib,pathlib
for line in open('freeze.sha256'):
 h,name=line.rstrip().split('  ');assert hashlib.sha256(pathlib.Path(name).read_bytes()).hexdigest()==h
def dump(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def score(p):
 a=[]
 for tag,keep in [('main',lambda r:True),('shear',lambda r:r['mode']=='DT'),('ES16',lambda r:r['study']=='ES16'),('ES16_shear',lambda r:r['study']=='ES16' and r['mode']=='DT'),('SS23',lambda r:r['study']=='SS23')]+[(f'd{d}',lambda r,d=d:r['d']==d) for d in sorted({r['d'] for r in p})]:
  t=[r for r in p if keep(r)]
  for m in list(models)+['RD']:
   if not t or any(not r.get(m) for r in t):continue
   e=[r[m]-r['Vu'] for r in t];n=len(e)
   a.append(dict(tag=tag,model=m,n=n,MAPE=100*st.mean(abs(v)/r['Vu'] for v,r in zip(e,t)),MAE=st.mean(abs(v) for v in e),bias=st.mean(e),vs_Niwa=sum(abs(v)<abs(r['Niwa']-r['Vu']) for v,r in zip(e,t))))
 return a
def fit(name):
 p=[]
 for r in csv.DictReader(open(name+'.csv')):
  z={k:float(v) if v!='' and k not in ['id','study','mode'] else v for k,v in r.items()}
  z.update(predict(**{k:z[k] for k in fields}))
  p.append(z)
 dump(name+'_predictions',p)
 q=score(p);dump(name+'_scores',q)
 for z in q:
  if z['tag'] in ['main','ES16','SS23','shear']:print(z['tag'],z['model'],z['n'],round(z['MAPE'],2),round(z['MAE'],2),round(z['bias'],2),z['vs_Niwa'])
 return p
fields='b d a pct fc agg top_pct dp'.split();models=predict(250,300,900,1,40)
if __name__=='__main__':
 p=fit('external')
 # Separate unregistered sensitivity. Assume one 10 mm upper bar at 30, 45, 60 mm in ES16. Reconstruct SS23 area independently.
 tests=[]
 for dp in [30,45,60]:
  for r in p:
   x={k:r[k] for k in fields};b,d=x['b'],x['d']
   if r['study']=='ES16':x.update(dp=dp,top_pct=100*math.pi*25/(b*d))
   else:x.update(pct=100*2*math.pi*(9 if r['id']=='S3k' else 6)**2/(b*d))
   tests.append(dict(scenario=dp,id=r['id'],Vu=r['Vu'],**x,**predict(**x)))
 dump('external_sensitivity',tests)
 if pathlib.Path('adjacent.csv').is_file():fit('adjacent')
