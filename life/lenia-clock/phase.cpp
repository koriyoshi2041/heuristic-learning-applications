#include <cmath>
#include <iostream>
#include <fstream>
#include <iomanip>
#include <algorithm>
#include <vector>
#include <cassert>
using namespace std;
constexpr int H=32,W=32,N=W*H;
double K[25][25],orig[W],f[N],U[N],buf[(H+24)*(W+24)];
inline void step(){
 // Every physical cell is evaluated, with no projection onto stripe symmetry.
 constexpr int P=W+24;
 for(int y=0;y<H+24;y++)for(int x=0;x<W+24;x++)buf[y*P+x]=f[((y+H-12)%H)*W+((x+W-12)%W)];
 fill(U,U+N,0.);
 for(int dy=0;dy<25;dy++)for(int dx=0;dx<25;dx++){
  double k=K[dy][dx];if(!k)continue;
  for(int y=0;y<H;y++){
   double* __restrict s=buf+P*(y+dy)+dx; double* __restrict t=U+W*y;
   for(int x=0;x<W;x++)t[x]+=s[x]*k;
  }
 }
 for(int i=0;i<N;i++){
  double e=U[i]-.15,v=max(0.,1.-e*e/(9.*.014*.014)),g=v*v;
  f[i]=clamp(f[i]+.1*(2*g*g-1.),0.,1.);
 }
}
int read(int y){return 2*(f[W*y+12]>.11)+(f[W*y+14]>.11);}
int main(){
 for(auto&row:K)for(double&v:row)cin>>v;
 for(double&v:orig)cin>>v;assert(cin);
 const int codes[]={0,1,3,2};
 cout<<setprecision(17);
 double sets[]={0,.325,.31,.275};
 for(int k=0;k<4;k++){
  for(int i=0;i<N;i++)f[i]=orig[i%32];
  for(int y=0;y<32;y++)f[y*W+26]=sets[k];
  ofstream dump("phase-"+to_string(k)+".bin",ios::binary);
  vector<double>ref(32*N);int fails=0,adv=0,bad=0,prev=-1,all=0,steps=0,earliest=0;
  double margin=1.,maxerr=0.,maxoff=0.,sample0=100;
  for(int t=0;t<=33280;t++){
   int c=read(0);
   if(t<=544)dump.write((char*)f,W*sizeof(double));
   if(t%8==0&&c!=codes[(k+t/8)%4])earliest=t+8;
   if(t>=512){
    if((t%8)==0){
      if(c!=codes[(k+t/8)%4])fails++;
      margin=min({margin,abs(f[12]-.11),abs(f[14]-.11)});steps++;
    }
    for(int i=0;i<N;i++){
     maxoff=max(maxoff,abs(f[i]-f[i%W]));
     if(t>=1024){
      if(t<1056)ref[(t%32)*N+i]=f[i];
      else maxerr=max(maxerr,abs(f[i]-ref[(t%32)*N+i]));
     }
    }
    if(prev!=-1&&prev!=c){
      adv++;bool pass=false;
      for(int j=0;j<4;j++)if(prev==codes[j]&&c==codes[(j+1)%4])pass=true;
      if(!pass)bad++;
    }
    prev=c;
   }
   if(t==33280)break;step();
  }
  cout<<k<<" "<<sets[k]<<" "<<steps<<" "<<fails<<" "<<adv<<" "<<bad<<" "<<margin<<" "<<maxerr<<" "<<maxoff<<" "<<earliest<<endl;
 }
}
