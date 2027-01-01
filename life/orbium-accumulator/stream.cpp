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
constexpr int N=256;
using W=bitset<N>;
struct Cell{int y,x;double v;};
struct Shape{
  vector<Cell> p;
  struct Row{int y,l,r;};
  mutable vector<Row> spans;
  const vector<Row>& rowBounds() const{
    if(spans.empty()){
       for(auto c:p){
         if(spans.empty()||spans.back().y!=c.y)spans.push_back({c.y,c.x,c.x});
         else spans.back().r=c.x;
       }
    }
    return spans;
  }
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
      double *__restrict z=u.data()+i+(y-12)*w-12;
      for(int x=0;x<25;x++)z[x]+=p.v*k[25*y+x];
    }
  }
  auto b=make_shared<Shape>();
  for(int i=0;i<w*h;i++){
    if(u[i]<.107 && s[i]==0.)continue;double d=u[i]-.15,g=max(0.,1.-d*d/(9.*.014*.014));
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
  // Bound the occupied cells by their row spans, then use the exact grid test.
  bool maybe=false;
  auto&ra=a.a->rowBounds();auto&rb=b.a->rowBounds();
  for(auto r:ra){
    for(auto c:rb){
        int y=r.y+dy-c.y;
        int x=max(0,max(r.l+dx-c.r,c.l-dx-r.r));
        if(1LL*y*y+1LL*x*x<=4*rr){maybe=true;break;}
    }
    if(maybe)break;
  }
  if(!maybe)return false;
  for(auto p:a.a->p)for(auto q:b.a->p){
    int x=dx+p.x-q.x,y=dy+p.y-q.y;
    if(x*x+y*y<=4*rr)return true;
  }
  return false;
}

struct Port{int t,y,x,id;};
#include <future>
#include <thread>
#include <atomic>
constexpr int WND=1024;
struct Flight{
   int first,chunks,total;array<Ptr,8> G;
   vector<array<Ptr,8>> frames;
   atomic<int> ready{0},taken{0};
   Flight(int start,int stride,int T,array<Ptr,8> g):first(start),chunks(stride),total(T),G(g),frames(WND){}
   void run(){
     for(int i=0;i<total;i++){
       if(!(i%256))while(i-taken.load()>=WND-256)this_thread::sleep_for(chrono::microseconds(30));
       for(int d=first;d<8;d+=chunks){
          G[d]=evolve(*G[d]);frames[i%WND][d]=G[d];
       }
       if(i%256==255||i+1==total)ready.store(i+1);
     }
   }
   void read(int i,array<Ptr,8>&g){
     if(!(i%256))while(ready.load()<=i)this_thread::yield();
     for(int d=first;d<8;d+=chunks)g[d]=frames[i%WND][d];
     if(i%256==255)taken.store(i+1);
   }
};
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
 constexpr int threads=3;vector<thread> jobs; vector<shared_ptr<Flight>> fwd;
 for(int j=0;j<threads;j++){
    auto flight=make_shared<Flight>(j,threads,T,freeGliders);fwd.push_back(flight);
    jobs.emplace_back(&Flight::run,flight);
 }
 int init=fs.size();
 vector<int> active;
 vector<pair<int,int>> candidates;
 vector<int> touched;
 int dy[8]={918,-359,-918,359,918,359,-918,-359},dx[8]={359,918,-359,-918,-359,918,359,-918};
 // For each free flight check the envelope on the actual field at every step.
 for(int t=0;t<=T;t++){
   for(int d=0;d<8;d++){
     int y=int(1LL*dy[d]*t/1636),x=int(1LL*dx[d]*t/1636);
     auto&f=*freeGliders[d];assert(f.y0>=y-18&&f.y1<=y+18&&f.x0>=x-18&&f.x1<=x+18);
   }
   if(t%64==0){
      struct P{int y,x,id;};
      vector<P>sweep;
      for(int j=0;j<init;j++)if(fs[j].on.any()){
         const auto&g=fs[j];int d=g.dir;
         sweep.push_back({g.y+int(1LL*dy[d]*(t+32)/1636),g.x+int(1LL*dx[d]*(t+32)/1636),j});
      }
      sort(sweep.begin(),sweep.end(),[](auto&a,auto&b){return a.y<b.y;});
      candidates.clear();
      for(int j=0;j<sweep.size();j++)for(int h=j+1;h<sweep.size()&&sweep[h].y<=sweep[j].y+110;h++)
         if(abs(sweep[h].x-sweep[j].x)<=110)candidates.emplace_back(sweep[j].id,sweep[h].id);
   }
   auto refresh=[&](Frag&f){if(f.dir>=0)f.a=freeGliders[f.dir];};

   while(ports.size() && ports.back().t==t){
      auto p=ports.back();ports.pop_back();double mass[N]={};
      for(auto &f:fs){if(!f.on.any())continue;refresh(f);
          int dy=f.y-p.y,dx=f.x-p.x;if(dy+f.a->y0>20||dy+f.a->y1< -20||dx+f.a->x0>20||dx+f.a->x1< -20)continue;
          double z=0;
          for(auto c:f.a->p)if((dy+c.y)*(dy+c.y)+(dx+c.x)*(dx+c.x)<=400)z+=c.v;
          if(z>0)for(int i=0;i<L;i++)if(f.on[L-1-i])mass[i]+=z;
      }
      cout<<"R "<<p.id<<" "<<t;for(int i=0;i<L;i++)cout<<" "<<mass[i];cout<<"\n";
   }
   if(t%6544==0)cout.flush(); if(t==T)break;
   int before=fs.size();
   vector<pair<int,int>> todo;
   array<vector<pair<int,int>>,8> tested;
   for(auto [i,j]:candidates){
     auto &a=fs[i],&b=fs[j];
     if((a.on&b.on).none())continue;
     if(a.dir==b.dir){
         auto &known=tested[a.dir];
         auto key=make_pair(a.y-b.y,a.x-b.x);
         if(find(known.begin(),known.end(),key)!=known.end())continue;
         refresh(a);refresh(b);
         if(!close(a,b)){known.push_back(key);continue;}
     }
     refresh(a);refresh(b);
     if(close(a,b))todo.emplace_back(i,j);
   }
   auto nearby=[&](int i,int j){
      auto&a=fs[i],&b=fs[j];if((a.on&b.on).none())return false;
      if(a.dir>=0){
         int y=a.y+int(1LL*dy[a.dir]*t/1636)-b.y;
         if(y<b.a->y0-45||y>b.a->y1+45)return false;
         int x=a.x+int(1LL*dx[a.dir]*t/1636)-b.x;
         if(x<b.a->x0-45||x>b.a->x1+45)return false;
         refresh(a);
      }
      return close(a,b);
   };
   for(int j=init;j<before;j++)for(int i=0;i<j;i++)if(nearby(i,j))todo.emplace_back(i,j);
   int head=before;
   for(int pos=0;pos<todo.size()||head<fs.size();pos++){
     if(pos==todo.size()){
         for(int j=0;j<head;j++)if(nearby(j,head))todo.emplace_back(j,head);
         head++; if(pos==todo.size()){pos--;continue;}
     }
     auto [i,j]=todo[pos];auto &a=fs[i],&b=fs[j];W both=a.on&b.on;if(both.none())continue;
     auto s=make_shared<Shape>();int ay=a.y+a.a->y0,ax=a.x+a.a->x0;
     for(auto f:{a,b})for(auto p:f.a->p)s->add(p.y+f.y-ay,p.x+f.x-ax,p.v);
     s->order();a.on^=both;b.on^=both;
     cout<<"J "<<t<<" "<<serial<<" "<<a.id<<" "<<b.id<<" "<<both.to_string().substr(N-L)<<"\n";
     fs.push_back({both,s,ay,ax,-1,serial++,0,t});
   }
   for(auto &bundle:fwd)bundle->read(t,freeGliders);
   int keep=init;
   for(int i=init;i<fs.size();i++)if(fs[i].on.any()){
     auto &f=fs[i];f.a=evolve(*f.a);
     if(f.a->p.empty())cout<<"X "<<t+1<<" "<<f.id<<"\n";
     else{if(keep!=i)fs[keep]=std::move(f);keep++;}
   }
   fs.resize(keep);
   if(t%3272==0)cerr<<t<<" "<<keep-init<<endl;
 }
 for(auto &job:jobs)job.join();
 cout<<"end "<<fs.size()<<endl;
}
