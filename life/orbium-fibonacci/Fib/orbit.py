import os,sys,json
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base.parent))
from run import *
def pair(x):return ((x&1)*2+((x>>1)&1), ((x>>2)&1)*2+(x>>3))
code='HHCC CHCL LHCC CHHC HCHC LHCH CLHC HCLH CHHC'.split()
cases=[(i,code*6)for i in range(16)]
def verify(out):
 audit(out)
 rows=[]
 for j,z in enumerate(out['programs']):
    a,b=pair(j);seq=[(a,b)]
    for step in range(1,7):
        a,b=b,(a+b)%4
        w=z['values'][9*step]
        assert pair(w)==(a,b),(j,step,w,(a,b))
        seq.append((a,b))
    assert seq[0]==seq[-1]
    rows.append(seq)
 print('Pass',len(rows),'all six transitions',rows[8])
 Path('pairs.json').write_text(json.dumps(rows))
if __name__=='__main__':
 verify(evaluate(cases,'fib',len(sys.argv)==1))
