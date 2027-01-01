"""Ablate the launch and keep track of the full plane after 240 steps."""
from pathlib import Path
import json, subprocess,tempfile,os
root=Path(__file__).resolve().parent
spec=json.loads((root/'spec.json').read_text())
data=' '.join(map(str,spec['kernel']))+'\n'+'\n'.join(' '.join(map(str,q))for q in spec['seed'])
cpp=(root/'repeat.cpp').read_text().split('void run(string')[0]+'''
int main(){
 array<double,625> orig;
 for(auto &v:orig)cin>>v;
 Seed s;while(cin>>s.dy>>s.dx>>s.value)seed.push_back(s);
 cout<<"d,y,x,total240,local240,local_after3000,remote_read"<<endl<<setprecision(16);
 for(double d:{.0093,.00995,.0100,.01005}){
   for(int j=0;j<625;j++)k[j]=(1.-d)*orig[j];k[312]=d;
   for(auto coords:vector<pair<int,int>>{{-28,-11},{-42,-17},{-35,-18},{-48,-15}}){
     Field f;f.emit(coords.first,coords.second,4);f.advance(240);
     cout<<d<<','<<coords.first<<','<<coords.second<<','<<f.read(0,0,N)<<','<<f.read()<<',';
     if(abs(f.read(0,0,N)-56)<1 && f.a[T-3*N-2]>.4 && f.a[T-3*N-2]<.6){
       f.a[T-3*N-2]+=.001;f.advance(3000);cout<<f.read()<<',';
       f.emit(-60,-23,1);f.advance(208);cout<<f.read(58,23)<<endl;
     }else cout<<','<<endl;
   }
 }
}
'''
with tempfile.TemporaryDirectory() as folder:
 src=Path(folder)/'trial.cpp';src.write_text(cpp);exe=src.with_suffix('')
 subprocess.run([os.environ.get('CXX','c++'),'-O3','-ffp-contract=off','-std=c++17',str(src),'-o',str(exe)],check=True)
 subprocess.run([str(exe)],input=data,text=True,check=True)
