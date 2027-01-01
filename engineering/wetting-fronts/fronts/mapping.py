"""Exploratory readout test, designed after seeing Lee and Anderson scores. No use of current heat flux to predict T."""
from recovery import *
from collections import defaultdict
def prediction(P,B,qp,qb,u,power=2.):
 # q(T)^(-1) is linear between its two given endpoints. H(T)=q(T)/T.
 slope=(1/qp-1/qb)/(P-B)
 intercept=1/qb-slope*B
 hp=qp/P;hb=qb/B
 def eta(z):
  t=B+(P-B)*z
  return (hb-1/(intercept*t+slope*t*t))/(hb-hp)
 f=eta(.5)**(u**power)
 H=hb-(hb-hp)*f
 T=2/H/(intercept+np.sqrt(intercept**2+4*slope/H))
 return (T-B)/(P-B),(log(eta(.1))/log(eta(.5)))**(1/power)
rows=[];pred=[]
def assess(group,name,P,B,z,u,q0=1,q1=1):
 if B<=0:return
 for tag,(a,r) in dict(temperatureU=(law(u,'U'),closed()['U']),temperatureG=(law(u,'G'),closed()['G']),parallelU=prediction(P,B,1,1,u),parallelC=prediction(P,B,1,1,u,3),**({'parallelFeedbackU':prediction(P,B,q0,q1,u)} if q0!=q1 else {})).items():
  rows.append([group,name,tag,P,B,len(u),r,np.mean(abs(z-a))])
  pred.extend([group,name,tag,t,zz,aa] for t,zz,aa in zip(u,z,a))
for i,T,Q,Ti,Qi in traces():
 B=np.median(T[-20:])
 z=norm(T,B);half,full=stats(z);u=np.arange(len(z))/half
 mask=(u>1)&(u<=3)
 assess('Lee',i,T[0],B,z[mask],u[mask],Q[0],np.median(Q[-20:]))
p=defaultdict(list)
for r in csv.DictReader(open('pointwise.csv')):
 if r['typ']=='flow':p[r['case']].append([float(r['u']),float(r['z'])])
for r in csv.DictReader(open('screen.csv')):
 if r['typ']=='flow' and r['case'] in p:
  u,z=np.array(p[r['case']]).T
  # Reference temperatures in deg C. Use nominal inlet saturation for an approximate superheat.
  ref=20.0
  assess(r['group'],r['case'],float(r['peak'])-ref,float(r['baseline'])-ref,z,u)
save('map.csv','group name model P B n predicted_ratio error',rows)
save('map_curves.csv','group name model u z estimate',pred)
for g in ['Lee','38','52']:
 for k in sorted(set(i[2] for i in rows)):
  rr=[i for i in rows if i[0]==g and i[2]==k]
  if rr:print(g,k,len(rr),np.round(np.mean([i[-1] for i in rr]),4),np.round([i[-2] for i in rr],3))
