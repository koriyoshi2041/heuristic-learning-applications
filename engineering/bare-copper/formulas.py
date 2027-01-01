"""Research estimates. SI water flow and sediment units, beam units mm / MPa / kN, surface heat flux kW/m2."""
from math import log,exp,sqrt
from statistics import median

def sediment(flow,history,beta,day_weight=None):
    """At Otemma use history={6:(Q,M),12:(Q,M),24:(Q,M),48:(Q,M)}. Q is six-hour mean, M is total mass.
    With a day_weight, only the 6- and 24-hour records are required. Keep to active states and consistent units."""
    lag=(6,24) if day_weight is not None else (6,12,24,48)
    if flow<=0 or any(min(history[h])<=0 for h in lag):raise ValueError('Positive flow and active mass are required.')
    z=[log(history[h][1])+beta*log(flow/history[h][0]) for h in lag]
    if day_weight is None:return exp(median(z))
    if not 0<=day_weight<=1:raise ValueError('day_weight outside [0,1]')
    return exp((1-day_weight)*z[0]+day_weight*z[1])

def peak_after_crack(b,d,a,rho_percent,fc,Vcr,compression_percent=0.,depth_top=0.,Es_top=200000.):
    """Nominal estimate for slender unstirruped beams. Percent inputs, mm, MPa, measured crack shear in kN."""
    if min(b,d,a,fc,rho_percent,Vcr,Es_top)<=0 or not 0<=depth_top<d or compression_percent<0:
        raise ValueError('Invalid section or load')
    if compression_percent and not depth_top:raise ValueError('Top steel depth is required')
    s=a/d
    if s<2.5: raise ValueError('Outside the slender-beam comparison')
    E=4700*sqrt(fc);u=rho_percent/100*200000/E
    v=compression_percent/100*(Es_top/E-1);delta=depth_top/d
    k=sqrt((u+v)**2+2*(u+v*delta))-u-v
    if k<=delta:k=sqrt(u*u+2*u)-u;v=0
    r=2*v*(k-delta)/k**2
    z=1-(k/3+r*delta)/(1+r)
    B=k*(1+r)*sqrt(fc)*z*s/(s*s+z*z)
    Varch=b*d/1000*1.1951293457553254*B*sqrt(fc/30)*(3/max(3,s))**8.623762942001722*(250/d)**.25
    return max(Vcr,Varch)

def bare_copper(q,calibration):
    """Use (heat flux in kW/m², wall superheat in K) pairs from the same bare copper surface."""
    if q<=500 or not calibration or not all(150<=v<=500 and y>0 for v,y in calibration):raise ValueError('Calibration range is 150–500 kW/m², evaluation above 500.')
    A=sum(y*sqrt(v/1000+.2) for v,y in calibration)/sum(v/1000+.2 for v,y in calibration)
    return A*sqrt(q/1000+.2)

def oxide_contrast(q,calibration):
    """Signed wall-superheat difference, oxide minus copper. q in kW/m². Use matched flux and structure."""
    if q<=0 or len(calibration)<2:raise ValueError('At least two calibration points required')
    x=sum(v for v,y in calibration)/len(calibration)
    y=sum(z for v,z in calibration)/len(calibration)
    var=sum((v-x)**2 for v,z in calibration)
    if var==0:raise ValueError('Distinct flux levels required')
    slope=sum((v-x)*(z-y) for v,z in calibration)/var
    return y+slope*(q-x)
