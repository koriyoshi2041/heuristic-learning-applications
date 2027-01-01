from stability import *
# SI geometry. g/s/m dry mass. The three hard-threshold laws are censored jointly at the public data support.
depth=tau*R*d84/S
qc=.065*R**1.67*g**.5*d50**1.5*S**-1.12
rateR=1.5*rho*S**1.5*np.maximum(q-qc,0)
omega=1000*q*S
omega0=290*d50**1.5*np.log10(12*depth/d50)
rateB=rho*(.1/(1000*R))*np.maximum((omega-omega0)/.5,0)**1.5*(depth/.1)**(-2/3)*(d50/.0011)**(-.5)
qs0=.26*R**(5/3)*d50**1.5*S**(-7/6)
rateSch=2.5/(1+R)*rho*S**1.5*np.maximum(q-qs0,0)
# Gomez and Soar 2025, Eqs (3), (5), (7), (8a), field branch using the surface median instead of mobile diameters, and estimated depth.
Dstar=d50*(R*g/1e-12)**(1/3)
tc=.3/(1+1.2*Dstar)+.055*(1-np.exp(-.02*Dstar))
x=depth*S/(R*d50)/tc
i_adj=9.741e-8*x**8.083*(1+1.276e-5*x**7.143)**(-.904)
rateGS=.799*i_adj**.906*rho*(R*g*d50**3)**.5
def rev(k,tr):
 if k=='GS-adjusted':
  spec=reg(ln(rateGS))
  return spec[1]@linear(spec,tr)
 if k=='GS-shape':
  spec=reg(ln(x),np.log1p(1.276e-5*x**7.143),C,o=ln(rho*(R*g*d50**3)**.5))
  return spec[0]+spec[1]@linear(spec,tr)
 if k=='Bagnold-no-threshold':
  spec=reg(o=ln(rho*(.1/(1000*R))*(omega/.5)**1.5*(depth/.1)**(-2/3)*(d50/.0011)**(-.5)))
  return spec[0]+spec[1]@linear(spec,tr)
 def form(b):
  if k=='smooth-o':
   return P+b[0]+.5*C-np.logaddexp(0,b[1]+ln(qc/q))
  if k=='smooth-84':
   return P+b[0]+.5*C-np.logaddexp(0,b[1]+ln(qc/q)+1.5*D)
  if k=='smooth-flex':
   return P+b[0]+b[2]*C-np.logaddexp(0,b[3]*(b[1]+ln(qc/q)))
  if k=='smooth-flex84':
   return P+b[0]+b[2]*C-np.logaddexp(0,b[3]*(b[1]+ln(qc/q)+1.5*D))
  if k=='smooth-flat':
   return P+b[0]+.25*C-np.logaddexp(0,b[1]-ln(q/(g*d84**3)**.5))
  if k=='smooth-flexflat':
   return P+b[0]+b[2]*C-np.logaddexp(0,b[3]*(b[1]-ln(q/(g*d84**3)**.5)))
  if k=='smooth-d50':
   return P+b[0]+.25*C-np.logaddexp(0,2*(b[1]-U-3*p*D))
  if k=='smooth-steep':
   return P+b[0]+.5*C-np.logaddexp(0,2*(b[1]-U))
  raise KeyError(k)
 ini=[-1,2]+([.25,1.] if 'flex' in k else [])
 b=least_squares(lambda b:(form(b)-y)[tr]*weight[tr],ini,bounds=([-20,-25]+([-5,0] if len(ini)>2 else []),[20,25]+([5,8] if len(ini)>2 else []))).x
 return form(b)
def main():
 new=pd.read_csv('joint.csv')[['simple','Ups','R75','R75-scale','GB','Power4','GB-rel']]
 for k,h in zip(['Bagnold','Rickenmann','Schoklitsch','GS-proxy'],[rateB,rateR,rateSch,rateGS]):
  print(k,'zeros',sum(h==0))
  new[k]=ln(np.maximum(1.e-150,h))
 for k in ['smooth-o','smooth-84','smooth-flex','smooth-flex84','smooth-flat','smooth-flexflat','smooth-d50','smooth-steep','GS-adjusted','GS-shape','Bagnold-no-threshold']:
  for j in range(7):
   tr=(df.fold!=j).values;te=~tr
   new.loc[te,k]=rev(k,tr)[te]
 new.to_csv('rivals_predictions.csv',index=False)
 mask=(S>.0004)&(S<.2)
 print('Rickenmann scope',sum(mask),len(np.unique(groups[mask])))
 for tag,flt,cut in [('scope',mask,True),('allcut',Q>0,True),('all',Q>0,False)]:
  d=new.clip(lower=ln(.1),upper=ln(401.4)) if cut else new.drop(columns=['Bagnold','Rickenmann','Schoklitsch'])
  e=group_err(d,flt).mean().sort_values()
  print(tag,e.round(4))
  refs=paired(d,flt,'simple',[k for k in d if k!='simple'],tag)
  rr=pd.DataFrame(refs,columns='set candidate other groups rows MAE_candidate MAE_other delta ci_low ci_hi wins'.split())
  rr.to_csv('rivals_'+tag+'.csv',index=False)
if __name__=='__main__':main()
