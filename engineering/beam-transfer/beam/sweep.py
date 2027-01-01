import csv,itertools,time
from fem import *
baseline=dict(h=25,step_mm=.10,L=50,foot=850,shrink=612,lt=120,defect=0,interlock=1.,Gf=.231,K0=1600,slip0=.10,last=9.)
cases={}
def add(code,**kw):cases[code]={**baseline,**kw}
add('primary')
for a,b in itertools.product([612,-28],[0,.5,1.]):
 if (a,b)!=(612,1):add(f'sh{a}_i{b}',shrink=a,interlock=b)
for x in [0,25,75,125,180]:add(f'L{x}',L=x)
for key,seq in dict(defect=[60,160],lt=[60,220],foot=[650,1050],K0=[800,3200],Gf=[.13,.3],slip0=[.05,.2],shrink=[0,310]).items():
 for z in seq:add(f'{key}{z}',**{key:z})
for h in [50,35,18,12.5]:add(f'mesh{h}',h=h)
for dt in [.2,.05,.025]:add(f'step{dt}',step_mm=dt)
for label in ['high','low']:
 for top in [False,True]:
  # Inverse reading of the known group's mean zero-load bottom strain, separate from the common eigenstrain interventions.
  target={(False,'high'):310,(True,'high'):316,(False,'low'):73,(True,'low'):57.5}[top,label]
  z=run(**(baseline|dict(shrink=100,last=0)),top=top)[0][0]['pre_bar']*1e6/Es
  add('matched_'+label+str(int(top)),shrink=-target*100/z)
for eps in [1.e-7,1.e-9]:add(f'null{eps}',interlock=0.,eps=eps)
def go():
 results=[];record=[];errors=[];t0=time.time();profiles=[]
 for label,i in cases.items():
  for top in (0,1):
   if label.startswith("matched") and int(label[-1])!=top:continue
   kw=i|dict(top=top,eps=i.get("eps",1e-8))
   try:
    s,p=run(**kw)
    M=mesh(kw['h'],top,kw['L'],kw['foot'],kw['lt'])
    j=np.argmax([q['V'] for q in s]);b=s[j].copy()
    j0=next((i for i,u in enumerate(s) if i>0 and u['V']<s[i-1]['V']),j+1)-1
    u0=next((i for i,u in enumerate(s) if u['damage']>s[0]['damage']+.0001),0)
    lo=min([a['V'] for a in s[j0:max(j,j0)+1]])
    e=dict(label=label.rstrip('01') if label.startswith('matched') else label,**kw,nelem=M.nelem,nodes=M.nodes,sym_err=M.sym,compat=M.compat,peak_idx=j,is_edge=j==len(s)-1,
           pre_micro=b['pre_bar']/Es*1e6,first_peak=s[j0]['V'],damage_at=s[u0]['V'],first_min=lo,
           max_balance=max(a['balance'] for a in s),max_support=max(a['support'] for a in s),max_residual=max(a['residual'] for a in s),
           comp_to_peak=max(a['max_comp'] for a in s[:j+1]),steel_to_peak=max(a['axial_max'] for a in s[:j+1]),
           max_iters=max(a['imax'] for a in s),**b)
    results.append(e)
    record.extend([dict(label=e["label"],top=top,**z) for z in s])
    if label=='primary':
     for k,aa in enumerate(p):
      for y,dn,ds,D1 in aa.T:profiles.append(dict(top=top,u=s[k]['u'],y=y,dn=dn,ds=ds,damage=D1))
    print('%.1f'%(time.time()-t0),label,top, *[round(float(e[k]),3) for k in ['V','u','first_peak','agg','max_balance','steel_top','max_comp','pre_micro','steel_to_peak']],flush=True)
   except Exception as ex:
    print(label,top,repr(ex),flush=True);errors.append([label,top,repr(ex)])
  dump(results,'peaks.csv')
 for rows,name in [(record,'traces.csv'),(profiles,'profiles.csv')]:dump(rows,name)
 if errors:raise ValueError(errors)
def dump(rows,name):
 if not rows:return
 with open(name,'w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':go()
