import os,openpyxl,numpy as np,pandas as pd,json,re,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def paper():
 f=next(Path('data').glob('*ESM3_*.xlsx'));s=openpyxl.load_workbook(f,data_only=True).active
 d=pd.DataFrame(list(s.values)[2:],columns=['year','Y','CNN','SINTEX']).set_index('year').loc[1984:2017].astype(float)
 assert np.isfinite(d.values).all() and len(d)==34
 return d
def inputs():
 d={}
 for path in Path('data').glob('*.dat'):
  vals={}
  for line in path.read_text().splitlines():
   row=line.split()
   if len(row)==3 and re.fullmatch('[12][0-9]{5}',row[0]):
    vals[pd.Period(row[0][:4]+'-'+row[0][4:],freq='M')]=float(row[1])/(1e14 if path.name.startswith('wwv') else 1)
  d[path.stem]=vals
 sst={}
 for row in Path('data/ersst.txt').read_text().splitlines():
  z=row.split()
  if len(z)==13 and z[0].isdigit():
   for j,q in enumerate(z[1:]):
    if float(q)>-90:sst[pd.Period(year=int(z[0]),month=j+1,freq='M')]=float(q)
 d['SST']=sst
 frame=pd.DataFrame(d).sort_index().loc['1980-01':'2025-12'].astype(float)
 assert np.isfinite(frame.values).all()
 # Fixed pre-test month means, estimated through 1999 only.
 base=frame.loc[:'1999-12'].groupby(lambda p:p.month).mean()
 return frame.subtract(base.loc[frame.index.month].set_axis(frame.index))
def predictors():
 x=inputs();F=[]
 for y in range(1984,2026):
  p=pd.Period(year=y-1,month=7,freq='M');row={}
  for k in x:
   for label,off in [('MJJ',0),('FMA',3),('NDJ',6),('ASO',9),('MJJ2',12),('NDJ2',18)]:
    window=x[k].loc[p-off-2:p-off]
    assert len(window)==3 and window.index.max()<=p
    row[k+'_'+label]=window.mean()
  F.append(row)
 return pd.DataFrame(F,index=pd.Index(range(1984,2026),name='year'))
def main():
 d=paper().join(predictors()).loc[:1999]
 d.to_csv('results/development.csv');print(d[['Y','CNN','SINTEX','SST_MJJ','t300_MJJ','t300_west_MJJ','t300_east_MJJ']].round(2).to_string())
 for k in ['SST','t300','t300_west','t300_east','wwv','wwv_west','wwv_east']:
  print(k,' '.join('%s:%.2f'%(a,d['Y'].corr(d[k+'_'+a])) for a in ['MJJ','FMA','NDJ','ASO','MJJ2','NDJ2']))
 for k in ['CNN','SINTEX']:print(k,d[k].corr(d.Y),np.mean((d[k]-d.Y)**2)**.5)
if __name__=='__main__':main()
