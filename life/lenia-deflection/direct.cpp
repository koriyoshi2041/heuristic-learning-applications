// Direct, non-FFT evaluation of compact-support Orbium kernels in the interior.
// Reject paths near a boundary instead of silently changing periodic conditions.
#include <algorithm>
#include <vector>
#include <cmath>
extern "C" int advance(int n, double* a, const double* k, int steps, double mu, double sigma, double dt, double* prev){
  std::vector<double> u(n*n,0.0);
  std::vector<int> lo(n,n),hi(n,-1);
  for(int i=0;i<n*n;i++)if(a[i]!=0.){lo[i/n]=std::min(lo[i/n],i%n);hi[i/n]=std::max(hi[i/n],i%n);}
  for(int t=0;t<steps;t++){
    if(t==steps-20 && prev)std::copy(a,a+n*n,prev);
    for(int y=0;y<n;y++){
      for(int x=lo[y];x<=hi[y];x++) {
        double m=a[y*n+x];if(!m)continue;
        if(x<13||y<13||x>=n-13||y>=n-13)return t+1;
        for(int dy=-12;dy<=12;dy++){
          double *dest=u.data()+(y+dy)*n+x-12;
          const double *src=k+(dy+12)*25;
          for(int j=0;j<25;j++)dest[j]+=m*src[j];
        }
      }
    }
    for(int y=0;y<n;y++){
      int l=n,h=-1;
      for(int x=0;x<n;x++){
        int i=y*n+x;
        if(u[i]==0. && !a[i])continue;
        double d=u[i]-mu; u[i]=0.;
        double g=std::max(0.,1.-d*d/(9.*sigma*sigma));
        g*=g;
        a[i]=std::min(1.,std::max(0.,a[i]+dt*(2.*g*g-1.)));
        if(a[i]!=0.){l=std::min(l,x);h=x;}
      }
      lo[y]=l;hi[y]=h;
    }
  }
  return 0;
}
