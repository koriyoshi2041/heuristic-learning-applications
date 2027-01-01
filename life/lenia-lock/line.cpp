#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdio>
using namespace std;
constexpr int N=8192;
alignas(64) static double buf[N+64], b[N],k[25];
static void step(double* a,int n){
  fill(b,b+n,0.);
  for(int d=-12;d<=12;d++){
    double v=k[d+12];
    for(int x=0;x<n;x++)b[x]+=v*a[x+d];
  }
  for(int i=0;i<n;i++){
    double e=b[i]-.15,v=max(0.,1.-e*e/(9.*.014*.014)),g=v*v;
    a[i]=clamp(a[i]+.1*(2*g*g-1.),0.,1.);
  }
}
extern "C" void sim(double* K,double* input,double* out,int m,int n,int T,int period,int wrap){
  copy(K,K+25,k);
  for(int j=0;j<m;j++){
     double *a=buf+32;
     fill(a-12,a+n+12,0.);
     copy(input+j*n,input+(j+1)*n,a);
     for(int i=1;i<=T;i++){
        if(wrap){copy(a+n-12,a+n,a-12);copy(a,a+12,a+n);}
        step(a,n);
        if(i%period==0){copy(a,a+n,out);out+=n;}
        if((i&31)==0&&*max_element(a,a+n)==0){out+=(T/period-i/period)*n;break;}
     }
  }
}
