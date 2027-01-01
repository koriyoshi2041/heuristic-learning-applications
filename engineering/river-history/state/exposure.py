"""Independent 10-minute hydraulic archive. Integrate from end to end, report coverage."""
import zipfile,hashlib,subprocess
from state import *
z=Path('run.zip')
if not z.exists(): subprocess.run(['curl','-fsSL','--retry','3','https://zenodo.org/records/15178239/files/tauC_StateFxn_SingleRun.zip?download=1','-o',str(z)],check=True)
assert hashlib.sha256(z.read_bytes()).hexdigest()=='1d64b17069c25ee66abf6a31a4bb69cf43bcbe3ce8d02bd1f433748f543bbb27'
with zipfile.ZipFile(z) as f:
 def get(k):
  return pd.read_csv(f.open('tauC_StateFxn_SingleRun/inputData/'+k+'.csv')).to_numpy().T
 t,s=get('taustarSeries');onset,tau=get('taustarcData')
print('negative diff',sum(np.diff(t)<=0),'first/last',t.min(),t.max(),'nonfinite',sum(~np.isfinite(s)),'nonpositive',sum(s<=0))
origin=pd.Timestamp('1970-01-01')
def minute(x):return np.rint((x-719529)*1440).astype(int)
a=pd.DataFrame(dict(m=minute(t),tau=s))
# Some archived timestamps were rounded to .01 day, retaining all 144 records in order.
days=np.floor(t).astype(int)
which=(days>=733281)&(days<=735234)
check=np.rint((t[which]-days[which])*1440)
nom=np.arange(which.sum())%144*10
assert which.sum()==1954*144 and max(abs(nom-check))<=8
a.loc[which,'m']=(days[which]-719529)*1440+nom
a=a.groupby('m',as_index=False).mean()
t=a.m.values;s=a.tau.values
dt=np.diff(t);print('steps',pd.Series(dt).value_counts().head(9))
d=pd.read_csv('Erlenbach.csv',parse_dates=['time','end'])
beg=(d.time-origin).dt.total_seconds().values/60;end=(d.end-origin).dt.total_seconds().values/60
old=minute(onset)
diff=beg[np.abs(beg[:,None]-old).argmin(axis=0)]-old
print('onset offset',pd.Series(diff).value_counts().head())
def nearest(x):
 k=np.searchsorted(t,x).clip(1,len(t)-1);return np.where(abs(t[k-1]-x)<abs(t[k]-x),k-1,k)
print('onset records',len(old),'at 0.1',np.median(tau))
x_prev=np.roll(end,1)
x_prev[0]=beg[0]
def window(v,a,b):
 cs=np.r_[0,np.cumsum(v)]
 return cs[np.searchsorted(t,b,side='right')]-cs[np.searchsorted(t,a,side='right')]
ok=(s>0)&np.isfinite(s)
s=np.where(ok,s,0)
duration=window(ok*10,x_prev,end)
cover=duration/(end-x_prev)
print('coverage',np.quantile(cover,[0,.05,.5,.95,1]))
print('NaN times',np.count_nonzero(~np.isfinite(t)))
# Temporal alignment benchmark. Correlate event-mean discharges with 10-min window mean Shields stress.
for seq in ['A','B']:
 views=[]
 for lag in [-2880,-1440,-720,-120,-60,-30,0,30,60,120,720,1440,2880]:
  use=(d.series==seq)&(d.n>=40)
  a=window(s,beg+lag,end+lag)/np.maximum(1,window(ok,beg+lag,end+lag))
  views.append((lag,round(pd.Series(a)[use].corr(d.q[use],method='spearman'),3)))
 print(seq,views)
# Scale exposure to one day of contact near a reference stress. Use only early distribution for reference.
ref=np.median(tau[old<((pd.Timestamp('2000-01-01')-origin).days*1440)])
print('reference',ref)
m=s/ref
u={'stress':m,'excess':np.maximum(0,m-1),'quiet':np.where(m<1,m**2.5/(1+m**2.5),0),'mobilized':(m>=1).astype(float),'low':np.minimum(1,m**2.5),'high':np.maximum(0,m-1)**2}
w=d[['time','end','early']].copy()
w['coverage']=cover;w['ref']=ref
for k,v in u.items():
 w[k]=window(v,x_prev,end)/144.
 w[k+'_between']=window(v,x_prev,beg)/144.
w.to_csv('stress.csv',index=False)
