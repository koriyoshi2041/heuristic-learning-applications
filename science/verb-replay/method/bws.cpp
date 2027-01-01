#include <iomanip>
#include "source/montero/BwS.hpp"
int main() {
    int t[10];
    double x[10],n,p,raw;
    for (int j=0;j<10;j++) {
        t[j]=10*j;
        if (!(std::cin >> p >> n >> raw)) return 2;
        if (j<9 && p==0) raw=.5/n;
        if (j<9 && p==n) raw=1-.5/n;
        x[j]=raw;
    }
    int step=gcdNormaliseList(t,10);
    double nd,ns,s;
    double lr=LRBetaWithSpikes(x,t,9,nd,ns,s,false);
    std::cout<<std::setprecision(17)<<step<<" "<<lr<<" "<<nd<<" "<<ns<<" "<<s<<" "<<GFunction(s,x[9])<<std::endl;
}
