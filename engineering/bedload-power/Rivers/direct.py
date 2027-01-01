from stability import *
def main():
 tr=np.setdiff1d(np.arange(len(Q)),idx)
 te=idx
 print('test',len(te),'sites',len(set(sites[te])),'seen in train',len(set(sites[te])&set(sites[tr])),sum(np.isin(sites[te],sites[tr])))
 assert not set(te)&set(tr)
 def gb(features):
  return HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=12,l2_regularization=5,random_state=2026).fit(features[tr],y[tr]).predict(features[te])
 d=pd.DataFrame({
 'ANN-published':ln(t.ANN),'R-published':ln(t.Recking),'R75':reck(m2)[te],
 'R75-scale':pred('R75-scale',tr,te)[0],'simple':simple_fit(tr)[0][te],
 'GB':gb(features),'GB-raw':gb(design(H,G,C,ln(d16),ln(d50),ln(d84),ln(d90)))})
 mae=(d.sub(y[te],axis=0)).abs().mean()
 print(mae);mae.to_csv('direct_row.csv')
 d.insert(0,'idx',t['sample']);d.to_csv('direct_pred.csv',index=False)
 l=pd.read_csv('elasticity_partial.csv').set_index('site')
 h=pd.read_csv('elasticity_high.csv').set_index('site')
 print('matched',l.index.intersection(h.index).tolist())
 print('matched groups',sorted(set(l.group)&set(h.group)))
 for s in set(sites[U<0])&set(sites[U>=1.9]):
  print(s,np.sum((sites==s)&(U<0)),np.sum((sites==s)&(U>=1.9)))
 # One concrete record near each model's median absolute error.
 z=pd.read_csv('joint.csv')
 e=(z.simple-y).abs();b=(z.R75-y).abs()
 for label,mask in [('low',U<0),('mid',(U>=0)&(U<1.9)),('high',U>=1.9)]:
  ii=(abs(e-np.median(e[mask]))+abs(b-np.median(b[mask]))).where(mask).idxmin()
  print(label,ii,f.iloc[ii].to_dict(),np.exp(U[ii]),np.exp(z.simple[ii]),np.exp(z.R75[ii]),np.exp(z['R75-scale'][ii]))
if __name__=='__main__':main()
