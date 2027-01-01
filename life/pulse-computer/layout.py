"""Lay out a bit-serial computer as a single scalar field on Z^3.
The geometry and the growth law are independent of the loaded program and data."""
from collections import defaultdict
from pathlib import Path
from itertools import combinations
from math import ceil
import json
ROOT=Path(__file__).resolve().parent
def layout(width=8,depth=1):
    assert 1<=depth<=3
    assert 2<=width<=32
    threshold={}; edges=[]; links=defaultdict(list); drivers={}
    def site(n,k=1):
        assert n not in threshold
        threshold[n]=k;return n
    def link(a,b,wait=0):
        e=len(edges);edges.append([a,b,wait]);links[a].append(e)
    def gate(n,a,b,k=1):
        site(n,k);link(a,n);link(b,n);return n
    def choose(n,q,u,v):
        # XOR and coincident pulses implement u xor (q and (u xor v)).
        return gate(n,u,gate(n+'pick',q,gate(n+'diff',u,v),2))
    pc=['P']+['P'+str(i)for i in range(1,depth)]
    inputs=['A','B','C']+pc+['K','E']+[c+str(i)for c in 'SLJ' for i in range(2**depth)]
    for x in inputs:site(x)
    for flag,label in [('S','swap'),('L','add'),('J','wait')]:
        bank=[flag+str(i)for i in range(2**depth)]
        for j in range(depth):
            bank=[choose(label if len(bank)==2 else label+str(j)+'x'+str(i),pc[j],bank[i],bank[i+1])for i in range(0,len(bank),2)]
    gate('odd','A','B');gate('both','A','B',2)
    gate('sum','odd','C');gate('prop','odd','C',2)
    gate('carry','both','prop')
    gate('inside','K','E')
    gate('nextC','carry','inside',2)
    gate('moved','swap','odd',2)
    gate('nextA','A','moved');gate('exchange','B','moved')
    choose('nextB','add','exchange','sum')
    choose('branch','wait','K','carry')
    gate('advance','branch','E',2);gate('nextP','P','advance')
    adv='advance'
    for j in range(1,depth):
        adv=gate('increment'+str(j),adv,pc[j-1],2)
        gate('next'+pc[j],pc[j],adv)
    for n in inputs:
        link(('next'+n if n in ['A','B','C']+pc else n),n,width if n in ['A','B','E']else 1)
    # Use real branching sites and no wires of degree greater than two in either direction.
    for n in list(threshold):
        def split(u,ee):
            if len(ee)<=2:
                for e in ee:edges[e][0]=u
                return
            h=len(ee)//2
            for tag,g in zip('lr',[ee[:h],ee[h:]]):
                if len(g)==1:edges[g[0]][0]=u
                else:
                    w=site(u+'_'+tag);link(u,w);split(w,g)
        split(n,list(links[n]))
    # Place vertices, give each incident edge a separate column and a separate overpass.
    vs=list(threshold)
    out=defaultdict(list);inc=defaultdict(list)
    for e,(a,b,w)in enumerate(edges):out[a].append(e);inc[b].append(e)
    assert all(len(out[n])<=2 and 1<=len(inc[n])<=2 for n in vs)
    def path(n,e,isout):
        i=vs.index(n);x=i*24
        j=(out if isout else inc)[n].index(e);k=(-1 if j==0 else 1)
        return [(x,0,0),(x,0,4*k),(x+k*8,0,4*k)] if isout else [(x,0,0),(x+4*k,0,0)]
    def man(a,b):return sum(abs(x-y)for x,y in zip(a,b))
    def length(p):return sum(man(a,b)for a,b in zip(p,p[1:]))
    def route(e,total=None):
        a,b,_=edges[e];f=path(a,e,True);g=path(b,e,False)
        x,_,z=f[-1];u,_,v=g[-1];y=8+4*e
        base=length(f)+length(g)+abs(x-u)+2*y-z-v
        h=12 if total is None else (total-base)//2
        assert h>=12
        r=f+[(x,y,z),(x,y,h),(u,y,h),(u,y,v)]+g[::-1]
        assert total is None or length(r)==total
        return r
    need=[length(route(i))for i in range(len(edges))]
    def stamp(n):
        if n not in ts:
            ts[n]=6*ceil(max(stamp(edges[e][0])+need[e]for e in inc[n])/6)
        return ts[n]
    ts={x:0 for x in inputs}
    for n in vs:stamp(n)
    tick=6*ceil(max(ts[a]+need[e]for e,(a,b,w)in enumerate(edges)if w)/6)
    assert max(ts.values())<tick
    paths=[];allseg=[]
    for e,(a,b,w)in enumerate(edges):
        steps=w*tick+ts[b]-ts[a]
        p=route(e,steps)
        paths.append(dict(a=a,b=b,lag=w,span=steps,xyz=p))
        for x,y in zip(p,p[1:]):
            assert sum(i!=j for i,j in zip(x,y))==1
            allseg.append((e,x,y))
    # Exact Manhattan separation of all nonincident segments, including same-wire folds.
    boxes=sorted((min(x[0],y[0]),max(x[0],y[0]),min(x[1],y[1]),max(x[1],y[1]),min(x[2],y[2]),max(x[2],y[2]),x,y,e)for e,x,y in allseg)
    active=[]
    for cur in boxes:
        l,h,b,t,m,n,x,y,i=cur
        active=[p for p in active if p[1]+1>=l]
        for _,u,v,w,o,r,a,d,j in active:
            if x in (a,d) or y in (a,d):continue
            assert max(0,l-u)+max(0,b-w,v-t)+max(0,m-r,o-n)>1,(i,j,x,y,a,d)
        active.append(cur)
    return dict(bits=width,vertices=vs,types=threshold,ts=ts,tick=tick,inputs=inputs,paths=paths,
            cells=len(vs)+sum(p['span']-1 for p in paths))
if __name__=='__main__':
 for w in [4,8,16]:
    g=layout(w);print(w,len(g['vertices']),len(g['paths']),g['tick'],g['cells'])
    (ROOT/f'field{w}.json').write_text(json.dumps(g,separators=(',',':')))

 for w,h in [(16,3),(16,2),(8,3)]:
    g=layout(w,h)
    (ROOT/f'field{w}x{2**h}.json').write_text(json.dumps(g,separators=(',',':')))
