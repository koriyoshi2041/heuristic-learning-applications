#include "switch.h"
int main(){
 ofstream f("pairs.csv");f<<"hz,i,j,deg,delta,kinetic_error,linear_error,angular_error,distance\n"<<setprecision(14);
 for(int hz:{180,360,720}){
  State b={rest,{}};run(hz,.21,b,true);
  printf("hz=%d original %.5f\n",hz,run(hz,.21,b));fflush(stdout);
  for(int i=0;i<7;i++)for(int j=i+1;j<7;j++){
   for(double deg:{999.,180.,135.,-135.,90.,-90.,60.,-60.,45.,-45.,30.,-30.,20.,-20.,15.,-15.,10.,-10.,5.,-5.,2.,-2.,1.,-1.}){
    State a=rotate_pair(b,i,j,deg);
    f<<hz<<","<<i<<","<<j<<","<<deg<<","<<norm(a.v[i]-b.v[i])<<","<<abs(energy(a)-energy(b))<<","<<norm(mom(a)-mom(b))<<","<<abs(angular(a)-angular(b))<<","<<run(hz,.21,a)<<"\n";
   }
  }
 }
}
