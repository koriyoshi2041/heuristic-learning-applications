from flood import *
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
def fit(A):
 h={k:np.log(f[k].values) for k in models}
 for k in models:
  h[k+'_c']=h[k]+np.mean((y-h[k])[A])
  h[k+'_reg']=np.polyval(np.polyfit(h[k][A],y[A],1),h[k])
 co={}
 for name,keys in [('power',''),('powerE','prevQe'),('powerR','ratio'),('peak','Qp'),('peakE','Qp prevQe'),('peakR','Qp ratio'),('peakRE','Qp ratio prevQe'),('start','Qs'),('peakStart','Qs Qp')]:
  h[name],b=learn(keys,A);co[name]=list(b)
 LQ=np.log(f.Qp.to_numpy());LR=np.log(f.prevQe.to_numpy())
 base=integral(1)+2*LQ
 for name,pred in [('volume_peak',base),('volume_peak_E',base-LR),('volume_peak_R',base+.25*np.log(f.ratio.to_numpy())),('power35E',integral(3.5)-LR)]:
  co[name]=[np.mean((y-pred)[A])]
  h[name]=co[name][0]+pred
 for label,add in [('Q',[]),('E',['prevQe']),('R',['prevQe','ratio','prevM','prevSEA'])]:
  X=np.log(f[['Qmean','Qmin','Qp','count','Qs','Qe','gap','prevQp']+add].values)
  for ml,model in [('ridge',make_pipeline(StandardScaler(),Ridge(alpha=10))),('ET',ExtraTreesRegressor(n_estimators=200,min_samples_leaf=4,random_state=120)),('gb',HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=8,l2_regularization=5,random_state=42))]:
   model.fit(X[A],y[A])
   h[ml+label]=model.predict(np.nan_to_num(X))
 return h,co
if __name__=='__main__':
 h,co=fit(A)
 print(pd.DataFrame(co).T if False else {k:np.round(v,3).tolist() for k,v in co.items()})
 tab=pd.DataFrame({k:metrics(v,B) for k,v in h.items()},index='MAEln RMSEln biasln factor2 volumeRatio'.split()).T
 print(tab.round(3).sort_values('MAEln').to_string())
 f.to_csv('events.csv')
 preds=pd.DataFrame(h,index=f.index).loc[B]
 preds.to_csv('pred_logM.csv')
 tab.to_csv('scores.csv')
 pd.DataFrame.from_dict(co,orient='index').to_csv('coeff.csv')
