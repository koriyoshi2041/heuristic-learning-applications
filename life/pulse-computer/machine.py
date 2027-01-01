"""An event solver on a one-channel, six-neighbour continuous cellular automaton.
Single-file output streams are computed from the geometry, using no arithmetic opcodes in the solver."""
from pathlib import Path
import argparse,json,sys
from layout import layout,ROOT
D=(.25,.4375,.625)
def flat(r,l,h):
    r=abs(r)
    if r<=l:return 1.
    if r>=h:return 0.
    t=(r-l)/(h-l)
    return 1-t*t*t*(10+t*(6*t-15))
def base(i,k=1):return (2*i+k)/512
def growth(u):
    v=0.
    for i,d in enumerate(D):
        for k in (1,2):
            q=base(i,k)
            v+=d*flat(u-4096*q-k*D[i-1]-3/128,.024,.035)
            v-=d*flat(u-4096*(q+d)-1.5,1.6,2.5)
    return v
def advance(x,adjacent):
    return max(0.,min(1.,x+growth(4096*x+adjacent)))
def certify():
    # Static neighbour values add up to at most 24/512. Reverse excitation
    # must be impossible for all phases, including at a split or a join.
    count=0
    for i in range(3):
        for k in (1,2):
            q=base(i,k)
            for m in range(25):
                s=m/512
                for n in (0,1,2):
                    assert advance(q,s+D[i-1]*n)==q+D[i]*(n==k)
                    assert advance(q,s+D[(i+1)%3]*n)==q
                    count+=2
                assert advance(q+D[i],s)==q
                count+=1
    assert 6*(max(D)+6/512)<min(4096*base(i)for i in range(3))
    print('Local transitions checked',count)
class Field:
    def __init__(self,g):
        self.g=g
        self.nodes=sorted(g['vertices'],key=g['ts'].get)
        self.parents={n:[]for n in self.nodes}
        self.children={n:[]for n in self.nodes}
        for e in g['paths']:
            self.parents[e['b']].append(e['a'])
            self.children[e['a']].append(e['b'])
            assert e['span']==e['lag']*g['tick']+g['ts'][e['b']]-g['ts'][e['a']]
        self.transfer={}
        for n in self.nodes:
            b=base(0,g['types'][n])
            s=len(self.parents[n])*base(2)+len(self.children[n])*base(1)
            self.transfer[n]=tuple(int(advance(b,s+j*D[2])>b)for j in (0,1,2))
        self.sources=g['inputs']
    def tick(self,wave,details=False):
        # Signals in every directed corridor shift by one lattice site per
        # update. Adjacent stages are separated by the certified path length.
        hit={};nxt={}
        for n in self.nodes:
            if n in wave:
                hit[n]=wave[n]&1
            else:
                hit[n]=self.transfer[n][sum(hit[p]for p in self.parents[n])]
        for n in self.sources:
            feed=self.parents[n][0]
            length=self.g['bits'] if n in ('A','B','E') else 1
            nxt[n]=(wave[n]>>1)|(self.transfer[n][hit[feed]]<<(length-1))
        return (nxt,hit)if details else nxt
    def word(self,s,trace=False):
        hits=[]
        for j in range(self.g['bits']):
            if trace:s,h=self.tick(s,True);hits.append(h)
            else:s=self.tick(s)
        return (s,hits)if trace else s
def initial(width,a,b,code,pc=0):
    assert len(code) in [2,4,8] and all(0<=p<8 for p in code)
    assert 0<=a<1<<width and 0<=b<1<<width and 0<=pc<len(code)
    s=dict(A=a,B=b,P=pc&1,C=0,K=1,E=1<<(width-1))
    for i in range(1,len(code).bit_length()-1):s['P'+str(i)]=pc>>i&1
    for i,p in enumerate(code):
        for j,tag in enumerate('SLJ'):s[tag+str(i)]=(p>>j)&1
    return s
def signature(s):return (s['A'],s['B'],s['P']+2*s.get('P1',0)+4*s.get('P2',0))
NAMES=['HOLD','SWAP','ADD','FIB','HOLD?','SWAP?','ADD?','FIB?']
def opcode(name):return NAMES.index(name.upper())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('program',nargs='*',default=['FIB','FIB'])
    p.add_argument('--bits',type=int,default=8,choices=[4,8,16])
    p.add_argument('--a',type=int,default=0);p.add_argument('--b',type=int,default=1)
    p.add_argument('--pc',type=int,default=0)
    p.add_argument('--count',type=int,default=24)
    a=p.parse_args()
    if len(a.program)not in [2,4,8] or not 0<=a.pc<len(a.program) or any(z.upper()not in NAMES for z in a.program):p.error('Choose a valid PC and 2, 4 or 8 operations from '+', '.join(NAMES))
    if not(0<=a.a<2**a.bits and 0<=a.b<2**a.bits and a.count>=0):p.error('Input is outside the register range.')
    w=Field(layout(a.bits,len(a.program).bit_length()-1))
    s=initial(a.bits,a.a,a.b,list(map(opcode,a.program)),a.pc);start=s.copy()
    print(' instruction        A        B    address')
    for i in range(a.count+1):
        print(f'{i:12d} {s["A"]:8d} {s["B"]:8d} {signature(s)[2]:8d}')
        if i and s==start:print('All pulses back at their initial sites after',i,'instructions.')
        s=w.word(s)
