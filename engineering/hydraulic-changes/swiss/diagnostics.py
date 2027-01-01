from past import *
def boot(delta,groups,n=5000):
 g,ix=np.unique(groups,return_inverse=True)
 rng=np.random.default_rng(1406)
 W=rng.multinomial(len(g),np.ones(len(g))/len(g),n)
 return [len(g),delta.mean(),*np.quantile((W@np.bincount(ix,weights=delta))/(W@np.bincount(ix)),[.025,.975]),np.mean(delta>0)]
rows=[];gap=[];horizon=[];match=[];sw=[]
for loc in ['Albula','Erlenbach','Avancon']:
 d,A,ok,x,y=table(loc)
 j=history(d,1);pair=ok&ok[j]&(j>=0)
 te=~A&pair;tr=A&pair
 static_tr=tr if loc!='Avancon' else ok&A
 b,_=fit(y,x,static_tr);r=y-b;w=lagfit(r,r[j],tr)
 for a in [0,.25,.4,.5,.6,2/3,.7,.75,.8,.9,1,1.1,1.5]:
  yy=y[j]+a*(x-x[j])
  for side,t in [('early',tr),('late',te)]:sw.append([loc,side,a,*score(y[t],yy[t])])
 # On the same support, compare a frozen 2/3 ratio to previous observation and current physics.
 lags=[1,2,3,4,6,8,12,20,28,56] if loc!='Erlenbach' else [1,2,3,4,6,8,12,20,28]
 joint=np.ones(len(d),bool)
 for lag in [1,2,3,4,6,8]:
  k=history(d,lag);joint&=(k>=0)&ok[k]
 for h in lags:
  p=history(d,h);f=~A&ok&ok[p]&(p>=0)
  for cohort,oo in [('all',f),('shared',f&joint)]:
   if h>8 and cohort=='shared': continue
   if sum(oo)<5:continue
   for name,pred in [('static',b),('memory1',b+w*r[p]),('ratio',y[p]+(2/3)*(x-x[p])),('previous',y[p])]:
    gain=abs(y-b)-abs(y-pred)
    horizon.append([loc,h,cohort,name,*score(y[oo],pred[oo]),*boot(gain[oo],d.block.values[oo])])
 P=pd.read_csv('rolling_preds_ln.csv')
 for which in ['fixed','expand5']:
  p=P[(P.site==loc)&(P['mode']==which)]
  assert np.allclose(y[te],p.y)
  targets=['fixed_2_3','increment','change']+(['sat_prev'] if loc=='Erlenbach' else [])
  for ref in targets:
   for name in p.columns[8:]:
    if p[name].isna().any(): continue
    delta=(abs(p[name]-p.y)-abs(p[ref]-p.y)).values
    rows.append([loc,which,ref,name,*boot(delta,p.block.values)])
  if which=='fixed':
   for tag,u in [('all',np.ones(len(p),bool)),('up',p.x-p.xp>=np.log(2)),('down',p.x-p.xp<=-np.log(2)),('middle',abs(p.x-p.xp)<np.log(2)),('top10',p.x>=np.quantile(x[tr],.90))]:
    for name in ['fixed_2_3','memory','increment','change','persist','robust','poly','ARX','static']:
     z=p[u]
     if len(z)>0: gap.append([loc,tag,name,*score(z.y.values,z[name].values)])
  # Compare seasons by randomizing the identity of previous moving-load signals within temporal blocks.
  if which=='fixed':
   fp=p.copy()
   wt=(y[j][te]-b[j][te])
   xp=x[j][te];yp=y[j][te]
   for grp in ['block','month','all']:
    gs=d.block.values[te] if grp=='block' else d.time.dt.to_period('M').astype(str).values[te] if grp=='month' else np.zeros(sum(te))
    codes=pd.factorize(gs)[0]
    perms=np.empty((1500,len(xp)),int)
    rng=np.random.default_rng(438)
    for c in np.unique(codes):
     ii=np.flatnonzero(codes==c)
     perms[:,ii]=ii[rng.random((len(perms),len(ii))).argsort(axis=1)]
    for tag,cur,err in [('memory',b[te],w*wt),('ratio',x[te]*2/3,yp-xp*2/3)]:
     true=abs(y[te]-cur-err).mean()
     e=abs(y[te][None,:]-cur[None,:]-err[perms]).mean(1)
     match.append([loc,grp,tag,true,np.median(e),*np.quantile(e,[.025,.975]),(1+sum(e<=true))/(len(e)+1)])
def save(rc,cols,key):
 o=pd.DataFrame(rc,columns=cols.split());o.to_csv(key+'.csv',index=False);return o
metrics=' n mae rms bias fact2 mass'
ci=' blocks gain low high win'
save(rows,'site scope candidate rival'+ci,'uncertainty')
save(gap,'site regime model'+metrics,'regimes')
save(horizon,'site lag cohort model'+metrics+ci,'horizon')
save(sw,'site stage exponent'+metrics,'sweep')
save(match,'site block model mae median lo hi p','shuffle')
