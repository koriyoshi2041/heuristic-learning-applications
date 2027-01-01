"""Cross-check the two crack-time models and a conditional equilibrium calculation."""
from compare import *
d=calc()
for r in d:
 b,h,s,f,rho=(r[k] for k in ['b','d','ad','fc','rho_percent'])
 rho/=100
 x=200000*rho/(4700*math.sqrt(f))
 k=math.sqrt(x*x+2*x)-x
 z=1-k/3
 B=k*math.sqrt(f)*z*s/(s*s+z*z)
 w=h*r['Vcr']*1000/(b*h)*max(.05,s-1.5)/(200000*rho*z)
 r['arch']=max(r['Vcr'],b*h*.001*1.1951293457553254*B*(f/30)**.5*(3/max(3,s))**8.623762942001722*(250/h)**.25)
 r['path']=r['Vcr']+b*h*.001*3.201645519367499*B/(1+w/.04785156453815934)
 r['P_floor']=max(r['Vcr'],r['Phoeuk_kN']);r['N_floor']=max(r['Vcr'],r['Niwa_kN'])
save('crack_predictions',d)
out=[]
for stage in ['BG','B','G']:
 cases=[r for r in d if r['series'] in stage]
 for m in ['Vcr','arch','path','P_floor','N_floor','cr_plus']:
  err=mean(abs(r[m]/r['Vu']-1) for r in cases)*100
  out.append(dict(stage=stage,model=m,n=len(cases),pct=err,mae=mean(abs(r[m]-r['Vu']) for r in cases),pred_extra=mean(r[m]-r['Vcr'] for r in cases),true_extra=mean(r['extra'] for r in cases)))
save('crack_scores',out)
steel={250:(40,286.5,381),500:(65,506.7,378),1000:(80,794.2,364)}
controls=[]
for r in csv.DictReader((base/'pairs.csv').open()):
 if r['change']!='FG':continue
 D=int(r['d']);dp,A,fy=steel[D]; arm=(D-dp)/(3*D)
 ys=3*A*fy*arm/1000
 delta=float(r['diff_extra'])
 controls.append(dict(d=D,grade=r['grade'],A_mm2=3*A,fy=fy,dp_mm=dp,deltaR_kN=delta,steel_yield_scale_kN=ys,required_fraction=delta/ys,required_stress_MPa=delta/ys*fy))
save('steel',controls)
