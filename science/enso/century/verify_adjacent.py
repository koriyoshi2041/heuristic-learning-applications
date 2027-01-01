from maps import *
import sys
sys.path.insert(0,str(Path("..").resolve()))
from adjacent import *
os.chdir(Path(__file__).resolve().parent)
def inputs3(x,l,ds):
 t=np.arange(len(x));a=[]
 for d in ds:
  assert 1<=l+d<=23
  valid=(t+d>=0)&(t+d<len(t))
  g=x[:,l-1].copy();g[valid]=x[t[valid]+d,l+d-1]
  assert np.all((t[valid]+d)-(l+d)==t[valid]-l)
  a.append(g)
 return np.array(a).T.reshape(34,12,-1)
def run():
 os.chdir('..')
 p,r,w,y=load();x=p.reshape(-1,23)
 os.chdir('century')
 y=labels('GODAS')[2:]
 # Pre-test normalization only.
 y=(y-y[:16].mean(axis=0))/y[:16].std(axis=0)
 years=np.arange(1984,2018);rng=np.random.default_rng(2019)
 idx=(rng.integers(0,16,(4000,6,1))+np.arange(3))%16;idx=idx.reshape(len(idx),-1)[:,:16]
 tables=[];predictions=[];boot={}
 for l in range(6,22):
  assert pd.Period("2002-02",freq="M")-l>pd.Period("2000-02",freq="M")
  ds=[0,1,2] if l<=12 else [0,-1,-2] if l>=18 else [0,-1,1]
  a=inputs3(x,l,ds);b=a[:16].reshape(-1,3);c=y[:16].ravel()
  beta=np.linalg.solve(b.T@b+1*np.eye(3),b.T@c)
  seasonal=np.array([np.linalg.solve(q.T@q+np.eye(3),q.T@v) for q,v in zip(a[:16].transpose(1,0,2),y[:16].T)])
  preds={'CNN':a[:,:,0],'rule':a.mean(2),'symmetric':inputs3(x,l,[0,-1,1]).mean(2),'past':p[:,:,l-1:l+2].mean(2),'pooled_ridge':a@beta,'season_ridge':np.einsum('ijk,jk->ij',a,seasonal)}
  for k,v in preds.items():
   boot.setdefault(k,[]).append(skill(v[18:][idx],y[18:][idx]).mean(-1))
   tables.append([l,k,skill(v[:16],y[:16]).mean(),skill(v[18:],y[18:]).mean(),skill(v,y).mean(),np.corrcoef(v[18:,-1],w[18:])[0,1],np.corrcoef(v[:,-1],w)[0,1],r[-1,l-1],r[:,l-1].mean()])
  for i,j in np.ndindex(y.shape):
   predictions.append([years[i],j+1,l,y[i,j],w[i] if j==11 else np.nan,*[v[i,j] for v in preds.values()]])
 scores=pd.DataFrame(tables,columns=['lead','method','dev','test','full','DJF_test','DJF_full','CNN_DJF_published','CNN_all_published'])
 scores.to_csv('results/adjacent_scores.csv',index=False)
 pd.DataFrame(predictions,columns=['year','start_month','lead','GODAS','paperDJF',*preds]).to_csv('results/adjacent_preds.csv',index=False)
 print(scores.groupby('method')[['dev','test','full','DJF_test','DJF_full']].mean().round(4))
 print(scores[scores.lead==18].round(4).to_string(index=False))
 print(scores.pivot(index='lead',columns='method',values='test').round(3))
 for k in boot:
  d=np.array(boot['rule'])-np.array(boot[k])
  print(k,'avg 6-21 CI',np.quantile(d.mean(0),[.025,.975]),'18 CI',np.quantile(d[12],[.025,.975]))
if __name__=='__main__':run()
