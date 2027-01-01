"""Exact transport between junctions after local-rule certification. Includes all program bits."""
from machine import *
from math import prod
def verify():
    certify()
    w=16;g=layout(w,3)
    assert json.loads(json.dumps(g))==json.load(open('field16x8.json'))
    cpu=Field(g);s0=initial(w,0,1,[3]*8);s=s0;period=98304
    samples=[];mismatches=0;first=None
    for n in range(period+1):
        a,b,p=signature(s)
        if n<26 or n%4096==0 or n>period-4:
            samples.append([n,a,b,p]);print(samples[-1],flush=True)
        if s==s0 and n and first is None:first=n
        if n==period:break
        t=cpu.word(s)
        if t!=initial(w,b,(a+b)&65535,[3]*8,(p+1)%8):mismatches+=1
        s=t
    assert first==period and not mismatches and s==s0
    result=dict(instructions=first,steps=first*16*g['tick'],cells=g['cells'],differences=0,selected=samples)
    Path('cycle16x8.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':verify()
