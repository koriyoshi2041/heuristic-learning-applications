from stability import *
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
def main():
 d=pd.read_csv('joint.csv')[['simple','Ups','R75','R75-scale','GB','GB-rel','Power4']]
 d['R74']=df['R74']
 raw=design(H,G,C,ln(d16),ln(d50),ln(d84),ln(d90))
 for tr,te in GroupKFold(7).split(Q,groups=groups):
  x=StandardScaler().fit(raw[tr]).transform(raw)
  mlp=MLPRegressor(hidden_layer_sizes=(64,64),max_iter=180,early_stopping=True,random_state=666)
  d.loc[te,'MLP']=mlp.fit(x[tr],y[tr],sample_weight=weight[tr]**2*50).predict(x[te])
  for k,features0 in [('GB4',design(H,G,C,K,U,T,reck(m2))),('GBraw',raw)]:
   gb0=HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=12,l2_regularization=5,random_state=2026)
   d.loc[te,k]=gb0.fit(features0[tr],y[tr],sample_weight=weight[tr]**2*50).predict(features0[te])
  d.loc[te,'simple_anchor']=latent(simple_fit(tr)[0],tr)
 data=pd.read_csv('all_anchor_groups.csv')
 boot=np.random.default_rng(109).integers(0,len(data),size=(20000,len(data)))
 for key in ['simple-none','simple-full','R75-scale-adj']:
  e=(data[key]-data['simple-adj']).values
  print(key,e.mean(),np.percentile(e[boot].mean(1),[2.5,97.5]),sum(e>0))
 print(score(d.drop(columns=['simple_anchor'])).round(4))
 hh=d.drop(columns=['simple_anchor'])
 baseline=group_err(hh,Q>0);baseline.to_csv('by_group.csv')
 scores=score(hh);scores.to_csv('final.csv')
 pd.concat([df[['idx','site','group','fold','y']],pd.DataFrame({'r':np.exp(U)}),d],axis=1).to_csv('audit.csv',index=False,float_format='%.9g')
 for k in ['GB4','GBraw','MLP']:
  print(paired(hh,Q>0,'simple',[k],'all'))
if __name__=='__main__':main()
