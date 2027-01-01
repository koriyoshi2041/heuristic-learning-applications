"""Fixed Lenia serial accumulator. Program and initial register are encoded independently."""
import json, subprocess, argparse, os, shutil, sys
from pathlib import Path
here=Path(__file__).resolve().parent
T=6544
V=[(918,359),(-359,918),(-918,-359),(359,-918),(918,-359),(359,918),(-918,359),(-359,-918)]
arch=json.loads((here/'design.json').read_text())
def micro(op):
    u=op.upper()
    if u=='INC':return 'HCCC'
    if u=='NOP':return 'LCCC'
    if u=='INV':return 'HHHH'
    if u=='ADC':return 'CCCC'
    if u.startswith('+') and int(u[1:])in (1,2,4,8):
        k=int(u[1:]).bit_length()-1;return 'L'*k+'H'+'C'*(3-k)
    if u[0]=='X'and len(u)==2:return ''.join('H' if int(u[1],16)>>i&1 else'L'for i in range(4))
    if len(u)==4 and set(u)<=set('LCH'):return u
    raise ValueError(op)
def encode(cases,path):
    steps=4*len(cases[0][1])
    assert all(len(p)*4==steps and 0<=a<16 for a,p in cases)
    ctrls=[''.join(micro(s)for s in src)for _,src in cases]
    n=[]
    for i in range(steps+4):
        for j,(d,(y,x))in enumerate(arch):
            if j==3 and i>steps or j not in (0,3) and i>=steps:continue
            mask='1'*len(cases)
            if j==0 and i<4:mask=''.join(str(a>>i&1) for a,p in cases)
            elif j==3 and i==0:mask=''.join(str(int(c[0]=='H'))for c in ctrls)
            elif j==3 and i<steps:mask=''.join(str(int(c[i]!='L'))for c in ctrls)
            elif j==16 and i+1<steps:mask=''.join(str(int(c[i+1]!='H'))for c in ctrls)
            u,v=V[d];n.append((d,y-i*u*4,x-i*v*4,mask))
    read=[]
    for i in range(steps+4):
        for j in ([0,3] if i<steps else [0]):read.append((i*T,*arch[j][1]))
    cfg=json.loads((here/'seed.json').read_text())
    with open(path,'w')as f:
        print(len(n),len(read),read[-1][0]+1,file=f);print(*cfg['k'],file=f)
        for pattern in cfg['seeds']:
            print(len(pattern),file=f)
            for xy in pattern:print(*xy,file=f)
        for e in n+read:print(*e,file=f)
    return n,read
def engine():
    src=here/'stream.cpp';exe=here/'stream'
    if not exe.is_file() or exe.stat().st_mtime_ns<src.stat().st_mtime_ns:
        cxx=os.environ.get('CXX') or shutil.which('c++') or shutil.which('clang++') or shutil.which('g++')
        if not cxx:raise SystemExit('Install a C++17 compiler such as clang++ or g++ to build the Lenia engine.')
        print('Building the Lenia engine…',flush=True)
        subprocess.run([cxx,'-O3','-std=c++17','-pthread','-ffp-contract=off','-fno-fast-math',str(src),'-o',str(exe)],check=True)
    return exe
def evaluate(cases,filename,run=True):
    nodes,ports=encode(cases,filename+'.in')
    if run:
        with open(filename+'.in')as source,open(filename+'.log','w')as log:
            proc=subprocess.Popen([str(engine())],stdin=source,stdout=log,stderr=subprocess.PIPE,text=True)
            for line in proc.stderr:
                v=line.strip().split()
                if len(v)==2 and all(i.isdigit()for i in v):
                    print('Lenia   {:>6,} / {:,} steps'.format(int(v[0]),ports[-1][0]),end='\r',flush=True)
                else:print(line,file=sys.stderr,end='')
            if proc.wait()!=0:raise SystemExit('The Lenia engine stopped before the last read.')
            print('Lenia   {:>6,} / {:,} steps'.format(ports[-1][0],ports[-1][0]),flush=True)
    lines=Path(filename+'.log').read_text().splitlines();assert lines[-1].startswith('end')
    readings=[None]*len(ports)
    for line in lines:
        tag,*fields=line.split()
        if tag=='R':
            j,s=map(int,fields[:2]);assert s==ports[j][0]
            readings[j]=list(map(float,fields[2:]));assert len(readings[j])==len(cases)
    s=4*len(cases[0][1]);data=[]
    for i,(x,p)in enumerate(cases):
        bits=[int(z[i]>42.704824790876586)for z in readings]
        state=bits[:2*s:2]+bits[2*s:]
        carry=bits[1:2*s:2]
        words=[sum(state[h+j]<<j for j in range(4))for h in range(0,len(state),4)]
        data.append(dict(initial=x,code=p,values=words,carry=carry))
    result=dict(size=len(nodes),last=ports[-1][0],readings=readings,programs=data)
    Path(filename+'.json').write_text(json.dumps(result,separators=(',',':')))
    return result
def audit(result):
    wrong=[]
    for i,z in enumerate(result['programs']):
        x=z['initial'];c=0;words=[x]
        for op in z['code']:
            for j,v in enumerate(micro(op)):
                if v=='H':c=1
                if v=='L':c=0
                t=(len(words)-1)*4+j
                if c!=z['carry'][t]:wrong.append((i,t,'carry',c,z['carry'][t]))
                b=x>>j&1
                x^=c<<j
                c&=b
            words.append(x)
        if words!=z['values']:wrong.append((i,words,z['values']))
    vals=[m for row in result['readings']for m in row]
    if wrong:print('Discrepancies',len(wrong),wrong[:3],flush=True)
    else:print('{} measured ports verified. Minimum margin {:.6f}.'.format(len(vals),min(abs(m-42.704824790876586)for m in vals)),flush=True)
    assert not wrong
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('initial',type=int,choices=range(16),metavar='initial');parser.add_argument('code',nargs='+')
    a=parser.parse_args();a.code=[op.upper()for op in a.code]
    if len(a.code)>16:parser.error('This edition supports 1–16 instructions per run.')
    for op in a.code:
        try:micro(op)
        except (ValueError,IndexError):parser.error('Use INC, NOP, ADC, INV, +1, +2, +4, +8, X0–XF or four letters L/C/H.')
    print('Start at',a.initial,'   Program',*a.code,flush=True)
    result=evaluate([(a.initial,a.code)],'trial')
    print(*result['programs'][0]['values'],sep=' → ')
    audit(result)
