#include <array>
#include <cmath>
#include <cstdio>
#include <random>
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <vector>
using namespace std;
constexpr int duration=8, G=60, M=48, L=13;
constexpr double r=.060, pi=3.141592653589793;
struct Point {double x,y; Point operator+(Point b)const{return{x+b.x,y+b.y};} Point operator-(Point b)const{return{x-b.x,y-b.y};} Point operator*(double a)const{return{x*a,y*a};}};
double dot(Point a,Point b){return a.x*b.x+a.y*b.y;}
using Body=array<Point,7>;
const Body rest={Point{-.5,.57},{.5,.57},{0,.80},{-.88,.30},{-.50,r},{.88,.30},{.50,r}};
struct Link{int a,b,id;double len;Link(int a,int b,int id=-1):a(a),b(b),id(id){auto d=rest[b]-rest[a];len=sqrt(dot(d,d));}};
const Link bars[]={{0,1},{0,2},{1,2},{0,3},{3,4},{1,5},{5,6},{2,3,0},{0,4,1},{2,5,2},{1,6,3}};
using DNA=array<double,L>;
struct Animal {DNA dna={};double score=0;int parent=-1;};
double center(Body a){double x=0;for(auto p:a)x+=p.x;return x/7.;}
const DNA g={1.9221459761634379,-2.0555253770952184,-0.04834494087193586,-0.98552759322918881,-1.6087504613092598,0.54931299972459247,0.71285997962520253,0.18245113305213598,0.016523264166021304,0.29644795316417094,1.3877679217542995,-1.3551806765747396,-0.2532681346845021};
struct State{Body p,v;};
double run(int Hz,double friction,State& state,bool setup=false,ostream* out=nullptr){
 const double dt=1./Hz;
 Body p=state.p,v=state.v;double start=0;
 if(out)*out<<"[";
 for(int s=setup?-Hz:0;s<=duration*Hz;s++){
  if(s==0){if(setup){state={p,v};return 0.;}start=center(p);}
  if(out&&s>=0&&s%(Hz/30)==0){
    if(s)*out<<",";
    *out<<"[";for(int j=0;j<7;j++){if(j)*out<<",";*out<<int(round((p[j].x-start)*1000))<<","<<int(round(p[j].y*1000));}*out<<"]";
  }
  if(s==duration*Hz)break;
  double t=max(s,0)*dt;
  double phase=2*pi*(2.2+1.4*tanh(g[0]))*t;
  double amp[4];for(int i=0;i<4;i++){
   int j=i*3+1;
   amp[i]=(i%2?.24:.115)*tanh(g[j]*cos(phase)+g[j+1]*sin(phase)+g[j+2])*min(1.,4*t);
  }
  Body f={};for(int i=0;i<7;i++)f[i]=Point{0,-9.81}-v[i]*.23;
  for(auto l:bars){
   Point d=p[l.b]-p[l.a]; double len=sqrt(dot(d,d))+1e-12; Point n=d*(1/len);
   double stretch=len-l.len*(1+(l.id<0?0:amp[l.id]));
   auto force=n*((l.id<0?2000:1300)*stretch+13*dot(n,v[l.b]-v[l.a]));
   f[l.a]=f[l.a]+force;f[l.b]=f[l.b]-force;
  }
  for(int i=0;i<7;i++){
   v[i]=v[i]+f[i]*dt;
   if(p[i].y+dt*v[i].y<r){
     double normal=max(0.,-v[i].y);
     v[i].x-=clamp(v[i].x,-friction*normal,friction*normal);
     v[i].y=0;p[i].y=r;
   }else p[i].y+=dt*v[i].y;
   p[i].x+=v[i].x*dt;
  }
 }
 if(out)*out<<"]";
 return center(p)-start;
}

double norm(Point x){return sqrt(dot(x,x));}
double energy(const State& b){double x=0;for(auto z:b.v)x+=dot(z,z)/2;return x;}
Point mom(const State& b){Point x={};for(auto z:b.v)x=x+z;return x;}
double angular(const State& b){double x=0;for(int j=0;j<7;j++)x+=b.p[j].x*b.v[j].y-b.p[j].y*b.v[j].x;return x;}
State rotate_pair(State a,int i,int j,double deg){
 Point u=a.v[i]-a.v[j];Point d=a.p[i]-a.p[j];double theta=deg*pi/180;
 Point v={cos(theta)*u.x-sin(theta)*u.y,sin(theta)*u.x+cos(theta)*u.y};
 if(deg==999)v=u-d*(2*dot(d,u)/dot(d,d));
 if(deg==180)v=u*(-1);
 auto diff=(v-u)*.5;
 a.v[i]=a.v[i]+diff;a.v[j]=a.v[j]-diff;return a;
}

State reflect(State b,int i,int j,int k,int seed) {
  Body u={};int ids[]={i,j,k};
  mt19937 rng(seed+14811);normal_distribution<double> z;
  for(auto n:ids)u[n]=Point{z(rng),z(rng)};
  Point m=(u[i]+u[j]+u[k])*(1./3),c=(b.p[i]+b.p[j]+b.p[k])*(1./3);
  double inertia=0,spin=0;
  for(int n:ids){
    u[n]=u[n]-m;Point d=b.p[n]-c;inertia+=dot(d,d);spin+=d.x*u[n].y-d.y*u[n].x;
  }
  double len=0,proj=0;
  for(auto n:ids){
    Point d=b.p[n]-c;
    u[n]=u[n]-Point{-d.y,d.x}*(spin/inertia);
    len+=dot(u[n],u[n]);proj+=dot(u[n],b.v[n]);
  }
  for(auto n:ids)b.v[n]=b.v[n]-u[n]*(2*proj/len);
  return b;
}

void moveone(State &a,int s,int Hz){
 const double friction=.21,dt=1./Hz;
 Body &p=a.p,&v=a.v;
  double t=max(s,0)*dt;
  double phase=2*pi*(2.2+1.4*tanh(g[0]))*t;
  double amp[4];for(int i=0;i<4;i++){
   int j=i*3+1;
   amp[i]=(i%2?.24:.115)*tanh(g[j]*cos(phase)+g[j+1]*sin(phase)+g[j+2])*min(1.,4*t);
  }
  Body f={};for(int i=0;i<7;i++)f[i]=Point{0,-9.81}-v[i]*.23;
  for(auto l:bars){
   Point d=p[l.b]-p[l.a]; double len=sqrt(dot(d,d))+1e-12; Point n=d*(1/len);
   double stretch=len-l.len*(1+(l.id<0?0:amp[l.id]));
   auto force=n*((l.id<0?2000:1300)*stretch+13*dot(n,v[l.b]-v[l.a]));
   f[l.a]=f[l.a]+force;f[l.b]=f[l.b]-force;
  }
  for(int i=0;i<7;i++){
   v[i]=v[i]+f[i]*dt;
   if(p[i].y+dt*v[i].y<r){
     double normal=max(0.,-v[i].y);
     v[i].x-=clamp(v[i].x,-friction*normal,friction*normal);
     v[i].y=0;p[i].y=r;
   }else p[i].y+=dt*v[i].y;
   p[i].x+=v[i].x*dt;
 }
}
State start_body(int hz,int kind,int sample=-1,double eps=0,bool pre=false){
 State a={rest,{}};
 mt19937 rng(88008+sample);uniform_real_distribution<double> z(-1.,1.);
 auto jitter=[&](){if(sample>=0)for(int i:{0,1,2,3,5}){a.p[i]=a.p[i]+Point{z(rng),z(rng)}*eps;a.p[i].y=max(a.p[i].y,r);}};
 if(pre)jitter();
 run(hz,.21,a,true);
 if(!pre)jitter();
 if(kind==1)a=reflect(a,2,3,6,17);
 if(kind==2)swap(a.v[2],a.v[5]);
 return a;
}
struct Score{double d,tail;};
Score delta(State a,int tick,int hz,double seconds=6){
 double x0=center(a.p),xm=x0;
 for(int j=0;j<int(hz*seconds);j++){
   if(j==int(.5*hz*seconds))xm=center(a.p);
   moveone(a,tick+j,hz);
 }
 return {center(a.p)-x0,center(a.p)-xm};
}
