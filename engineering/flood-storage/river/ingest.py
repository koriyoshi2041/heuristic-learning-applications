"""Create compact flux table from Hassan et al, CC BY 4.0. No target inspection during freezing."""
import os,pathlib,subprocess,hashlib,zipfile
from pathlib import Path
import numpy as np,pandas as pd
os.chdir(Path(__file__).resolve().parent)
f=Path(os.getenv('UBC_ZIP','feed.zip'))
if not f.is_file():
    subprocess.run(['curl','-fLsS','--retry','3','https://zenodo.org/records/10910978/files/data.zip?download=1','-o',str(f)],check=True)
assert hashlib.md5(f.read_bytes()).hexdigest()=='d79ec7aa1f4468f0e74099e5078d0ff8'
with zipfile.ZipFile(f) as arc:
    d=pd.read_csv(arc.open('data/fig4a.csv'))
    for k in ['fig10a','fig3']:
        Path(k+'.csv').write_bytes(arc.read('data/'+k+'.csv'))
assert np.array_equal(np.rint(d.time_hr*3600).values,np.arange(len(d))+1)
q=d.Qw_ls
d['stage']=q.ne(q.shift()).cumsum()
d['elapsed']=d.groupby('stage').cumcount()
d['slot']=d.elapsed//300
r=d.groupby(['stage','slot'],sort=True).agg(q=('Qw_ls','first'),start=('time_hr','first'),end=('time_hr','last'),n=('time_hr','size'),valid=('Qs_gsm','count'),y=('Qs_gsm','mean')).reset_index()
r['run']=(r.stage+1)//2
assert r.stage.max()==28 and len(r[r.q.eq(50.)&r.slot.lt(12)])==168
r.to_csv('ubc.csv',index=False)
