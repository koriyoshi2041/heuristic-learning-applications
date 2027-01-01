"""Quantify effects of stopping sediment input at unchanged discharge. Source Saletti & Hassan 2020."""
import pandas as pd,numpy as np
d=pd.read_csv('SedConc.txt',sep='\t')
d.columns='experiment q inlet frac outlet out_conc in_conc'.split()
d['run'],d['hour']=d.experiment.str.split('_',expand=True).astype(int).values.T
a=d[d.hour==7].set_index('run')
b=d[d.hour==8].set_index('run')
assert (a.q==b.q).all() and (b.inlet==0).all()
w=pd.DataFrame(dict(q=a.q,old_in=a.inlet,new_in=b.inlet,old_out=a.outlet,new_out=b.outlet,fraction=b.outlet/a.outlet))
w['factor']=1/w.fraction
w.to_csv('shutoff.csv')
print(w)
# Enforced mass balance. Does observed upstream supply beat using nominal transport capacity alone?
s=d[d.hour<=7].copy()
s['nominal']=s.hour.map(s[s.run==100].set_index('hour').inlet)
s['lag']=s.groupby('run').outlet.shift(1)
s['lag_corrected']=s.lag*s.nominal/s.groupby('run').nominal.shift(1)
s['balance']=s.inlet-s.outlet
s['net_storage']=s.groupby('run').balance.cumsum()
s.to_csv('feeding.csv',index=False)
s=s[s.hour>1]
for k in ['nominal','lag_corrected','inlet']:
 print(k,abs(np.log(s[k]/s.outlet)).mean())
