#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
extern "C" int run(int w, int h, double* a, const double* k,int end,int np,const double* sensors,double* out,int* extrema,int begin){
    constexpr double scale=0x1p60;vector<long long> u(w*h);vector<int> live;
    vector<int> lo(h,w),hi(h,-1);
    for(int i=0;i<w*h;i++)if(a[i]>0)live.push_back(i);
    int l=w,r=0,top=h,btm=0;
    for(int t=begin;t<=end;t++){
        if(out){
            for(int j=0;j<np;j++){
                double sy=sensors[2*j],sx=sensors[2*j+1],s=0;
                for(int i:live){double x=i%w-sx,y=i/w-sy;if(x*x+y*y<=400)s+=a[i];}
                out[(t-begin)*np+j]=s;
            }
        }
        if(t==end)break; if(live.empty())break;
        fill(lo.begin(),lo.end(),w);
        fill(hi.begin(),hi.end(),-1);
        for(auto i:live){
            int x=i%w,y=i/w;
            if(x<13||y<13||x>=w-13||y>=h-13)return t;
            l=min(l,x);r=max(r,x);top=min(top,y);btm=max(btm,y);
            double value=scale*a[i];
            for(int dy=-12;dy<=12;dy++){
                int row=y+dy;lo[row]=min(lo[row],x-12);hi[row]=max(hi[row],x+12);
                long long *__restrict dest=u.data()+row*w+x-12;
                const double *__restrict src=k+(dy+12)*25;
                for(int n=0;n<25;n++) dest[n]+=(long long)(.5+value*src[n]);
            }
        }
        live.clear();
        for(int y=0;y<h;y++)for(int i=y*w+lo[y],last=y*w+hi[y];i<=last;i++){
            double m=u[i]/scale;u[i]=0;
            if(m<.107 && a[i]==0)continue;
            double x=m-.15;double g=max(0.,1.-x*x/(9.*.014*.014));g*=g;
            a[i]=min(1.,max(0.,a[i]+.1*(2*g*g-1)));
            if(a[i]>0.)live.push_back(i);
        }
    }
    extrema[0]=l;extrema[1]=r;extrema[2]=top;extrema[3]=btm;return 0;
}
