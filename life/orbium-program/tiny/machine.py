"""Two-bit program, one-bit program counter and one-bit accumulator.
Only the four bits in the initial word supply program, address and data.
"""
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from run import *
os.chdir(base)
# (instruction 0, instruction 1, PC, accumulator) as offsets from LSB
cores=[('HCCH CCCL HCLH CCCH HCHC',(0,1,3,2)),('LLHC CHCC LLHC CHCC HCHC',(3,2,1,0))]
def decode(x,order):return tuple(x>>k&1 for k in order)
def check(d):
    allrows=[]
    for cid,(block,order) in enumerate(cores):
        for x in range(16):
            row=d['programs'][cid*16+x]
            assert row['initial']==x and row['code']==block.split()*3
            u,v,p,a=decode(x,order);states=[[p,a]];fetch=[]
            for t in range(1,4):
                op=(u,v)[p];fetch.append(op)
                if op==0:a^=1
                if a!=cid:p^=1
                y=row['values'][5*t]
                assert decode(y,order)==(u,v,p,a),(cid,x,t,row)
                states.append([p,a])
            allrows.append(dict(core=cid,initial=x,rom=[u,v],states=states,fetch=fetch))
    Path('execution.json').write_text(json.dumps(allrows,indent=1))
    print('All',len(allrows)*3,'instruction boundaries correct')
if __name__=='__main__':
    cases=[(x,block.split()*3) for block,order in cores for x in range(16)]
    d=evaluate(cases,'machine',len(sys.argv)==1)
    audit(d)
    check(d)
