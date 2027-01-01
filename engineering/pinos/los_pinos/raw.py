from benchmark import *
def raw_data():
 d=hydro().copy()
 d=d.sort_values('datetime_utc').reset_index(drop=True)
 pieces=[]
 for key in ['Left','Center','Right']:
  x=pd.concat([pd.read_csv(io.BytesIO(zh.read(k)),parse_dates=['datetime_utc']) for k in zh.namelist() if k.endswith('_'+key+'FloodData.csv') and '__MACOSX' not in k]).sort_values('datetime_utc').reset_index(drop=True)
  x['diff']=x.groupby('date').drymass.diff()/(.11*60)
  y=x.set_index('datetime_utc').loc[d.datetime_utc].reset_index()
  print('instrument',key,len(y),y.bflux_raw.isna().sum(),y.bflux.isna().sum(),np.max(np.abs(y.bflux_raw-y['diff'])),np.isclose(y.bflux_raw,y['diff']).mean())
  d[key]=y.bflux_raw
  d[key+'_proc']=y.bflux
  d[key+'_D']=y.drymass
  d[key+'_threshold']=y.threshold_index
 w=np.array([7,5,7])/19
 d['Mraw']=d[['Left','Center','Right']].values@w
 assert np.allclose(d.M,d[['Left_proc','Center_proc','Right_proc']].values@w)
 print("average checks",np.isclose(d.M,d[["Left_proc","Center_proc","Right_proc"]].mean(axis=1)).mean(), np.linalg.lstsq(d[["Left_proc","Center_proc","Right_proc"]].values,d.M.values,rcond=None)[0])
 print('raw distribution',d.Mraw.describe(),sum(d.Mraw.le(0)))
 d.to_csv('timestamp_sources.csv',index=False)
 return d
def raw_pairs(d,n,input='discharge',kind='raw'):
 v=d.copy()
 v['X']=v[input];v['M']=v.Mraw
 a=blocks(v,n)
 a['processed']=blocks(d,n).M
 print(n,'exclusions',a.M.le(0).sum(),len(a))
 if kind=='processed':a.M=a.processed
 a['prevX']=a.groupby('run').X.shift()
 a['prevM']=a.groupby('run').M.shift()
 a['prevrow']=a.groupby('run').row.shift()
 raw=blocks(v,n)
 prev_raw=raw.groupby('run').M.shift()
 keep=raw.M.gt(0)&prev_raw.gt(0)
 return a[keep].copy().reset_index(drop=True)
def main():
 d=raw_data()
 records=[]
 for inp,key in [('discharge','Q'),('shearstress','S')]:
  for n in [1,3,5]:
   for kind in ['raw','processed']:
    h=raw_pairs(d,n,inp,kind)
    records+=models(h,kind+key+str(n))
 out=pd.DataFrame(records,columns='set model train test days MAEln dayMAE massratio low high c0 c1 c2 c3'.split())
 out.to_csv('raw_metrics.csv',index=False)
 print(out.pivot(index='set',columns='model',values='MAEln').round(3).to_string())
 print(out[out.model=='twoStep'].round(3).to_string(index=False))
if __name__=='__main__':main()
