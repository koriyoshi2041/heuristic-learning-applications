"""Load a two-instruction program into the four-bit Lenia word and run the full field."""
import argparse
from machine import cores,decode,evaluate,audit
parser=argparse.ArgumentParser()
parser.add_argument('program',choices=['00','01','10','11'])
parser.add_argument('--pc',type=int,choices=[0,1],default=0)
parser.add_argument('--data',type=int,choices=[0,1],default=0)
a=parser.parse_args()
u,v=map(int,a.program)
x=8*u+4*v+2*a.pc+a.data
block,order=cores[1]
print('Program',a.program,'  Address',a.pc,'  Data',a.data,flush=True)
d=evaluate([(x,block.split()*3)],'computer')
audit(d)
p=a.pc;b=a.data
for i,y in enumerate(d['programs'][0]['values'][::5]):
    assert decode(y,order)==(u,v,p,b)
    cmd=(u,v)[p]
    print('Step',i,'  Memory',format(y,'04b'),'  Address',p,'  Data',b,'  Next',('FLIP','KEEP')[cmd]if i<3 else '—')
    if not cmd:b^=1
    if not b:p^=1
