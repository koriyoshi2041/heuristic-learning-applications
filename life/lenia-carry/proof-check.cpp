// Enumerate all 32768 possible worlds using conditional, spatially separate fragments.
// No collision list or timing from the circuit builder enters the evolution.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <limits>
#include <memory>
#include <vector>
using namespace std;
constexpr int N=32768,T=1680;
using W=bitset<N>;
struct Cell{int y,x;double v;};
struct Shape{
  vector<Cell> p;
  int y0=1000000,x0=1000000,y1=-1000000,x1=-1000000;
  void add(int y,int x,double v){assert(v>0&&v<=1);p.push_back({y,x,v});y0=min(y,y0);y1=max(y,y1);x0=min(x,x0);x1=max(x,x1);}
  void order(){sort(p.begin(),p.end(),[](Cell a,Cell b){return a.y==b.y?a.x<b.x:a.y<b.y;});
    for(size_t i=1;i<p.size();++i)assert(p[i].y!=p[i-1].y||p[i].x!=p[i-1].x);}
};
using Ptr=shared_ptr<Shape>;
double k[625];int rr=0;
// Source order is lexicographic, including for rotated patterns. No lattice boundaries.
Ptr evolve(const Shape&a){
  int y0=a.y0-12,x0=a.x0-12,h=a.y1-y0+13,w=a.x1-x0+13;
  assert(w*h<=20000000);
  vector<double> s(w*h,0.),u(w*h,0.);
  for(auto p:a.p){
    int i=(p.y-y0)*w+p.x-x0;
    s[i]=p.v;
    for(int y=0;y<25;y++){
      double *z=u.data()+i+(y-12)*w-12;
      for(int x=0;x<25;x++)z[x]+=p.v*k[25*y+x];
    }
  }
  auto b=make_shared<Shape>();
  for(int i=0;i<w*h;i++){
    double d=u[i]-.15,g=max(0.,1.-d*d/(9.*.014*.014));
    double q=g*g,v=min(1.,s[i]+.1*(2.*q*q-1.));
    if(v>0)b->add(y0+i/w,x0+i%w,v);
  }
  return b;
}
struct Frag{W on;Ptr a;int y,x,dir,id,source,created;};
long long nearchecks=0;
bool close(const Frag&a,const Frag&b){
  int dy=a.y-b.y,dx=a.x-b.x;
  int ygap=max({0,a.a->y0+dy-b.a->y1,b.a->y0-dy-a.a->y1});
  int xgap=max({0,a.a->x0+dx-b.a->x1,b.a->x0-dx-a.a->x1});
  if(ygap*ygap+xgap*xgap>4*rr)return false;
  ++nearchecks;
  for(auto p:a.a->p)for(auto q:b.a->p){
    int x=dx+p.x-q.x,y=dy+p.y-q.y;
    if(x*x+y*y<=4*rr)return true;
  }
  return false;
}
int main(){
  cout.precision(17);
  for(int i=0;i<625;i++){
    cin>>k[i];assert(k[i]>=0);int y=i/25-12,x=i%25-12;
    if(k[i]>0)rr=max(rr,y*y+x*x);
  }
  array<vector<Ptr>,4> cache;
  for(auto& row:cache){
    int n;cin>>n;auto a=make_shared<Shape>();
    while(n--){int y,x;double v;cin>>y>>x>>v;a->add(y,x,v);}
    a->order();row.push_back(a);
    for(int t=1;t<=T;t++)row.push_back(evolve(*row.back()));
  }
  vector<Frag> fs;int n;cin>>n;
  int serial=0;
  for(int i=0;i<n;i++){
    int y,x,dir,j;W on;cin>>j>>dir>>y>>x>>on;assert(cin);
    if(on.any())fs.push_back({on,cache[dir][0],y,x,dir,serial++,1<<j,0});
  }
  int ports[2][5][2][2],np[2][5];
  for(int i=0;i<2;i++)for(int j=0;j<5;j++){
    cin>>np[i][j];
    for(int r=0;r<np[i][j];r++)cin>>ports[i][j][r][0]>>ports[i][j][r][1];
  }
  assert(cin);
  long long total=0,checks=0,merges=0,multi=0,cross=0,vanish=0,exposure=0;
  int ymin=1000000,xmin=1000000,ymax=-ymin,xmax=-xmin,peak=0,maxcellbound=0;
  for(int t=0;t<=T;t++){
    int cells=0;
    for(auto& f:fs){
      ymin=min(ymin,f.y+f.a->y0);ymax=max(ymax,f.y+f.a->y1);
      xmin=min(xmin,f.x+f.a->x0);xmax=max(xmax,f.x+f.a->x1);
      cells+=f.a->p.size();
    }
    peak=max(peak,(int)fs.size());maxcellbound=max(maxcellbound,cells);
    if(t==1319||t==T){
      int stage=t==T;
      for(int j=0;j<5;j++)for(auto& f:fs){
        double mass=0;
        for(auto p:f.a->p)for(int u=0;u<np[stage][j];u++){
          auto center=ports[stage][j][u];
          int dy=p.y+f.y-center[0],dx=p.x+f.x-center[1];
          if(dy*dy+dx*dx<=400)mass+=p.v;
        }
        if(mass>0)cout<<"mass "<<t<<" "<<j<<" "<<mass<<" "<<f.id<<" "<<f.on<<"\n";
      }
    }
    if(t==T)break;
    // Recompute only the portion of world space where both fragments exist.
    // A new joint fragment is appended, guaranteeing that it faces all earlier
    // and later fragments before an update, including any third participant.
    for(int j=1;j<(int)fs.size();j++)for(int i=0;i<j;i++){
      auto&a=fs[i];auto&b=fs[j];++checks;
      if(!close(a,b))continue;
      W both=a.on&b.on;
      if(!both.any())continue;
      ++merges;exposure+=both.count();if(a.dir<0||b.dir<0)++multi;
      if(a.source!=b.source)++cross;
      auto joined=make_shared<Shape>();
      for(auto f:{&a,&b})for(auto p:f->a->p)joined->add(p.y+f->y,p.x+f->x,p.v);
      joined->order();a.on^=both;b.on^=both;
      cout<<"join "<<t<<" "<<serial<<" "<<a.id<<" "<<b.id<<" "<<both.count()<<" "<<both<<"\n";
      fs.push_back({both,joined,0,0,-1,serial++,a.source|b.source,t});
    }
    vector<Frag> next;
    for(auto&f:fs)if(f.on.any()){
      ++total;
      if(f.dir<0)f.a=evolve(*f.a);
      else f.a=cache[f.dir][t+1];
      if(!f.a->p.empty())next.push_back(std::move(f));
      else{++vanish;cout<<"gone "<<t+1<<" "<<f.id<<" "<<f.created<<"\n";}
    }
    fs.swap(next);
    if(t%100==0)cerr<<t<<" groups "<<fs.size()<<" joins "<<merges<<" multi "<<multi<<" gone "<<vanish<<"\n";
  }
  cout<<"stats "<<rr<<" "<<checks<<" "<<nearchecks<<" "<<merges<<" "<<multi<<" "<<cross<<" "<<vanish<<" "<<exposure<<" "<<total<<" "<<peak<<" "<<maxcellbound<<" "<<ymin<<" "<<ymax<<" "<<xmin<<" "<<xmax<<"\n";
}
