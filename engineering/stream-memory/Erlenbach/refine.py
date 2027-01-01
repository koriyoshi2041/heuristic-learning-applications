from flood import *
from scipy.optimize import minimize_scalar
M=pd.read_csv('pred_logM.csv',index_col=0)
lp=np.log(f.Qp.values)
lv=integral(1);lr=np.log(f.ratio.values)
base=lv+2*lp
def intercept(p,a):return p+np.mean((y-p)[a])
def damp(x0,p=base,idx=A,mode=1):
 def pred(lam):return intercept(p-np.log1p(lam*x0),idx)
 lam=minimize_scalar(lambda lam: np.mean((pred(lam)[idx]-y[idx])**2),bounds=(0,10),method='bounded').x
 return pred(lam),lam
def prev(a):return pd.Series(a).groupby(f.period.values).shift(1).values
def ratio_prev(p):return prev(y-p)
def zero(p):return intercept(p,A)
old=zero(base)
resid=ratio_prev(old)
cal=ev.k_isp.first().values
cs=cal==prev(cal)
Qp=f.Qp.values;Qmean=f.Qmean.values;fitted_at_A=zero(base+.25*lr)
SEA=np.log(f.Qbtot.values)
P={}
def evaluate():
 for name,p in dict(noHist=base,oldR=base+.25*lr,prevResidual=base+.25*resid,prevSEA=SEA+.25*lr,prevOnly=base-np.log(f.prevQe.values),prevSignal=base+.25*(lr-np.log(prev(cal))),prevTwo=base+.25*prev(lr),powerHist=integral(3.5)+.25*lr).items():
  ok=A&np.isfinite(p)
  P[name]=intercept(p,ok)
 for k,x in {'peak':Qp,'sharp':Qp/Qmean-1,'excess':Qp-Qmean,'excess2':(Qp-Qmean)**2,'ratio2':(Qp/Qmean-1)**2,'peak2':Qp*Qp}.items():
  for name,z in [('R',base+.25*lr),('N',base),('E',base-np.log(f.prevQe.values)),('res',base+.25*resid)]:
   pr,lam=damp(x,z)
   P[k+name]=pr
   if name=='R':print(k,round(lam,3),metrics(pr,A).round(3),metrics(pr,B).round(3))
 for k in M.columns:
  v=np.full(len(f),np.nan);v[B]=M[k]; P['first_'+k]=v
 for k in ('noHist','oldR','prevResidual','prevSEA','prevOnly','prevSignal','prevTwo','powerHist','excessN','excessE','excessres'):
  print(k,metrics(P[k],B&np.isfinite(P[k])).round(3))
 for sel in [B&cs,B&~cs,B&(f.gap.values<72),B&(f.gap.values>72)]:
  print('subset',sel.sum(),np.round([metrics(P[k],sel)[0] for k in ['noHist','oldR','prevResidual','prevSignal']],3))
 pd.DataFrame(P,index=f.index).loc[B].to_csv('all_preds_logkg.csv')
 tab=pd.DataFrame({k:metrics(v,B&np.isfinite(v)) for k,v in P.items()},index='MAEln RMSEln biasln factor2 massRatio'.split()).T
 tab.to_csv('all_metrics.csv')
if __name__=='__main__':evaluate()
