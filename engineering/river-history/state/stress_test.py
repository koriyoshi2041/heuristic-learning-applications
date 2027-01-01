from state import *
d=raw('Erlenbach')
ex=pd.read_csv('stress.csv')
assert len(ex)==len(d)
est=[];coef=[];files=[]
for base in ['capacity','volume','spline','season']:
 r,_=prep(d,'Erlenbach',base)
 i=r.t.values;j=r.j.values
 bad=np.cumsum((ex.coverage.values<.94)|(ex.coverage.values>1.06))
 ok=bad[i]==bad[j]
 for k in ex.columns[5:]:
  c=np.cumsum(ex[k].values);r[k]=np.maximum(0,c[i]-c[j])
 r=r[ok].copy()
 f,_=train(r)
 for k in list(ex.columns[5:])+['h','days','dose','swing','endgap']:
  w,a,b=decay(r,r[k].values,r.train.values)
  f[k+'_law']=r.b+w*r.ep
  coef.append([base,k,a,b])
 r=r.assign(**f);r=r[~r.train]
 if base=='capacity':files.append(r)
 for h,z in r.groupby('h'):
  for k in f:est.append([base,h,k,len(z),abs(z[k]-z.y).mean(),np.exp(z[k]).sum()/np.exp(z.y).sum()])
q=pd.DataFrame(est,columns='base h model n mae mass'.split())
q.to_csv('stress_scores.csv',index=False)
pd.DataFrame(coef,columns='base model a k'.split()).to_csv('stress_coef.csv',index=False)
pd.concat(files).to_csv('stress_predictions_ln.csv',index=False)
print(q.pivot_table(index='model',columns='base',values='mae').round(4).to_string())
print(q[q.base=='capacity'].groupby('h').n.first())
