"""Independently retest all 330 allocations with the Golly decision tree."""
from pathlib import Path
import runpy, json, itertools, numpy as np
root=Path(__file__).resolve().parent
d=runpy.run_path(root/'verify-inheritance.py')
seen=[]
for s in itertools.combinations(range(11),7):
    ix=[-1,*s,11]
    g=[b-a-1 for a,b in zip(ix,ix[1:])]
    seen.append(''.join(map(str,g)))
assert len(set(seen))==330
def evaluate(g):
    y=''.join(('701' if i<6 else '401')+'1'*int(j) for i,j in enumerate(g))
    a=d['seed'].copy()
    for (j,i),v in zip(d['path'](),y):a[j,i]=int(v)
    assert sorted(a.flat)==sorted(d['seed'].flat)
    return a
# A causal slice, with boundary checks against unwanted returns from the short margin.
found=[]
for g in seen:
    a=np.zeros((83,95),np.uint8);X,Y=30,37
    init=evaluate(g)
    a[Y:Y+10,X:X+15]=init
    for _ in range(151):
        a=d['evolve'](a)
    if np.array_equal(a[Y:Y+10,X+11:X+26],init):found.append(g)
js=sorted(r['g'] for r in json.loads((root/'spacing-results.json').read_text()) if 151 in r['match'])
assert sorted(found)==js
print('Exact recovery at t=151, x=11:',found)
