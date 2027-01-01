from challenge import *
import pandas as pd
d=peg()
# A run of measurements separated by gaps <= 14 d is a single indivisible test block.
cut=np.r_[37,np.flatnonzero((np.diff(d[:,0])>14)&(np.arange(len(d)-1)>=37))+1,len(d)]
rows=[]
for i,j in zip(cut,cut[1:]):
 tr=d[:i];te=d[i:j];t,y=te[:,:2].T
 for method in ['GLS','night','batch_night','rule','robust','equal']:
  m=train(tr,method);o=np.median(tr[:,1]-wave(m,tr[:,0]));v=wave(m,t)+o
  for a,b,c in zip(t,y,v):rows.append([i,method,a,m['P'],b,c,b-c])
s=pd.DataFrame(rows,columns=['n_train','method','JD','period','obs','pred','err'])
s.to_csv('results/online.csv',index=False)
print(s.groupby('method').err.agg(lambda v: np.sqrt(np.mean(v**2))).sort_values())
print(s.groupby(['n_train','method']).period.first().unstack().round(5))
