#include <array>
#include <cmath>
#include <cstdio>
#include <random>
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <vector>
using namespace std;
constexpr int Hz=180, duration=8, G=60, M=48, L=13;
constexpr double dt=1./Hz,r=.060, pi=3.141592653589793;
struct Point {double x,y; Point operator+(Point b)const{return{x+b.x,y+b.y};} Point operator-(Point b)const{return{x-b.x,y-b.y};} Point operator*(double a)const{return{x*a,y*a};}};
double dot(Point a,Point b){return a.x*b.x+a.y*b.y;}
using Body=array<Point,7>;
const Body rest={Point{-.5,.57},{.5,.57},{0,.80},{-.88,.30},{-.50,r},{.88,.30},{.50,r}};
struct Link{int a,b,id;double len;Link(int a,int b,int id=-1):a(a),b(b),id(id){auto d=rest[b]-rest[a];len=sqrt(dot(d,d));}};
const Link bars[]={{0,1},{0,2},{1,2},{0,3},{3,4},{1,5},{5,6},{2,3,0},{0,4,1},{2,5,2},{1,6,3}};
using DNA=array<double,L>;
struct Animal {DNA dna={};double score=0;int parent=-1;};
double center(Body a){double x=0;for(auto p:a)x+=p.x;return x/7.;}
double run(const DNA& g,double friction,ostream* out=nullptr){
 Body p=rest,v={};double start=0;
 if(out)*out<<"[";
 for(int s=-Hz;s<=duration*Hz;s++){
  if(s==0)start=center(p);
  if(out&&s>=0&&s%6==0){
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
int main(){
 mt19937 rng(20270101);normal_distribution<double> z;
 array<Animal,M> pop={};
 ofstream raw("population.csv"),f("race.json");raw<<setprecision(17);f<<setprecision(17);
 raw<<"generation,rank,parent_rank,distance";for(int j=0;j<L;j++)raw<<",g"<<j;raw<<"\n";f<<"[";
 for(int gen=0;gen<=G*2;gen++){
   if(gen){
    auto old=pop;
    for(int i=0;i<M;i++){
      int a=gen==G+1?0:(i<4?i:(gen==1?0:rng()%8));
      pop[i]=old[a]; pop[i].parent=a;
      if(i>=4){
        double sigma=i%6==0?.8:(i%3==0?.28:.10);
        for(auto& g:pop[i].dna)if(rng()%3!=0)g=clamp(g+sigma*z(rng),-3.0,3.0);
      }
    }
   }
   for(auto &a:pop)a.score=run(a.dna,gen>G?.09:.90);
   stable_sort(pop.begin(),pop.end(),[](auto a,auto b){return a.score>b.score;});
   for(int i=0;i<M;i++){
     auto a=pop[i];raw<<gen<<","<<i<<","<<a.parent<<","<<a.score;for(auto g:a.dna)raw<<","<<g;raw<<"\n";
   }
   if(gen%5==0||gen==1||gen==2){
      auto a=pop[0];if(gen)f<<",";
      f<<"{\"gen\":"<<gen<<",\"land\":";double d=run(a.dna,.90,&f);
      f<<",\"ice\":";double di=run(a.dna,.09,&f);
      f<<",\"score\":["<<d<<","<<di<<"],\"dna\":[";
      for(int j=0;j<L;j++){if(j)f<<",";f<<a.dna[j];}f<<"]}";
      printf("Gen %d ground %.3f, ice %.3f\n",gen,d,di);fflush(stdout);
   }
 }
 f<<"]\n";
}
