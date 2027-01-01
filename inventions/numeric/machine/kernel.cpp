// Same native scalar kernel for accuracy tests and wall-clock measurements.
// The only explicit FMA is in the separate untimed double-double oracle.
#include <chrono>
#include <cstddef>
#include <cmath>
#include <limits>
#include <cfenv>
#include <cstdlib>
using size_t_ = std::size_t;
static_assert(std::numeric_limits<double>::is_iec559 && sizeof(double)==8);

struct Pair { double hi, lo; };

inline Pair add(Pair a, Pair b) {
    const double sum = a.hi + b.hi;
    const double v = sum - a.hi;
    const double low = ((a.hi-(sum-v)) + (b.hi-v)) + (a.lo+b.lo);
    const double high = sum + low;
    return {high, low-(high-sum)};
}

inline Pair mul(Pair a, double x) {
    const double prod = a.hi*x;
    const double low = std::fma(a.hi,x,-prod) + a.lo*x;
    const double high = prod+low;
    return {high, low-(high-prod)};
}

extern "C" void oracle(size_t_ n,const double* x,const double* t,double* hi,double* lo) {
    for(size_t_ i=0;i<n;++i) {
        Pair r = {t[56], t[57]};
        for(int k=27;k>=0;--k) r=add({t[2*k],t[2*k+1]},mul(r,x[i]));
        hi[i]=r.hi;
        lo[i]=r.lo;
    }
}

template<int exponent>
__attribute__((noinline)) void batch(size_t_ n,const double* __restrict x,
                         const double* __restrict c,double* __restrict y) {
    for(size_t_ i=0;i<n;++i) {
        const double u=x[i];
        if constexpr(exponent==0) {
            y[i]=std::exp2(u);
        } else {
            double b=c[4];
            if(u!=0.) {
                const double t=u+c[0]/u;
                const double v=t+c[1]/t;
                b=c[4]+c[3]/(c[2]+v);
            }
            if constexpr(exponent>=2) b=b*b;
            if constexpr(exponent>=4) b=b*b;
            if constexpr(exponent>=8) b=b*b;
            y[i]=b;
        }
    }
}

extern "C" double run(int p,size_t_ n,const double* x,const double* c,double* y,int repeats) {
    using clock=std::chrono::steady_clock;
    auto fn=&batch<0>;
    switch(p) {
        case 0: break;
        case 1: fn=&batch<1>; break;
        case 2: fn=&batch<2>; break;
        case 4: fn=&batch<4>; break;
        case 8: fn=&batch<8>; break;
        default: std::abort();
    }
    if(std::fegetround()!=FE_TONEAREST) std::abort();
    const auto start=clock::now();
    for(int k=0;k<repeats;++k) {
        fn(n,x,c,y);
        // Prevent elimination of repeated stores, with no extra work per element.
        asm volatile("" ::: "memory");
    }
    const auto end=clock::now();
    return std::chrono::duration<double,std::nano>(end-start).count();
}

extern "C" int overflow_example(int p,const double* c) {
    double tiny=std::numeric_limits<double>::denorm_min(),y;
    std::feclearexcept(FE_ALL_EXCEPT);
    run(p,1,&tiny,c,&y,1);
    int overflow=std::fetestexcept(FE_OVERFLOW);
    std::feclearexcept(FE_ALL_EXCEPT);
    return overflow!=0;
}
