from verify import *
def audit():
 metrics=pd.read_csv('metrics.csv')
 out=[]
 for k in ['Pinos','block5','block15','block30','closed','rawQ1','processedQ1','rawQ5','processedQ5']:
  d=pd.read_csv(k+'.csv')
  t=d.loc[d.test]
  print(k,len(t),t.M.eq(t.prevM).sum())
  assert (d.prevrow<d.row).all()
  names=['static','twoStep','persistence','prevOnly','ARX','delta','delta3','quad','joint']
  err=(np.log(t[names]).sub(np.log(t.M),axis=0)).abs()
  days=err.groupby(t.day).sum()
  cnt=t.groupby('day').size()
  m=days.shape[0]
  w=np.random.default_rng(77).multinomial(m,[1/m]*m,10000)
  for j in ['twoStep','delta3','delta']:
   for b in ['static','persistence','ARX','joint','quad','prevOnly']:
    dd=days[b]-days[j]
    out.append([k,j,b,len(t),m,(dd>0).sum(),dd.sum()/len(t),*np.percentile(w@dd.values/(w@cnt.values),[2.5,97.5])])
  if k=='Pinos':
   print(err.groupby(t.M.eq(t.prevM)).mean().round(3).to_string())
   err.groupby(t.day).mean().to_csv('daily.csv')
 cols='set model baseline n days wins improvement low high'.split()
 o=pd.DataFrame(out,columns=cols);o.to_csv('paired.csv',index=False)
 print(o.loc[o.set.isin(['block5','block15'])&o.model.eq('delta3')].round(3).to_string(index=False))
 print('Eshtemoa',len(e),e.iloc[511:].q_s_median.eq(0).sum())
 for day,h in full[(full.bflux_avg>0)&(full.shearstress>=3)].groupby('date'):
  i=p[p.date.eq(day)&p.bflux_avg.notna()]
  assert np.all(h.datetime_utc.diff().dropna().eq(pd.Timedelta(minutes=1)))
  print(day,len(h),sum(np.isclose(h.bflux_avg,i.bflux_avg)),sum(np.isclose(h.shearstress,i.shearstress)))
 print(metrics.loc[metrics.set.str.startswith(('Pinos','block5','block15','block30'))&metrics.model.isin(['delta','delta3','twoStep']),['set','model','train','test','c0','c1','c2','massratio']].round(4).to_string(index=False))
if __name__=='__main__':audit()
