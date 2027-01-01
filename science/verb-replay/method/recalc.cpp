#include <iomanip>
#include "source/montero/BwS.hpp"
int main() {
    int t[Tmax],k=0;
    double x[Tmax],n,p,raw;
    int period;
    while (std::cin >> period >> p >> n >> raw) {
        if(k==Tmax) return 2;
        t[k]=period;
        x[k]=p==0?.5/n:(p==n?1-.5/n:raw);
        ++k;
    }
    if(k<3) return 2;
    x[k-1]=raw;
    int first=t[0];for(int j=0;j<k;j++) t[j]-=first;
    int step=gcdNormaliseList(t,k);
    double nd,ns,s;
    double lr=LRBetaWithSpikes(x,t,k-1,nd,ns,s,false);
    std::cout<<std::setprecision(17)<<step<<" "<<lr<<" "<<nd*step<<" "<<ns*step<<" "<<s/step<<std::endl;
}
