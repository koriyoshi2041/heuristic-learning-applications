"""Exact rational checks for the 52+8 fixed point. Python 3 standard library.
The real kernel is the exact value of each binary64 entry of spec.json.
The mixing coefficient is rational, and H (upper growth root) is bracketed.
"""
from pathlib import Path
from fractions import Fraction as Q
import json,itertools as it
spec=json.loads(Path(__file__).with_name('spec.json').read_text())
K=list(map(Q,spec['kernel']))
F,S=map(lambda s: list(map(tuple,spec[s])),('ones','partial'))
assert min(K)>=0 and sum(K)<Q('1.00001') and max(K)*Q('.99')<Q('.0046') and K[312]==0
assert len(set(F)|set(S))==60 and len(F)==52 and len(S)==8
def k(p,q):
    i,j=[b-a for a,b in zip(p,q)]
    return K[25*(12+i)+12+j] if max(abs(i),abs(j))<=12 else Q(0)
def g(x):
    return 2*max(Q(0),1-((x-Q('.15'))/Q('.042'))**2)**4-1
def slope(x):
    r=x-Q('.15')
    return 16*r/Q('.042')**2*(1-(r/Q('.042'))**2)**3
H=[Q('.16675287209682110'),Q('.16675287209682112')]
assert g(H[0])>0>g(H[1])
points=list(it.product(range(-17,18),repeat=2))
assert max(max(map(abs,p)) for p in F+S)<=5
fields={p:(sum(k(p,q) for q in F),sum(k(p,q) for q in S)) for p in points}
a,b=fields[S[0]]
assert all(fields[p]==(a,b) for p in S)
def B(i,j,d):
    return (1-d)*k(S[i],S[j])+d*(i==j)
def pivots(d,offset=0):
    M=[[B(i,j,d)-offset*(i==j) for j in range(8)]for i in range(8)]
    assert all(M[i][j]==M[j][i] for i in range(8) for j in range(8))
    for i in range(8):
        u=M[i][i];assert u
        yield u
        for j in range(i+1,8):
            for l in range(i+1,8):M[j][l]-=M[i][l]*M[j][i]/u
def checkall(left,right,margin=Q(0),fail=False):
    # q(d)=(u(d)-threshold)*(b+(1-b)*d) is quadratic, affine in H.
    for h in H:
        for d in (left,right):
            assert 0<h-(1-d)*a<d+(1-d)*b
        for p,(A,V) in fields.items():
            if p in S:continue
            def val(d,y):
                den=d+(1-d)*b
                return ((1-d)*A+d*(p in F)-y)*den+(1-d)*V*(h-(1-d)*a)
            def bounds(y):
                x,z=val(left,y),val(right,y)
                return x,2*val((left+right)/2,y)-(x+z)/2,z
            if fail:
                if p in F and min(bounds(h))>0:
                    print('At d =',float(left),'the full cell',p,'exceeds the upper growth root for H bound',str(h));break
            elif p in F:
                assert min(bounds(Q('.3')-h+margin))>0 and max(bounds(h-margin))<0
            else:
                assert max(bounds(Q('.3')-h-margin))<0 or min(bounds(h+margin))>0
        else:
            assert not fail
lo=Q('.00919011758237');hi=Q('.00919011758238')
assert min(pivots(lo))<0 and min(pivots(hi))>0
print('critical d between',float(lo),float(hi))
checkall(Q(0),Q('.01039'))
checkall(Q('.0104'),Q('.0104'),fail=True)
d=Q('.01'); eps=Q('.0001');rad=Q('.004');margin=Q('.00024')
checkall(d,d,margin)
assert min(pivots(d,Q('.00081')))>0 and d+(1-d)*b<Q('.034')
# Growth slopes around H decrease in absolute value beyond 1/sqrt(7).
r=Q('.0002');bottom=H[0]-r;top=H[1]+r
assert (bottom-Q('.15'))**2*7>Q('.042')**2 and top<Q('.192')
assert slope(bottom)<Q('90.5') and slope(top)>Q('90.1')
# Initial sup ball clips all saturated cells. Endpoint bounds use unimodality.
m=margin-eps*Q('1.00001')
for h in H:
    assert g(h-m)/10>eps and g(h+m)/10 < -eps
assert 8*(eps*(1+Q('9.05')*Q('1.00001')))**2<rad**2
assert rad*Q('.034')<r and 8*(rad*Q('.0046'))**2 < margin**2
assert 0<Q(1)-Q('9.03')*Q('.034')
factor=1-Q('9.03')*Q('.00081')+Q('.02')*Q('.034')
assert factor<Q('.994')
print('fixed point certified for 0 <= d <= .01039')
print('d=.01, initial sup error <=',float(eps),'contracts after one step in the 8-cell L2 ball',float(rad),'by factor <=',float(factor))
