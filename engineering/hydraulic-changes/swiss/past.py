"""Test temporal drift, varying station and changing historic information."""
from dynamics import *
def table(s):
 d=daily() if s=='Avancon' else load(s)
 A=d.early.to_numpy()
 ok=(d.y>0).values&(d.X>0).values
 x=np.log(np.where(ok,d.X,1)); y=np.log(np.where(ok,d.y,1))
 return d,A,ok,x,y
def estimate(d,x,y,j,tr):
 dx=x-x[j];dy=y-y[j]; g=lagfit(dy,dx,tr)
 b=fit(y,x,tr)[0];pr=y[j]-b[j]; w=lagfit(y-b,pr,tr)
 h={'static':b,'persist':y[j],'increment':y[j]+g*dx,'memory':b+w*pr,'fixed_2_3':y[j]+2*dx/3}
 for key,cols in {'ARX':[x,x[j],y[j]],'change':[dx,y[j]],'lastmass':[x,y[j]],'hyst':[x,x[j],y[j],abs(dx)],'symmetric':[dx,abs(dx),y[j]]}.items():
  h[key]=fit(y,np.array(cols).T,tr)[0]
 # robust ARX control
 z=np.c_[x,x[j],y[j]]
 h['robust']=make_pipeline(StandardScaler(),HuberRegressor(max_iter=500)).fit(z[tr],y[tr]).predict(z)
 h['poly']=make_pipeline(StandardScaler(),PolynomialFeatures(degree=2),Ridge(alpha=10)).fit(np.c_[z,dx,pr][tr],y[tr]).predict(np.c_[z,dx,pr])
 # geometric mean of two same-hydraulics estimates formed from the prior mass and current hydraulic forcing
 if 'volume' in d:
  v=np.log(d.volume.to_numpy());p=np.log(d.peak.to_numpy());q=np.log(d.q.to_numpy())
  zv=x-v; c=y-v; dz=zv-zv[j]
  for key,cols,offset in [('conc_d',[dz,c[j]],v),('volpeak',[p,p[j],c[j]],v),('volpeak_all',[p,p[j],c[j],zv,zv[j]],v),('peak_arx',[p,p[j],x,x[j],y[j]],v*0),('mean_change',[q-q[j],c[j]],v),('q_only',[q,q[j],c[j]],v)]:
   h[key]=offset+fit(y-offset,np.array(cols).T,tr)[0]
  h['conc_ratio']=v+c[j]+lagfit(c-c[j],dz,tr)*dz
  h['conc2_3']=v+c[j]+dz*2/3
  def sat(a):return v+a[0]+2*p-np.log1p(np.exp(a[1]+2*p))
  pars=least_squares(lambda a:(y-sat(a))[tr],[0,-2],bounds=([-50,-30],[50,30])).x
  z0=sat(pars);r=y[j]-z0[j];w0=lagfit(y-z0,r,tr)
  h['sat_local']=z0+w0*r
  h['sat_raw']=z0+lagfit(y-z0,y[j]-x[j],tr)*(y[j]-x[j])
  lagx=y[j]-x[j]
  zp=v+2*p+.25*lagx
  km=least_squares(lambda a:(y-(zp+a[0]-np.log1p(np.exp(a[1]+2*p))))[tr],[0,-2],bounds=([-50,-30],[50,30])).x
  h['sat_prev']=zp+km[0]-np.log1p(np.exp(km[1]+2*p))
  # Include the same hydraulic information under linear regression and quadratic ridge.
  feat=np.c_[v,p,lagx]
  h['linear3']=fit(y,feat,tr)[0]
  h['quad3']=make_pipeline(StandardScaler(),PolynomialFeatures(degree=2),Ridge(alpha=10)).fit(feat[tr],y[tr]).predict(feat)
  h['peakgate']=b+shrink(y-b,pr,tr,abs(p-p[j]))[0]
 return h,g
def runs(s):
 d,A,ok,x,y=table(s);j=history(d,1)
 pair=ok&ok[j]&(j>=0)
 test=pair&~A
 h,g=estimate(d,x,y,j,pair&A)
 rows=[];preds=[];rev=[]
 def put(tag,v,which):
  for k,u in v.items():
   rows.append([s,tag,k,*score(y[which],u[which]),np.mean(abs(np.exp(u[which])-np.exp(y[which])))])
 put('fixed',h,test)
 tests=np.where(test)[0]
 # Expanding fit, 5 consecutive blocks, coefficients never use the evaluated block
 rolling={k:np.full(len(d),np.nan) for k in h}
 for seq in np.array_split(tests,5):
  tr=(np.arange(len(d))<seq[0])&pair
  a,b=estimate(d,x,y,j,tr)
  for k,v in a.items():rolling[k][seq]=v[seq]
  rev.append([s,str(d.time.iloc[seq[0]]),tr.sum(),seq.size,b])
 put('expand5',rolling,test)
 # separate results at smaller and higher flow, threshold from train
 med=np.median(x[pair&A]); put('low',h,test&(x<=med)); put('high',h,test&(x>med))
 # stability under differing starting years; targets overlap
 for part in [.35,.5,.65,.8]:
  cut=int(len(d)*part); tr=pair&(np.arange(len(d))<cut);te=pair&~tr
  a,_=estimate(d,x,y,j,tr)
  put('start'+str(part),a,te)
 for name,models in [('fixed',h),('expand5',rolling)]:
  preds.append(pd.DataFrame(dict(site=s,mode=name,time=d.time,block=d.block,y=y,x=x,yp=y[j],xp=x[j],**models))[test])
 return rows,pd.concat(preds),rev
if __name__=='__main__':
 rows,pred,rev=zip(*(runs(s) for s in ['Albula','Erlenbach','Avancon']))
 a=pd.DataFrame(sum(rows,[]),columns='site scope model n MAE RMSE bias factor2 mass abs_kg'.split())
 a.to_csv('rolling.csv',index=False)
 pd.concat(pred,ignore_index=True).to_csv('rolling_preds_ln.csv',index=False)
 pd.DataFrame(sum(rev,[]),columns='site start train n slope'.split()).to_csv('rolling_coef.csv',index=False)
 print(a[a.scope.isin(['fixed','expand5'])].pivot(index='model',columns=['site','scope'],values='MAE').round(3).to_string())
