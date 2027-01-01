// Direct, synchronous evolution on (y+1836,x+718) ~ (y,x).
// One stage at a time. No precomputed paths, graph edges or exclusion timings.
#include <array>
#include <vector>
#include <iostream>
#include <cassert>
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <ctime>
using namespace std;
constexpr int Y=1836,X=718,B=64,XC=65536,NX=2*XC/B;
struct P {int y,x;double v;};
bool order(P p,P q){return p.y!=q.y?p.y<q.y:p.x<q.x;}
double K[625];
struct Tile {double u[B],a[B];};
static int ptr[Y*NX];
static Tile arena[16000];
static vector<int> used;
inline int loc(int y,int x){
 assert(x>=-XC&&x<XC);
 return y*NX+(x+XC)/B;
}
inline Tile& tile(int i){
 if(!ptr[i]){
  used.push_back(i);ptr[i]=used.size();
  assert(ptr[i]<(int)size(arena));
 }
 return arena[ptr[i]];
}
inline void spread(const P& p,int y,int x){
 // Sources just outside this fundamental lattice strip are periodic images.
 const int xl=x-12,offset=(xl+XC)&63;
 int lo=max(0,12-y),hi=min(25,Y+12-y);
 for(int j=lo;j<hi;j++){
  int q=loc(y+j-12,xl);auto& t=tile(q);
  double *__restrict u=t.u+offset;
  const double *__restrict k=K+j*25;
  if(offset<=B-25){
   for(int i=0;i<25;i++)u[i]+=k[i]*p.v;
  }else{
   int part=B-offset;
   for(int i=0;i<part;i++)u[i]+=k[i]*p.v;
   double *__restrict u2=tile(q+1).u;
   for(int i=part;i<25;i++)u2[i-part]+=k[i]*p.v;
  }
 }
}
long long ghosts=0;
void advance(vector<P>& f){
 // Sort across the seam as if the local plane were unwrapped.
 auto it=f.end();
 while(it!=f.begin()&&(it-1)->y>=Y-12)--it;
 for(;it!=f.end();++it){spread(*it,it->y-Y,it->x-X);ghosts++;}
 for(auto p:f){
  tile(loc(p.y,p.x)).a[(p.x+XC)&63]=p.v;
  spread(p,p.y,p.x);
 }
 for(auto p:f){if(p.y>=12)break;spread(p,p.y+Y,p.x+X);ghosts++;}
 sort(used.begin(),used.end());
 f.clear();
 for(int q:used){
  auto& z=arena[ptr[q]];
  for(int j=0;j<B;j++){
   double u=z.u[j],a=z.a[j];
   z.u[j]=z.a[j]=0;
   // Zero-input empty sites cannot grow below the lower end of the bump.
   if(a==0&&u<.105)continue;
   double e=u-.15;
   double g=max(0.,1.-(e*e)/(9.*.014*.014));
   double h=g*g;
   double v=a+.1*(2*h*h-1.);
   if(v>0)f.push_back({q/NX,q%NX*B-XC+j,min(v,1.)});
  }
  ptr[q]=0;
 }
 used.clear();
}
P wrap(int y,int x,double v){
 int k=(int)floor((double)y/Y);return {y-Y*k,x-X*k,v};
}
double measure(const vector<P>&f,int y,int x){
 double m=0;
 for(auto p:f){
  int dy=p.y-y,dx=p.x-x;
  int k=(int)nearbyint((double)dy/Y);
  dy-=k*Y;dx-=k*X;
  if(abs(dy)<=20&&abs(dx)<=20&&dy*dy+dx*dx<=400)m+=p.v;
 }
 return m;
}

struct Input {int stage,dir,y,x,store;string bits;};
int main(int argc,char**argv){
 int laps,T,n;cin>>laps>>T>>n;
 cout<<setprecision(16);
 for(double &z:K)cin>>z;
 vector<P> seeds[8];for(auto&seed:seeds){int k;cin>>k;while(k--){P p;cin>>p.y>>p.x>>p.v;seed.push_back(p);}}
 vector<Input> nodes(n),rail;for(auto &a:nodes){cin>>a.stage>>a.dir>>a.y>>a.x>>a.store>>a.bits;if(a.store)rail.push_back(a);}
 assert(cin&&rail.size()==4);

 for(auto pair:vector<array<int,2>>{{1,6},{0,3}}){
  vector<P> f[2];
  for(int j=0;j<2;j++){
   for(auto&o:nodes)if(o.bits[47-pair[j]]=='1')for(auto p:seeds[o.dir])f[j].push_back(wrap(p.y+o.y,p.x+o.x,p.v));
   sort(f[j].begin(),f[j].end(),order);
  }
  for(int t=1;t<=T;t++){
   for(auto &world:f)advance(world);
   if(t==3272||t==6544){
    for(int j=0;j<2;j++){
      cout<<"read "<<pair[j]<<" "<<t;
      for(auto&o:rail)cout<<" "<<measure(f[j],o.y,o.x);
      cout<<endl;
    }
   }
   if(t==3272){
    vector<P> edited[2];int n[2]={};
    for(int j=0;j<2;j++)for(P p:f[j]){
      bool inside=false;
      for(auto&o:rail){
       int y=p.y-o.y,x=p.x-o.x,k=nearbyint(double(y)/Y);
       y-=Y*k;x-=X*k;
       if(x*x+y*y<=400)inside=true;
      }
      if(inside)n[j]++;
      edited[j^(int)inside].push_back(p);
    }
    assert(f[0].size()+f[1].size()==edited[0].size()+edited[1].size());
    cout<<"exchanged "<<n[0]<<" "<<n[1]<<endl;
    for(int j=0;j<2;j++){
       f[j].swap(edited[j]);sort(f[j].begin(),f[j].end(),order);
       for(int k=1;k<(int)f[j].size();k++)assert(order(f[j][k-1],f[j][k]));
    }
   }
  }
  for(int j=0;j<2;j++)cout<<"final "<<pair[j]<<" "<<pair[1-j]<<" "<<measure(f[j],0,0)<<" "<<measure(f[j],0,26000)<<endl;
 }
}
