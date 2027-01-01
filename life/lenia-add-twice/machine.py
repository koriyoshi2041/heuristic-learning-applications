"""Live mode. The only data file is the lattice seed field.json."""
from pathlib import Path
import shutil,subprocess,sys,json,argparse,tempfile,os
home=Path(__file__).resolve().parent
def main():
 ap=argparse.ArgumentParser(description='Two additions in Lenia. Place three words into the initial field and run 40,954 updates.')
 for name in ['x','y','z']:ap.add_argument(name,type=int,choices=range(16),metavar=name)
 ap.add_argument('--swap',action='store_true',help='exchange the stored sum with a complementary-input run at step 19632')
 args=ap.parse_args()
 x,y,z=args.x,args.y,args.z
 a=json.load(open(home/'field.json'))
 cpp=shutil.which('clang++')or shutil.which('g++')
 if not cpp:ap.error('Install a C++17 compiler to run the field.')
 def on(pin,m):
    if pin==0:return '1'
    n=abs(pin)
    v,k=(x,n-11)if 10<n<20 else(y,n-21)if n>20 else(z,n-2)
    return str(((v>>(k//2))&1)^(pin<0)^m)
 with tempfile.TemporaryDirectory()as tmp:
    e=Path(tmp)/'machine'
    subprocess.run([cpp,'-std=c++17','-O3','-ffp-contract=off','-fno-fast-math',str(home/'machine.cpp'),'-o',str(e)],check=True)
    launch=Path(tmp)/'launch'
    with launch.open('w')as f:
        print(2,40954,len(a['nodes']),file=f)
        print(*a['kernel'],file=f)
        for pattern in a['templates']:
            print(len(pattern),file=f)
            for p in pattern:print(*p,file=f)
        for _,d,yy,xx,s,pin,_ in a['nodes']:
            print(0,d,yy,xx,s,on(pin,0)+(on(pin,1)if args.swap else '0'),file=f)
    mass=[0.]*6;regs={}
    print('Launching',x,y,z, 'with a register exchange' if args.swap else 'in a closed field', flush=True)
    pr=subprocess.Popen([str(e)]+(['swap']if args.swap else []),stdin=launch.open(),stdout=subprocess.PIPE,text=True)
    for line in pr.stdout:
        k,*v=line.split()
        if k=='store':
            t,i,p=map(int,v[:3]);w=int(v[-1][0])^(p<0);bit=(abs(p)-1)//2
            word=regs.setdefault(t,{})
            if bit in word:assert word[bit]==w
            word[bit]=w
            if len(word)==5 and 'seen'not in word:
                bits=''.join(str(word[q])for q in range(4,-1,-1));word['seen']=True
                print(f'{t:5}    memory   {bits:>6}    {int(bits,2)}',flush=True)
        if k=='output'and v[-1][0]=='1':mass[int(v[0])]+=float(v[2])
    if pr.wait():raise SystemExit('Field interrupted.')
    bits=''.join(str(int(q>a['threshold']))for q in reversed(mass))
    print(f'40954    output   {bits}    {int(bits,2)}')
    print('Mass, high to low   '+' '.join('%.5f'%m for m in reversed(mass)))
if __name__=='__main__':main()
