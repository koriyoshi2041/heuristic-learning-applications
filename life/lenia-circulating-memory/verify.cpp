// Enumerate all 256 possible worlds using conditional, spatially separate fragments.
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
  if(ygap*ygap+xgap*xgap>4*rr)return false;
  ++nearchecks;
  for(auto p:a.a->p)for(auto q:b.a->p){
    int x=dx+p.x-q.x,y=dy+p.y-q.y;
    if(x*x+y*y<=4*rr)return true;
  }
  return false;
}

constexpr int Y=1836,X=718;
int T; int n;int laps;int mask;
vector<Frag>fs;
struct Track{int src,dir,y,x;W on;};
vector<Track> tracks;
array<Ptr,8> freeGliders;
array<int,5>qty;
vector<pair<int,int>> mem;
double massAt(const Frag&f,int y,int x){
    double s=0;
    for(auto p:f.a->p){
        int dy=p.y+f.y-y,dx=p.x+f.x-x,h=lround(dy/double(Y));
        dy-=Y*h;dx-=X*h;
        if(dy*dy+dx*dx<=400)s+=p.v;
    }
    return s;
}
bool interaction(const Frag&a,Frag&b){
 auto y=b.y,x=b.x;
 int h=lround(double(a.y+a.a->y0-y-b.a->y0)/Y);
 b.y+=h*Y;b.x+=h*X;
 if(close(a,b))return true;
 b.x=x;b.y=y;return false;
}
int main(int argc,char**argv){
 cout.precision(16);
 cin>>laps>>T>>n;
 int serial=0;
 for(int i=0;i<625;i++){cin>>k[i];if(k[i]>0)rr=max(rr,(i/25-12)*(i/25-12)+(i%25-12)*(i%25-12));}
 for(auto&g:freeGliders){
    int count;cin>>count;g=make_shared<Shape>();
    while(count--){int y,x;double v;cin>>y>>x>>v;g->add(y,x,v);}
    g->order();
 }
 for(int i=0;i<n;i++){
    int j,d,y,x,store;W on;cin>>j>>d>>y>>x>>store>>on;assert(cin);
    fs.push_back({on,freeGliders[d],y,x,d,serial++,j,0});
    tracks.push_back({j,d,y,x,on});
    if(store)mem.push_back({i,store});
 }
 int merged=0,disappear=0,touched=0;
 for(int t=0;t<=T;t++){
    // Optional control only. Exchange the circulating patches of paired worlds.
    if(argc>1 && t==3272){
        assert(laps==2);
        int flip=atoi(argv[1]);assert(flip>0 && flip<16);
        for(auto [id,pin]:mem)if((flip>>((abs(pin)-1)/2))&1){
            int hit=0;
            for(auto &f:fs)if(f.id==id){
               W old=f.on;assert(f.dir==0 && old.count()==128);
               for(int q=0;q<N;q++)f.on[q]=old[q^(flip*16)];
               hit++;
            }
            assert(hit==1);
            cout<<"exchange "<<t<<" "<<id<<" "<<pin<<" "<<flip<<"\n";
        }
    }
    if(t==T||(t&&t%3272==0)||t==300){
       cout<<"snapshot "<<t<<" "<<fs.size()<<"\n";
       for(auto i:mem){
          if(t==T)break;
          auto z=tracks[i.first];W live;double m=0;
          array<double,N> field{};
          for(auto&f:fs)if(z.src==f.source){
             double u=massAt(f,z.y+(t==300?168:0),z.x+(t==300?66:0));
             if(u>0)for(int h=0;h<N;h++)if(f.on[h])field[h]+=u;
          }
          for(int h=0;h<N;h++)if(field[h]>42.704824790876586){live.set(h);m=max(m,field[h]);}
          cout<<"store "<<t<<" "<<i.first<<" "<<i.second<<" "<<m<<" "<<live<<"\n";
       }
       if(t==T){
           for(auto &f:fs){
              auto m=massAt(f,0,0);
              if(m>0)cout<<"output "<<f.source<<" "<<f.id<<" "<<m<<" "<<f.on<<"\n";
           }
           break;
       }
    }
    for(int j=1;j<(int)fs.size();j++)for(int i=0;i<j;i++){
       auto &a=fs[i],b=fs[j];
       if(a.source!=b.source||!interaction(a,b))continue;
       W both=a.on&b.on;
       if(both.none())continue;
       if(a.dir<0||b.dir<0)touched++;
       auto s=make_shared<Shape>();
       int ay=a.y+a.a->y0,ax=a.x+a.a->x0;
       for(auto f:{a,b})for(auto p:f.a->p)s->add(p.y+f.y-ay,p.x+f.x-ax,p.v);
       s->order();a.on^=both;fs[j].on^=both;
       cout<<"join "<<t<<" "<<serial<<" "<<a.id<<" "<<b.id<<" "<<both.count()<<" "<<both<<"\n";
       fs.push_back({both,s,ay,ax,-1,serial++,a.source,t});merged++;
    }
    for(auto&g:freeGliders)g=evolve(*g);
    vector<Frag>next;
    for(auto &f:fs)if(f.on.any()){
        f.a=f.dir<0?evolve(*f.a):freeGliders[f.dir];
        if(f.a->p.empty()){
            cout<<"gone "<<t+1<<" "<<f.id<<"\n";disappear++;
        }else next.push_back(f);
    }
    fs.swap(next);
    for(auto &f:fs)assert(f.a->y1-f.a->y0+26<Y/2);
 }
 cout<<"stats "<<merged<<" "<<disappear<<" "<<touched<<endl;
}
