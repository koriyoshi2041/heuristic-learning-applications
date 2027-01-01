from period import *
def batches(d):
 t,y,s,g=d.T
 label=np.zeros(len(d),int)
 for j in np.unique(g):
  ix=np.flatnonzero(g==j)
  label[ix]=segment(t[ix],45)+10000*int(j)
 return label
def train(tr,name):
 t,y,e,g=tr.T
 group=batches(tr) if name in ['rule','batch','batch_night'] else g
 jitter='equal' if name=='equal' else np.median(e) if name in ['rule','jitter','robust'] else 0
 w0=W(tr,jitter,name in ['night','batch_night','rule'])
 w=w0.copy()
 for i in range(4 if name in ['robust','rule'] else 1):
  peaks=scan(tr,w,group=group);m=fit(tr,w,peaks[0,0],group)
  r=m['resid'];sigma=max(np.median(e),1.4826*np.median(abs(r-np.median(r))))
  w=w0*np.minimum(1.,1.5*sigma/(abs(r)+1e-12))
 m['peaks']=peaks
 return m
def compare(star,trainset,tests):
 methods=['GLS','equal','night','batch','batch_night','jitter','robust','rule']
 rows=[];waves=[];fitrows=[]
 for name in (['Mayor95'] if star=='51Peg' else [])+methods:
  if name=='Mayor95':m=dict(P=4.2293,K=59.,T=2449797.773,peaks=np.array([[4.2293,np.nan],[np.nan,np.nan]]))
  else:m=train(trainset,name)
  print(star,name,'P,K',round(m['P'],6),round(m['K'],3),flush=True)
  fitrows.append([star,name,len(trainset),m['P'],m['K'],m['T'],*m['peaks'][0,1:],*m['peaks'][1]])
  for dataset,te in tests.items():
   if dataset=='ELODIE':
    n=0;zero=np.median(trainset[:,1]-wave(m,trainset[:,0]))
   else:
    n=5;zero=np.mean(te[:n,1]-wave(m,te[:n,0]))
   shape=np.std(te[:,1]-wave(m,te[:,0]))
   rm,ma,corr=evaluate(m,te[n:],zero)
   rows.append([star,dataset,name,len(te),n,rm,ma,corr,shape,np.std(te[:,1]),np.sqrt(np.mean((te[n:,1]-te[:n,1].mean() if n else te[:,1]-np.median(trainset[:,1]))**2))])
   for j,(t,v,e,g) in enumerate(te):
    waves.append([star,dataset,name,j<n,t,v,e,wave(m,t)+zero])
 return rows,fitrows,waves
def run():
 h=peg();flag=h[:,0]<2449991.5
 allrows=compare('51Peg',h[flag],{'ELODIE':h[~flag],'Keck':peg(4),'Lick':peg(5)})
 a,b=proxima()
 second=compare('Proxima',a,{'PRD':b})
 for k,header,r1,r2 in zip(['scores','params','predictions'],['star,set,method,n,calibration,RMSE,MAE,r,centered_RMSE,flat_centered,flat_RMSE','star,method,n,period,K,T,power,second_period,second_power','star,set,method,is_calibration,JD,v,sigma,prediction'],allrows,second):
  with open(f'results/{k}.csv','w') as f:
   w=csv.writer(f);w.writerow(header.split(','));w.writerows(r1+r2)
if __name__=='__main__':run()
