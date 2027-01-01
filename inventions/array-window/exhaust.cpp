// Exhaustive, integer-only lower-bound test. Input from certify.py.
// Pair i and 15-i. The real part needs only their sum m[i]. The
// imaginary part depends on their difference d[i]. Try d only if m
// passes every real-part test. Scale and tolerance are read from stdin.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using I = int64_t;
constexpr int K=8, Q=7;
constexpr int ROWS=256;
int rows, tau; // fixed-point field threshold, enlarged by rounding margin
int C[ROWS][K], D[ROWS][K];
int re[ROWS], m[K], d[K], lo[K], hi[K];
I count_m=0, count_d=0, count_w=0;
struct Half { int s=0; array<int,K/2> digits{}; int a[10]{}; };
vector<Half> pieces(int start) {
    vector<Half> v;
    for (int code=0;code<50625;code++) {
        Half h;
        for(int i=0,z=code;i<4;i++,z/=15) {
            int b=z%15; h.digits[i]=b; h.s+=b;
            for(int r=0;r<10;r++) h.a[r]+=b*C[r][start+2*i];
        }
        v.push_back(h);
    }
    return v;
}
void test_d(int j, int S) {
    if (j<K) {
        for(d[j]=lo[j];d[j]<=hi[j];d[j]+=2) test_d(j+1,S);
        return;
    }
    ++count_d;
    const I cutoff=I(S*tau)*(S*tau);
    for (int r=0;r<rows;r++) {
        int im=0;
        for (int i=0;i<K;i++) im+=D[r][i]*d[i];
        if (I(re[r])*re[r]+I(im)*im > cutoff) return;
    }
    ++count_w;
    for (int i=0;i<K;i++) cout<<(m[i]-d[i])/2;
    for (int i=K-1;i>=0;i--) cout<<(m[i]+d[i])/2;
    cout<<'\n';
}
void check(const Half &A,const Half &B) {
    const int S=A.s+B.s;
    if (S==0) return;
    for (int r=0;r<10;r++) {
        re[r]=A.a[r]+B.a[r];
        if (abs(re[r])>S*tau) return;
    }
    for (int i=0;i<4;i++) {
        m[2*i]=A.digits[i]; m[2*i+1]=B.digits[i];
    }
    for (int r=10;r<rows;r++) {
        re[r]=0;
        for(int i=0;i<K;i++) re[r]+=m[i]*C[r][i];
        if (abs(re[r])>S*tau) return;
    }
    ++count_m;
    for (int i=0;i<K;i++) {hi[i]=min(m[i],2*Q-m[i]); lo[i]=-hi[i];}
    test_d(0,S);
}
int main() {
    if (!(cin>>rows>>tau) || rows<10 || rows>ROWS || tau>1000000 || tau<=0) return 1;
    for (int r=0;r<rows;r++) for(auto a:{C[r],D[r]}) for(int i=0;i<K;i++)
        if (!(cin>>a[i]) || a[i]<-1000000 || a[i]>1000000) return 1;
    auto left=pieces(0),right=pieces(1);
    // A surviving pair obeys |Re_0| <= tau*S <= tau*112.
    sort(right.begin(),right.end(),[](const Half &a,const Half &b){return a.a[0]<b.a[0];});
    for(const Half &a:left) {
        int t=-a.a[0];
        auto it=lower_bound(right.begin(),right.end(),t-112*tau,[](const Half &b,int x){return b.a[0]<x;});
        for(;it!=right.end() && it->a[0]<=t+112*tau;++it) check(a,*it);
    }
    cerr<<count_m<<" sums, "<<count_d<<" differences, "<<count_w<<" survivors\n";
}
