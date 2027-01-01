#include "switch.h"
// Reflect the eight-second launch velocity in a direction orthogonal to translations and rotation.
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
int main(int argc,char** argv){
 bool validate=argc>1;
 ofstream f(validate?"angular_validate.csv":"angular_search.csv");
 f<<"hz,i,j,k,plane,seed,scale,delta,energy_error,momentum_error,angular_error,base,distance\n"<<setprecision(15);
 for(int hz:{180,360,720}){
  for(int seed=0;seed<(validate?64:1);seed++){
    State b={rest,{}};run(hz,.21,b,true);
    double scale=validate?(seed<32?.001:.005):0;
    if(validate){
      mt19937 noise(639213+seed);uniform_real_distribution<double> w(-1,1);
      for(int n:{0,1,2,3,5})b.p[n]=b.p[n]+Point{w(noise),w(noise)}*scale;
      for(auto& p:b.p)p.y=max(r,p.y);
    }
    auto d0=run(hz,.21,b);
    for(int i=0;i<7;i++)for(int j=i+1;j<7;j++)for(int k=j+1;k<7;k++)for(int plane=0;plane<45;plane++){
     if(validate&&(i!=atoi(argv[1])||j!=atoi(argv[2])||k!=atoi(argv[3])||plane!=atoi(argv[4])))continue;
     State a=reflect(b,i,j,k,plane);
     double delta=0; for(int n:{i,j,k})delta=max(delta,norm(a.v[n]-b.v[n]));
     f<<hz<<","<<i<<","<<j<<","<<k<<","<<plane<<","<<seed<<","<<scale<<","<<delta<<","<<abs(energy(a)-energy(b))<<","<<norm(mom(a)-mom(b))<<","<<abs(angular(a)-angular(b))<<","<<d0<<","<<run(hz,.21,a)<<"\n";
    }
  }
 }
}
