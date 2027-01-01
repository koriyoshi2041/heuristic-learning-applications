"""Paired, circular moving block bootstrap over consecutive initializations."""
import numpy as np, csv,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def interval(t,a,b,days=28):
 assert np.all(np.diff(t)==np.timedelta64(12,'h'));n=len(t);k=days*2
 rng=np.random.default_rng(43013)
 # 4,000 samples of n consecutive issuances in circular time blocks.
 means=[];count=0
 for _ in range(20):
  idx=(rng.integers(0,n,(200,-(-n//k),1))+np.arange(k))%n
  idx=idx.reshape(200,-1)[:,:n]
  means.extend(np.sqrt(a[idx].mean(1))-np.sqrt(b[idx].mean(1)))
 return [np.sqrt(a.mean())-np.sqrt(b.mean()),*np.quantile(means,[.025,.975]),(a<b).mean()]
def main():
 with open('results/paired.csv','w') as f:
  c=csv.writer(f);c.writerow(['year','region','proposed','against','block_days','RMSE_difference','lower','upper','win_share_times'])
  for yr,x in [(2020,'C'),(2022,'A')]:
   d=dict(np.load(f'results/{yr}_mse.npz'))
   for r in ['global','ocean','trop_ocean','land','Nino34']:
    for p,b in [('zones',k) for k in ['G','P',x,'AR','one28','climate','mean28','persist','slow']]+[('Ghalf','G'),('Ghalf','Gslope'),('GP','G'),('GP',x),('all','GP')]:
     for days in [14,28,56]:
      c.writerow([yr,r,p,b,days,*interval(d['t'],d[p+'_'+r],d[b+'_'+r],days)])
if __name__=='__main__':main()
