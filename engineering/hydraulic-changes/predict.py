"""Locked, standard-library estimators. Data contract in 复验说明.md. Research estimates of measured responses."""
import argparse,csv,math
from pathlib import Path

def beam(b,d,ad,rho_percent,fc,eps_micro):
    assert min(b,d,rho_percent,fc)>0 and ad>1.5 and rho_percent<100
    r=rho_percent/100
    n=.2*(rho_percent*fc)**(1/3)*(1000/d)**.25*(.75+1.4/ad)
    u=r*200000/(4700*math.sqrt(fc))
    k=math.sqrt(u*u+2*u)-u
    q=1e6*n*(ad-1.5)/(200000*r*(1-k/3))
    h=eps_micro/q
    lo=max(0,h)
    hi=lo+2
    for _ in range(80):
        x=(lo+hi)/2
        if x*x*(x-h)<1:lo=x
        else:hi=x
    unit=b*d/1000
    niwa=n*unit
    cr=niwa*(lo+hi)/2
    delta=unit*max(0,.94726646-.73889156*math.log(d/190)+.39013166*eps_micro/100)
    return dict(Niwa_kN=niwa,cracking_kN=cr,reserve_kN=delta,peak_kN=cr+delta)
def river(prev_M_kg,prev_red_kg,red_kg,prev_tot_kg,tot_kg):
    if min(prev_M_kg,prev_red_kg,red_kg,prev_tot_kg,tot_kg)<=0:raise ValueError('positive paired masses required')
    return dict(persistence_kg=prev_M_kg,red_ratio_kg=prev_M_kg*red_kg/prev_red_kg,
                tot_23_kg=prev_M_kg*(tot_kg/prev_tot_kg)**(2/3))
def exported(model,src,dst):
    import inspect
    fields=list(inspect.signature(model).parameters)
    records=[]
    with Path(src).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if set(reader.fieldnames or [])!=set(['id']+fields):raise ValueError('expected id and '+', '.join(fields))
        for l,r in enumerate(reader,2):
            values=[float(r[s]) for s in fields]
            if not r['id'] or not all(map(math.isfinite,values)):raise ValueError('invalid row '+str(l))
            if model is beam and (min(values[0],values[1],values[3],values[4])<=0 or values[2]<=1.5 or values[3]>=100):
                raise ValueError('check geometry or steel ratio in row '+str(l))
            records.append(dict(id=r['id'],**model(*values)))
    if not records or len(set(a['id'] for a in records))!=len(records):raise ValueError('empty input or repeated id')
    with Path(dst).open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',choices=['river','beam'])
    parser.add_argument('inputs')
    parser.add_argument('results')
    args=parser.parse_args()
    exported(dict(beam=beam,river=river)[args.model],args.inputs,args.results)
