from lag import *
d=load('Erlenbach')
d=d[d.series=='B'].reset_index(drop=True)
j=history(d,1)
x=np.log(d.X.values)
t=(j>=0)&(d.block.values<2010);v=(j>=0)&~t
print('split',t.sum(),v.sum())
data=[];out=[];checks=[]
rng=np.random.default_rng(327)
g=d.groupby(['block','cal']).ngroup().values[v]
years=d.block.values[v]
# shuffle within groups, keep block membership fixed
def perm_ix(g,n):
 a=np.empty((n,len(g)),int)
 for u in np.unique(g):
  ii=np.where(g==u)[0]
  a[:,ii]=ii[rng.random((n,len(ii))).argsort(axis=1)]
 return a
ix=perm_ix(g,2500);iy=perm_ix(years,2500)
id0=np.flatnonzero(v)
blocks,inv=np.unique(years,return_inverse=True)
draw=rng.multinomial(len(blocks),np.ones(len(blocks))/len(blocks),10000)
den=draw@np.bincount(inv)
for yname,sname in [('y','y'),('raw','raw'),('GP8','GP8'),('GP9','GP9'),('GP8','GP9'),('GP9','GP8'),('left','right'),('right','left')]:
 d['left']=d.GP6+d.GP7+d.GP8;d['right']=d.GP9+d.GP10
 y=np.log(d[yname].values);s=np.log(d[sname].values)
 base,_=fit(y,x,t);base2,_=fit(s,x,t)
 r=(s-base2)[j]
 w=lagfit(y-base,r,t)
 pp=base+w*r
 ar=fit(y,np.c_[x,x[j],s[j]],t)[0]
 no=abs(y[v]-base[v]);yes=abs(y[v]-pp[v])
 gain=no-yes
 bound=np.quantile((draw@np.bincount(inv,weights=gain))/den,[.025,.975])
 for tag,ii in [('same year & calibration',ix),('same year',iy)]:
  null=abs((y-base)[v][None,:]-w*r[v][ii]).mean(axis=1)
  checks.append([yname,sname,tag,yes.mean(),np.median(null),*np.quantile(null,[.025,.975]),(1+(null<=yes.mean()).sum())/(1+len(null))])
 for scope,ok in [('all',v),('same_cal',v&(d.cal.values==d.cal.values[j])),('new_cal',v&(d.cal.values!=d.cal.values[j]))]:
  out.append([yname,sname,scope,ok.sum(),w,abs(y[ok]-base[ok]).mean(),abs(y[ok]-pp[ok]).mean(),abs(y[ok]-ar[ok]).mean(),np.mean(abs(y[ok]-base[ok])>abs(y[ok]-pp[ok])),*(bound if scope=='all' else [np.nan]*2)])
 for k in id0:
  data.append([yname,sname,d.at[k,'time'],d.at[j[k],'time'],y[k],base[k],pp[k],ar[k],r[k],g[k-id0[0]]])
tab=pd.DataFrame(out,columns='target source scope n lambda baseline memory ARX win lo hi'.split())
null=pd.DataFrame(checks,columns='target source control obs null50 null025 null975 p'.split())
tab.to_csv('sensor_scores.csv',index=False)
null.to_csv('sensor_shuffle.csv',index=False)
pd.DataFrame(data,columns='target source time prev y static memory ARX prev_error block'.split()).to_csv('sensor_preds_ln.csv',index=False)
print(tab.query('scope=="all" or (target==source and target in ["y","raw"])').round(3).to_string(index=False))
print(null.iloc[::2].round(4).to_string(index=False))
