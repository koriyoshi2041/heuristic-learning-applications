from pathlib import Path
import os,pandas as pd,numpy as np,zipfile,openpyxl
from scipy.io import netcdf_file
os.chdir(Path(__file__).resolve().parent)
def labels(name):
 with netcdf_file(next(Path('data').glob(name+'.label*.nc')),mmap=False) as f:
  return f.variables['pr'].data[:,:,0,0].astype(float)
from functools import lru_cache
@lru_cache(maxsize=1)
def compressed():
 z=np.load('data/CMIP5_compact.npz')
 assert np.array_equal(z['lon'],np.arange(0,360,5)) and np.array_equal(z['lat'],np.arange(-55,61,5))
 return z['sst1'],z['t300']
def field(name,lead=18,target=12):
 j=23-lead+(target-1)
 if name=='CMIP5' and Path('data/CMIP5_compact.npz').exists():
  ids=np.arange(141)[:,None]*12+np.arange(j,j+3)
  return np.stack([q[:,ids].reshape(-1,3,24,72) for q in compressed()],axis=1).astype(float)
 with netcdf_file(next(Path('data').glob(name+'.input*.nc')),mmap=True) as f:
  v=np.stack([f.variables[k].data[:,j:j+3,:,:] for k in [('sst1' if 'sst1' in f.variables else 'sst'),'t300']],axis=1)
  assert np.array_equal(f.variables['lon'].data,np.arange(0,360,5))
  assert np.array_equal(f.variables['lat'].data,np.arange(-55,61,5))
 assert v.shape[2]==3 and np.isfinite(v).all()
 return v.astype(float)
def raw_cnn():
 z=zipfile.ZipFile('../data/author.zip');p=z.namelist()[0]
 return np.array([[np.frombuffer(z.read(p+f'CNN/output/nino34_{i}month_{j}/combination.gdat'),dtype='<f4')[2:] for j in range(1,13)] for i in range(1,24)]).transpose(2,1,0).astype(float)
def check():
 s=openpyxl.load_workbook(next(Path('../data').glob('*ESM2_*.xlsx')),data_only=True)['2b']
 official=np.array([a[1:] for a in list(s.values)[3:]]).astype(float).T
 y=labels('GODAS')[2:]
 a=raw_cnn();v=a-a.mean(0);d=(y-y.mean(0))[:,:,None]
 r=(v*d).sum(0)/np.sqrt((v*v).sum(0)*(d*d).sum(0))
 delta=r-official
 print('err per target',np.max(abs(delta[:,1:]),1))
 print('lead=1',delta[:,0])
 print('forecast range',r[:,17].mean(),official[:,17].mean())
 print('winter source',np.corrcoef(y[:,-1],pd.read_csv('../results/yearly.csv').Y)[0,1])
 np.savetxt('results/cnn_figure_check.csv',delta,delimiter=',')
def corr(x,y):
 x=x-x.mean(0);y=y-y.mean(0)
 return (x*y).sum(0)/np.sqrt((x*x).sum(0)*(y*y).sum(0))
def box(x,s,n,w,e):
 return x[..., (s+55)//5:(n+55)//5+1,w//5:e//5+1].mean(axis=(-2,-1))
if __name__=='__main__':check()
