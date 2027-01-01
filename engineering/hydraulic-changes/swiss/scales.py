import zipfile,io
from past import *
def scale_data(hours):
 with zipfile.ZipFile("Albula.zip") as z: data=z.read('Albula-2016-1min_data/Albula-2016-1min_QbM.csv')
 d=pd.read_csv(io.BytesIO(data),sep=';',encoding='utf-8-sig')
 d.index=pd.to_datetime(d.Date,format='%d.%m.%Y %H:%M')
 for power in [2,3,4,5,6]:d['q'+str(power)]=d.Q**power
 g=d.resample(str(hours)+'h')
 a=pd.DataFrame(dict(y=g.Qb.sum(),X=g.Qbtot.sum(),q=g.Q.mean(),peak=g.Q.max(),n=g.size(),**{'q'+str(p):g['q'+str(p)].mean() for p in [2,3,4,5,6]}))
 a['early']=a.index<'2016-07-01'
 a['good']=(a.n==60*hours)&(a.y>0)&(a.X>0)
 return a
def evaluate(a,h):
 j=np.maximum(0,np.arange(len(a))-1)
 ok=a.good.values
 both=ok&ok[j]&(j<np.arange(len(a)))
 tr=both&a.early.values;te=both&~a.early.values
 assert np.all(np.isfinite(a.y[te]))
 Y=np.log(np.where(ok,a.y,1));X=np.log(np.where(ok,a.X,1))
 q=np.log(np.where(ok,a.q,1))
 dq=q-q[j];dy=Y-Y[j];dx=X-X[j]
 B=fit(Y,X,tr)[0];e=Y-B
 def vel(u):
  coef=lagfit(dy,u,tr)
  return Y[j]+coef*u,coef
 def lad(u):
  rows=tr&(u!=0)
  terms=dy[rows]/u[rows];wt=abs(u[rows]);seq=np.argsort(terms)
  beta=terms[seq[np.searchsorted(wt[seq].cumsum(),.5*sum(wt))]]
  return Y[j]+beta*u,beta
 m={'static':(B,0),'persist':(Y[j],0),'memory':(B+lagfit(e,e[j],tr)*e[j],0),'ratio_2_3':(Y[j]+(2/3)*dx,2/3),'ratio_fit':vel(dx),'ratio_L1':lad(dx),'flow_fit':vel(dq),'flow_L1':lad(dq),'ARX':(fit(Y,np.c_[X,X[j],Y[j]],tr)[0],0),'previous_flow_fit':(fit(Y,np.c_[q,q[j],Y[j]],tr)[0],0)}
 for p in [2,3,4,5,6]:
  logpower=np.log(np.where(ok,a['q'+str(p)],1))
  m['intQ'+str(p)]=vel(logpower-logpower[j])
 peak=np.log(np.where(ok,a.peak,1))
 m['peak_fit']=vel(peak-peak[j])
 m['flow2']=Y[j]+dq*2,2
 m['flow3']=Y[j]+dq*3,3
 m['flow4']=Y[j]+dq*4,4
 m['flow5']=Y[j]+dq*5,5
 m['mean_peak']=fit(dy,np.c_[dq,peak-peak[j]],tr)[0]+Y[j],0
 results=[]
 for label,(pred,coef) in m.items():
  results.append([h,label,tr.sum(),coef,*score(Y[te],pred[te]),*score(Y[tr],pred[tr])[1:3]])
 return results
def state(s):
 d,A,ok,x,y=table(s)
 j=history(d,1)
 good=ok&(j>=0)&ok[j]
 tr=A&good;te=~A&good
 b=fit(y,x,tr)[0];e=y-b
 r=x-x[j];g=lagfit(y-y[j],r,tr)
 rows=[];preds=[]
 def filterstate(z,gain,fade):
  # Sequential forecast first, update only after the current observation.
  state=np.zeros(len(z))
  for i in range(len(z)):
   if j[i]>=0 and ok[j[i]]:
    state[i]=fade*(gain*z[j[i]]+(1-gain)*state[j[i]])
  return state
 for label,base in [('ratio',2*x/3),('increment',g*x),('static',b)]:
  z=y-base
  candidates=[]
  for a in [.1,.25,.5,.75,.9,1]:
   for f in ([.25,.5,.75,.9,1.] if label=='static' else [1.]):
    pred=base+filterstate(z,a,f)
    candidates.append((abs(pred[tr]-y[tr]).mean(),a,f,pred))
  loss,ga,fa,p=min(candidates,key=lambda x:x[0])
  rows.append([s,label,ga,fa,loss,*score(y[te],p[te])])
 return rows
if __name__=='__main__':
 r=pd.DataFrame(sum([evaluate(scale_data(h),h) for h in [1,2,3,4,6,8,12,24]],[]),columns='hours model train exponent n mae rms bias fact2 ratio early_mae early_rms'.split())
 r.to_csv('aggregation.csv',index=False)
 print(r.pivot(index=['hours','train','n'],columns='model',values='mae')[['static','persist','memory','ratio_2_3','ratio_fit','ratio_L1','flow_fit','flow_L1','ARX','mean_peak']].round(3).to_string())
 print(r.query('hours==6').sort_values('mae').round(3).head(8).to_string(index=False))
 tab=pd.DataFrame(sum([state(s) for s in ['Albula','Erlenbach','Avancon']],[]),columns='site model gain fade train_loss n mae rms bias fact2 ratio'.split())
 tab.to_csv('averaging.csv',index=False);print(tab.round(3).to_string(index=False))
