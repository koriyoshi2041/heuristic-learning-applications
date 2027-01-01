"""Controlled line location, keeping angle fixed or its foot fixed. Also remove effective aggregate diameter."""
from sweep import baseline,dump,run
def collect():
 rows=[]
 opts=[('foot_fixed',L,850,20) for L in [0,25,50,60,65,70,75,125,180]]
 opts+=[('angle_fixed',L,850+50-L,20) for L in [0,25,50,60,65,70,75,125,180]]
 opts+=[('through_grain',50,850,0)]
 for label,L,foot,aggsize in opts:
  u=[]
  for top in [0,1]:
   r,h=run(**(baseline|dict(top=top,L=L,foot=foot,aggsize=aggsize)))
   j=max(range(len(r)),key=lambda i:r[i]['V']);assert j+1<len(r)
   v=r[j]
   assert v['balance']<.1 and v['max_comp']<120
   u.append(v)
  rows.append(dict(design=label,L=L,L_dp=L/65,foot=foot,aggsize=aggsize,F=u[0]['V'],G=u[1]['V'],gain=u[1]['V']-u[0]['V'],top_stress=u[1]['steel_top'],residual=max(v['balance'] for v in u)))
  dump(rows,'contrast.csv')
  print(rows[-1],flush=True)
if __name__=='__main__':collect()
