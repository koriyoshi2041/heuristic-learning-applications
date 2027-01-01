"""Post-hoc check. Equal histories before supply should give equal outflow for common initial state."""
from pathlib import Path
import csv,os
os.chdir(Path(__file__).resolve().parent)
d={}
for r in csv.DictReader(open('li_test.csv')):
    if r['obs'] and int(r['slot'])>=12:
        d.setdefault(r['case'],{})[int(r['slot'])]=r
out=[]
for a,b in [('4A','1B'),('4A','1A'),('1A','1B'),('3A','4A'),('3B','4A'),('3A','3B'),('2A','1B'),('3A','1B'),('3B','1B'),('5A','1B')]:
    for phase in ('rising','falling'):
        ids=sorted(j for j in d[a].keys() & d[b].keys() if d[a][j]['limb']==phase)
        def delta(key):
            return .3*sum(float(d[a][j][key])-float(d[b][j][key]) for j in ids)
        # Feed differences restricted to the same time windows are not the full budget.
        if a=='4A' and b in ('1A','1B') and phase=='rising':
            assert all(float(d[x][j]['feed'])==0 for j in ids for x in [a,b])
        out.append([a,b,phase,len(ids),delta('obs'),delta('state'),delta('state')-delta('obs')])
with open('presupply.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['A','B','phase','windows','observed_kg','pred_kg','excess_kg'])
    w.writerows(out)
# Strict shared initial segment, and all (Q, minutes) coincidences before 4A feed.
with open('shared_clock.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['A','B','method','windows','observed_kg'])
    for case in ['1A','1B']:
        def first(c):
            return {(float(row['minutes']),int(row['Q'])):float(row['obs']) for row in d[c].values() if row['limb']=='rising'}
        a,b=first('4A'),first(case)
        for method in ['same_clock_flow','through_minute220']:
            inds=sorted(k for k in a.keys()&b.keys() if method=='same_clock_flow' or k[0]<=220)
            w.writerow(['4A',case,method,len(inds),.3*sum(a[k]-b[k] for k in inds)])
