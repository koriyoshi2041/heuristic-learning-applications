from stability import *
def main():
 tab=[]
 for seed in range(10):
  out=pd.DataFrame(columns=['simple','R75-scale','GB','GB-rel','Power4'],index=f.index,dtype=float)
  for tr,te in GroupKFold(7,shuffle=True,random_state=seed).split(Q,groups=groups):
   assert not set(groups[tr])&set(groups[te])
   out.loc[te,'simple']=simple_fit(tr)[0][te]
   for k in out.columns[1:]:
    out.loc[te,k]=pred(k,tr,te)[0]
  score0=group_err(out,Q>0).mean()
  tab.append(score0)
  print(seed,score0.round(5).to_dict(),flush=True)
  pd.DataFrame(tab).to_csv('repeated.csv',index_label='seed')
 print(pd.DataFrame(tab).describe())
if __name__=='__main__':main()
