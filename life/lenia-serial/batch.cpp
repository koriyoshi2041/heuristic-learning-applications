// Parallel independent Lenia fields. Bit masks share exactly translated support patches.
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
constexpr int N=4096;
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
// Source order is lexicographic, including for rotated patterns. Local lift of a cylinder.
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
  if(1LL*ygap*ygap+1LL*xgap*xgap>4*rr)return false;
  ++nearchecks;
  for(auto p:a.a->p)for(auto q:b.a->p){
    int x=dx+p.x-q.x,y=dy+p.y-q.y;
    if(x*x+y*y<=4*rr)return true;
  }
  return false;
}

struct Port{int t,y,x,id;};
int main(int argc,char**argv){
 int n,m,T;cin>>n>>m>>T;
 cout.precision(14);vector<Frag> fs;array<Ptr,8> freeGliders;
 for(int i=0;i<625;i++){cin>>k[i];if(k[i]>0)rr=max(rr,(i/25-12)*(i/25-12)+(i%25-12)*(i%25-12));}
 for(auto&g:freeGliders){
   int count;cin>>count;g=make_shared<Shape>();
   while(count--){int y,x;double v;cin>>y>>x>>v;g->add(y,x,v);}g->order();
 }
 int L=0;
 for(int id=0;id<n;id++){int d,y,x;string mask;cin>>d>>y>>x>>mask;L=mask.size();assert(L<=N);W on(mask);if(on.any())fs.push_back({on,freeGliders[d],y,x,d,id,0,0});}
 vector<Port>ports(m);
 for(int i=0;i<m;i++){auto &p=ports[i];cin>>p.t>>p.y>>p.x;p.id=i;}
 assert(cin);
 sort(ports.begin(),ports.end(),[](auto a,auto b){return a.t>b.t;});
 int serial=n;
 for(int t=0;t<=T;t++){
   while(ports.size() && ports.back().t==t){
      auto p=ports.back();ports.pop_back();double mass[N]={};
      for(auto &f:fs){
          int dy=f.y-p.y,dx=f.x-p.x;if(dy+f.a->y0>20||dy+f.a->y1< -20||dx+f.a->x0>20||dx+f.a->x1< -20)continue;
          double z=0;
          for(auto c:f.a->p)if((dy+c.y)*(dy+c.y)+(dx+c.x)*(dx+c.x)<=400)z+=c.v;
          if(z>0)for(int i=0;i<L;i++)if(f.on[L-1-i])mass[i]+=z;
      }
      cout<<"R "<<p.id<<" "<<t;for(int i=0;i<L;i++)cout<<" "<<mass[i];cout<<"\n";
   }
   if(t==T)break;
   auto low=[](const Frag& f){return f.y+f.a->y0;};
   sort(fs.begin(),fs.end(),[&](auto&a,auto&b){return low(a)<low(b);});
   int before=fs.size();
   vector<pair<int,int>> todo;
   for(int i=0;i<before;i++){
     for(int j=i+1;j<before && low(fs[j])<=fs[i].y+fs[i].a->y1+26;j++)
        if((fs[i].on&fs[j].on).any() && close(fs[i],fs[j]))todo.emplace_back(i,j);
   }
   int head=before;
   for(int pos=0;pos<todo.size()||head<fs.size();pos++){
     if(pos==todo.size()){
         for(int j=0;j<head;j++)if((fs[j].on&fs[head].on).any()&&close(fs[j],fs[head]))todo.emplace_back(j,head);
         head++; if(pos==todo.size()){pos--;continue;}
     }
     auto [i,j]=todo[pos];auto &a=fs[i],&b=fs[j];W both=a.on&b.on;if(both.none())continue;
     auto s=make_shared<Shape>();int ay=a.y+a.a->y0,ax=a.x+a.a->x0;
     for(auto f:{a,b})for(auto p:f.a->p)s->add(p.y+f.y-ay,p.x+f.x-ax,p.v);
     s->order();a.on^=both;b.on^=both;
     cout<<"J "<<t<<" "<<serial<<" "<<a.id<<" "<<b.id<<" "<<both.to_string().substr(N-L)<<"\n";
     fs.push_back({both,s,ay,ax,-1,serial++,0,t});
   }
   bool use[8]={};for(auto&f:fs)if(f.dir>=0&&f.on.any())use[f.dir]=true;
   for(int i=0;i<8;i++)if(use[i])freeGliders[i]=evolve(*freeGliders[i]);
   vector<Frag>next;
   for(auto &f:fs)if(f.on.any()){
      f.a=f.dir<0?evolve(*f.a):freeGliders[f.dir];
      if(f.a->p.empty())cout<<"X "<<t+1<<" "<<f.id<<"\n";
      else next.push_back(f);
   }
   fs.swap(next);
 }
 cout<<"end "<<fs.size()<<endl;
}
