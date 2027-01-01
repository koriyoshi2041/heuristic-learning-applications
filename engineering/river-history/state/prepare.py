from pathlib import Path
from scipy.io import loadmat
import io,zipfile,pandas as pd,numpy as np,hashlib,subprocess
p=Path('6.zip')
if not p.exists(): subprocess.run(['curl','-fsSL','--retry','3','https://www.envidat.ch/dataset/0387b6bb-a4f8-4e0d-87e0-6eff063422bd/resource/3e8ee124-0947-4d2a-aa1a-2fef979f838d/download/avancon-de-nant-hydrol-drivers.zip','-o',str(p)],check=True)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='970462ead22f6fd081f6675b0e4dfec9da7d5eb6015cf58167c81eee4428268c'
with zipfile.ZipFile(p) as f:
 def get(name):
  obj=loadmat(io.BytesIO(f.read(next(p for p in f.namelist() if p.endswith('/Fig5/'+name+'.mat')))),squeeze_me=True)
  return next(obj[k] for k in obj if not k.startswith('_'))
 d=pd.DataFrame(dict(y=get('mass_day'),X=get('Wtot_day'),time=pd.date_range('2016-01-01','2020-12-31')))
 d['early']=np.arange(len(d))<len(d)//2
 d['block']=np.arange(len(d))//14
 d['segment']=1
 d.to_csv('Avancon.csv',index=False)
