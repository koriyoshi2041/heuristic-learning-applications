"""Held-out cross section of observed crack-opening profiles. x and y in mm. p is notch opening target in mm."""
from model import fits
from pathlib import Path
import numpy as np,pandas as pd
nfiles=[7,4,8,9,9]
fl=[];sp=[];audit=[]
def load(path):
 d=pd.read_csv(path,encoding='utf-8-sig')
 assert len(d.columns)==4
 d.columns=['x','y','w','n']
 return {int(n):g.groupby('y',as_index=False).mean(numeric_only=True).sort_values('y') for n,g in d.dropna().groupby('n')}
for n,count in enumerate(nfiles,1):
 files=sorted(Path('raw').glob(f'R{n}_*.csv'))
 assert len(files)==count,(n,len(files),count)
 data=[load(f) for f in files];a,b=data[:2]
 pp=[int(i.stem.split('_')[-1])/100 for i in files];p1,p2=pp[:2]
 for j,(p,c) in enumerate(zip(pp,data)):
  for k,g in c.items():
   z=dict(beam='R%d'%n,stage=p,crack=k)
   y=g.y.to_numpy();w=g.w.to_numpy();l=len(y)
   if l>=7:
    s=max(2,int(np.ceil(.2*l)))
    e=np.minimum(np.arange(l),np.arange(l)[::-1])<s
    lin=np.polyval(np.polyfit(y[e],w[e],1),y)
    quad=np.polyval(np.polyfit(y[e],w[e],2),y)
    for idx in np.flatnonzero(~e):
     sp.append(dict(**z,y=y[idx],obs=w[idx],flat=w[e].mean(),line=lin[idx],quadratic=quad[idx]))
   if j<2:continue
   if k not in a or k not in b:
    audit.append(dict(**z,n=l,used=0));continue
   # Retain common vertical range; interpolate early profiles to test positions.
   ok=(y>=max(a[k].y.min(),b[k].y.min()))&(y<=min(a[k].y.max(),b[k].y.max()))
   if not np.any(ok):
    audit.append(dict(**z,n=l,used=0));continue
   y,w=y[ok],w[ok]
   ai,bi=[np.interp(y,t[k].y,t[k].w) for t in [a,b]]
   dx=g.x.to_numpy()[ok]-np.interp(y,b[k].y,b[k].x)
   preds=fits(y,ai,bi,p1,p2,p)
   audit.append(dict(**z,n=l,used=len(y),horizontal_shift=np.median(abs(dx)),maxshift=max(abs(dx))))
   for idx in range(len(y)):
    fl.append(dict(**z,y=y[idx],obs=w[idx],shift=dx[idx],**{name:Y[idx] for name,Y in preds.items()}))
def scores(x,file,models):
 k=['beam','stage','crack'];d=pd.DataFrame(x);d.to_csv(file+'_pred.csv',index=False)
 e=d[models].sub(d.obs,axis=0).abs()
 g=e.groupby([d[key] for key in k]).mean().groupby(level=[0,1]).mean().groupby(level=0).mean()
 g.loc['test_mean']=g.loc[['R2','R3','R4','R5']].mean()
 print(file,g.round(5));g.to_csv(file+'.csv')
scores(fl,'profile',['Pivot','last','ratio','sec','secpos','mean','origin'])
scores(sp,'spatial',['flat','line','quadratic'])
d=pd.DataFrame(audit);d.to_csv('support.csv',index=False)
print(d.groupby('beam').agg({'n':'sum','used':'sum','horizontal_shift':'median','maxshift':'max'}))
