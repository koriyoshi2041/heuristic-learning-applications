from core import *
from chi import reweighted
import pandas as pd,time
dev=['GW150914','GW151226']
catalog=json.loads(Path('data/catalog.json').read_text())['events']
test=sorted(a['commonName'] for a in catalog.values() if a['commonName'] not in dev+['GW170817'])
assert len(test)==8
scales=np.unique(np.r_[1.,np.geomspace(.23,1.7,31)])
def models():
 return [model('reference',s) for s in scales]+[model('GW151226-template')]
def backgrounds(k):
 with h5py.File(f'data/{k}-H1-long.hdf5','r') as h,h5py.File(f'data/{k}-L1-long.hdf5','r') as l:
  assert h['meta/GPSstart'][()]==l['meta/GPSstart'][()]
  for i in range(128):
   if i in [63,64]:continue
   if not all((q['quality/simple/DQmask'][32*i:32*(i+1)]&1).all() for q in [h,l]):continue
   a=np.array([q['strain/Strain'][32*4096*i:32*4096*(i+1)] for q in [h,l]])
   if np.isfinite(a).all():yield i,a
def score(x):
 s=match(x,models())
 j=np.where(scales==1.)[0][0]
 for bank,indices,kinds in [('ref',slice(j,j+1),['network']),('pair',[j,len(scales)],['network','cap']),('scaled',slice(0,len(scales)),['network','cap']),('joint',slice(None),['network','cap','weak','geom','single'])]:
  ids=np.arange(len(s))[indices]
  for kind in kinds:
   v,t,m,h,l=pick(s[indices],kind)
   id=ids[int(m)]
   yield dict(bank=bank,rule=kind,score=v,t=t,template=str(scales[id]) if id<len(scales) else 'GW151226',H=h,L=l)
 w=reweighted(x,models(),s)
 for kind in ['network','cap']:
  v,t,m,h,l=pick(w,kind)
  id=int(m)
  yield dict(bank='joint',rule='chi_'+kind,score=v,t=t,template=str(scales[id]) if id<len(scales) else 'GW151226',H=h,L=l)
def records(events,bg=None,seed=807):
 for idx,k in enumerate(events):
  a,start=data(k)
  x=blind(condition(a),seed+idx)
  answer=list(score(x))
  y=truth(k,start,seed+idx)
  for r in answer:yield dict(event=k,window=-1,true=y,hit=int(abs((r['t']-y+16)%32-16)<=.1),**r)
 if bg:
  for i,a in backgrounds(bg):
   for r in score(condition(a)):yield dict(event=bg,window=i,true=np.nan,hit=0,**r)
def run(name,events,bg=None,seed=807):
 t=time.time()
 q=pd.DataFrame(records(events,bg,seed))
 q.to_csv(f'results/{name}.csv',index=False)
 print(name,'sec',time.time()-t)
 print(q.query('window<0').pivot(index=['bank','rule'],columns='event',values='score').round(2))
 if bg:print(q.query('window>=0').groupby(['bank','rule']).score.quantile([.5,.95,.99,1]).unstack().round(2))
 return q
if __name__=='__main__': run('train',dev,dev[0],100)
