from update import *
from sat import U
from scipy.optimize import minimize
from scipy.special import log_ndtr
def group_err(data,mask):
 ae=data.sub(y,axis=0).abs().loc[mask]
 by=ae.groupby(sites[mask]).mean()
 return by.groupby(pd.Series(groups[mask],index=sites[mask]).groupby(level=0).first()).mean()
def paired(data,mask,ref,keys,tag):
 a=group_err(data,mask)
 sim=np.random.default_rng(993).integers(len(a),size=(20000,len(a)))
 rec=[]
 for k in keys:
  d=(a[k]-a[ref]).values
  ci=np.percentile(d[sim].mean(axis=1),[2.5,97.5])
  rec.append([tag,ref,k,len(a),mask.sum(),a[ref].mean(),a[k].mean(),d.mean(),*ci,(d>0).sum()])
 return rec
def pair_table():
 d=pd.read_csv('sat_predictions.csv')
 for k in ['R74','R75','R75-scale','R-refit4','Power4','Power8','GB','GB-rel']:d[k]=df[k]
 d['simple']=0*y
 d['nosat']=0*y
 d['R75-shaped']=0*y
 d['softR']=0*y
 d['R75-adjusted']=0*y
 cf=[]
 for j in range(7):
  tr=(df.fold!=j).values;te=~tr
  def simple(b):return P+b[0]+.25*C-np.logaddexp(0,2*(b[1]-U))
  b=least_squares(lambda b:weight[tr]*(simple(b)-y)[tr],[-1,2]).x
  d.loc[te,'simple']=simple(b)[te]
  cf.append([j,*b])
  for k,spec in {'nosat':reg(U,C,o=P),'R75-shaped':reg(T,np.logaddexp(0,-4*U),C,o=F),'softR':reg(U,np.logaddexp(0,-4*U),C,o=P),'R75-adjusted':reg(reck(m2),C,D)}.items():
   b=linear(spec,tr);d.loc[te,k]=(spec[0]+spec[1]@b)[te]
 pd.DataFrame(cf).to_csv('simple_coef.csv',index=False)
 d.to_csv('joint.csv',index=False)
 print(score(d).head(15).round(3))
 rec=[]
 for tag,mask in [('all',Q>0),('gravel',d50>=.002),('sand',d50<.002),('low',U<0),('mid',(U>=0)&(U<1.9)),('high',U>=1.9)]:
  rec+=paired(d,mask,'Ups',['R74','R75','R75-scale','R75-adjusted','R75-shaped','softR','GB','GB-rel','Power4','Power8','Upsd','nosat','simple'],tag)
 d2=pd.read_csv('update_pred.csv')
 mask=(N>=10)&(anchor(A)!=np.arange(len(f)))
 rec+=paired(d2,mask,'Ups-shrink',['Ups','Ups-100','R75-scale-shrink','Power4-shrink','Tq-shrink'],'one')
 tbl=pd.DataFrame(rec,columns='set candidate other groups rows MAE_candidate MAE_other delta ci_low ci_hi wins'.split())
 tbl.to_csv('paired.csv',index=False)
 print(tbl.loc[(tbl.set.isin(['all','one']))|((tbl.set.isin(['gravel','sand','low','high']))&(tbl.other.isin(['R75-scale','nosat','GB-rel'])))].round(4).to_string(index=False))
def identify():
 b=solve(np.arange(len(y)),'Ups')
 print('Ups all',b,np.exp(b))
 print('shrink',latent(form(b,'Ups'),np.arange(len(y))))
 print('gravel refit',solve(d50>=.002,'Ups'))
 print('sand refit',solve(d50<.002,'Ups'))
if __name__=='__main__':pair_table();identify()
