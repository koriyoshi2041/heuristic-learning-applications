from lag import *
import io,zipfile,hashlib,subprocess
from scipy.io import loadmat
from scipy.optimize import least_squares
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge,HuberRegressor
from sklearn.preprocessing import StandardScaler,PolynomialFeatures
def daily():
 p=Path('6.zip')
 if not p.exists():subprocess.run(['curl','-fsSL','--retry','3','https://www.envidat.ch/dataset/0387b6bb-a4f8-4e0d-87e0-6eff063422bd/resource/3e8ee124-0947-4d2a-aa1a-2fef979f838d/download/avancon-de-nant-hydrol-drivers.zip','-o',str(p)],check=True)
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='970462ead22f6fd081f6675b0e4dfec9da7d5eb6015cf58167c81eee4428268c'
 with zipfile.ZipFile(p) as f:
  def get(name):
   obj=loadmat(io.BytesIO(f.read(next(p for p in f.namelist() if p.endswith('/Fig5/'+name+'.mat')))),squeeze_me=True)
   return next(obj[k] for k in obj if not k.startswith('_'))
  d=pd.DataFrame(dict(y=get('mass_day'),X=get('Wtot_day'),time=pd.date_range('2016-01-01','2020-12-31')))
 d['series']='AV';d['early']=np.arange(len(d))<len(d)//2
 d['step']=np.arange(len(d));d['block']=d.step//14
 return d
def innovations(s):
 d=daily() if s=='Avancon' else load(s)
 j=history(d,1);a=d.early.values
 ok=(d.y>0).values&(d.X>0).values
 both=ok&ok[j]&(j>=0)
 tr=both&a;te=both&~a
 X=np.log(np.where(ok,d.X,1));Y=np.log(np.where(ok,d.y,1))
 train=(ok&a if s=='Avancon' else tr)
 B,(c,b)=fit(Y,X,train)
 e=Y-B;prior=e[j];delta=X-X[j]
 w=lagfit(e,prior,tr)
 h={'static':B,'memory':B+w*prior,'persist':Y[j]}
 pars=dict(static=[c,b],memory=[w])
 for name,arr in [('arx',[X,X[j],Y[j]]),('change',[delta,Y[j]]),('trend',[delta,Y[j],abs(delta)]),('hyst',[X,X[j],Y[j],abs(delta)]),('flowOnly',[X,X[j]]),('previousOnly',[Y[j]]),('lastmass',[X,Y[j]])]:
  h[name],pars[name]=fit(Y,np.array(arr).T,tr)
 # Two time scales. Forward transfer uses the previous measured mass and a within-pair slope.
 dy=Y-Y[j];fast=lagfit(dy,delta,tr)
 for tag,vel in [('fast',fast),('staticSlope',b)]:
  u=Y[j]+vel*delta-B
  coef=lagfit(e,u,tr)
  h[tag]=B+coef*u;pars[tag]=[coef,vel]
  for cost,val in [('abs',abs(delta)),('up',np.maximum(0,delta)),('down',np.maximum(0,-delta))]:
   p,aa,kk=shrink(e,u,tr,val)
   h[tag+'_'+cost]=B+p;pars[tag+'_'+cost]=[aa,kk,vel]
 u=Y[j]+fast*delta
 h['increment']=u;pars['increment']=[fast]
 for typ,F in [('base',np.c_[X,X[j],Y[j]]),('extra',np.c_[X,X[j],Y[j],delta,prior])]:
  for alg,model in [('quadratic',make_pipeline(StandardScaler(),PolynomialFeatures(degree=2),Ridge(alpha=10))),('robust',make_pipeline(StandardScaler(),HuberRegressor(max_iter=500))),('tree',ExtraTreesRegressor(n_estimators=100,max_features=1.,min_samples_leaf=4,random_state=123)),('boost',HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=8,min_samples_leaf=10,random_state=78))]:
   h[alg+'_'+typ]=model.fit(F[tr],Y[tr]).predict(F)
 if s!='Avancon':
  P=np.log(d.peak.to_numpy())
  D=np.abs(P-P[j])
  pp,aa,kk=shrink(e,prior,tr,D)
  h['peakgate']=B+pp;pars['peakgate']=[aa,kk]
  z=np.c_[X,X[j],Y[j],P,P[j]]
  h['peakARX'],pars['peakARX']=fit(Y,z,tr)
  h['peakquad']=make_pipeline(StandardScaler(),PolynomialFeatures(degree=2),Ridge(alpha=10)).fit(z[tr],Y[tr]).predict(z)
  h['peakChange'],pars['peakChange']=fit(Y,np.c_[X,X[j],Y[j],D,prior*D],tr)
  h['peakBoost']=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=8,min_samples_leaf=10,random_state=78).fit(z[tr],Y[tr]).predict(z)
 for key,vec in h.items():
  assert np.all(np.isfinite(vec[te])),key
 dd=pd.DataFrame(dict(site=s,time=d.time,block=d.block,X=X,Y=Y,prevX=X[j],prevY=Y[j],**h))[te]
 return [[s,k,*score(Y[te],z[te])] for k,z in h.items()],dd,[[s,name,*co] for name,co in pars.items()]
if __name__=='__main__':
 tabs,details,paras=zip(*(innovations(s) for s in ['Albula','Erlenbach','Avancon']))
 t=pd.DataFrame(sum(tabs,[]),columns='site model n MAE RMSE bias factor2 mass'.split())
 print(t.pivot(index='model',columns='site',values='MAE').round(3).to_string())
 t.to_csv('comparison.csv',index=False)
 pd.concat(details,ignore_index=True).to_csv('dynamics_preds_ln.csv',index=False)
 pd.DataFrame(sum(paras,[])).to_csv('estimates.csv',index=False,header=False)
