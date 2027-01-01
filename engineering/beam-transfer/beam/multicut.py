from diagnosis import *
def experiment():
 rows=[];details=[]
 for cuts in [(),(1600.,),(550.,1600.),(350.,550.,700.,1550.,1650.),(300.,450.,600.,750.,1525.,1600.,1675.)]:
  for top in [0,1]:
   try:
    z=detail(top,612,cuts)
    j=np.argmax([r['V'] for r in z]);v=z[j]
    print(top,cuts,*[round(v[k],3) for k in ['V','u','max_tension','tensile_pct','max_compression','cracked','balance']],flush=True)
    rows.append(dict(locations=' '.join(map(str,cuts)),j=j,edge=(j+1==len(z)),max_balance=max(r['balance'] for r in z),steel_to_peak=max(r['strength_ratio'] for r in z[:j+1]),**v))
    details+=z
   except Exception as e: print(cuts,top,repr(e),flush=True)
 dump(rows,'multi.csv');dump(details,'multi_trace.csv')
if __name__=='__main__':experiment()
