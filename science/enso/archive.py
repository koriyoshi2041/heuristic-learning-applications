from construct import *
import zipfile
def load():
 z=zipfile.ZipFile('data/author.zip');p=z.namelist()[0]
 raw=np.array([[np.frombuffer(z.read(p+f'CNN/output/nino34_{i}month_{j}/combination.gdat'),dtype='<f4')[2:] for j in range(1,13)] for i in range(1,24)]).transpose(2,1,0).astype(float)
 assert raw.shape==(34,12,23) and np.isfinite(raw).all()
 s=openpyxl.load_workbook(next(Path('data').glob('*ESM2_*.xlsx')),data_only=True)['2b']
 official=np.array([a[1:] for a in list(s.values)[3:]]).astype(float).T
 assert official.shape==(12,23)
 y=paper().Y.values
 r=np.array([np.corrcoef(y,x)[0,1] for x in raw[:,-1].T])
 assert np.max(abs(r[1:]-official[-1,1:]))<2e-6
 sst=inputs().SST.rolling(3).mean()
 target=sst.loc['1984-03':'2018-02'].values.reshape(34,12)
 assert np.corrcoef(target[:,-1],y)[0,1]>.99
 return raw,official,y,target
def skill(p,y):
 a=p-p.mean(axis=-2,keepdims=True);b=y-y.mean(axis=-2,keepdims=True)
 return (a*b).sum(axis=-2)/np.sqrt((a*a).sum(axis=-2)*(b*b).sum(axis=-2))
if __name__=='__main__':
 p,report,w,y=load();d=slice(0,16)
 print('official fig2/3 vs observed',report[-1,17],np.corrcoef(p[:,-1,17],w)[0,1],paper().CNN.corr(paper().Y),np.corrcoef(p[:,-1,17],paper().CNN)[0,1])
 for i in [5,11,14,17,20]:
  print('development lead',i+1)
  for h in [1,2,3,6]:
   if h+i>23:continue
   pred=p[d,:,i:i+h].mean(2);print(h,'mean corr',round(skill(pred,y[d]).mean(),4),'winter',round(np.corrcoef(pred[:,-1],w[d])[0,1],4))
