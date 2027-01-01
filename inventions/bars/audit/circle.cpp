// Strict IEEE binary64 interval enclosure. Build without -ffast-math or fused contractions.
#include <iostream>
#include <iomanip>
#include <cmath>
#include <vector>
#include <algorithm>
#include <limits>
#include <cstdint>
#include <cstring>
#include <cassert>
using namespace std;
struct I {double l,h; I(double d=0):l(d),h(d){} I(double a,double b):l(a),h(b){}};
inline double down(double x){return nextafter(x,-INFINITY);}
inline double up(double x){return nextafter(x,INFINITY);}
I operator+(I a,I b){return {down(a.l+b.l),up(a.h+b.h)};}
I operator-(I a,I b){return {down(a.l-b.h),up(a.h-b.l)};}
I operator*(I a,I b){
    double u=a.l*b.l,v=a.l*b.h,w=a.h*b.l,y=a.h*b.h;
    return {down(min(min(u,v),min(w,y))),up(max(max(u,v),max(w,y)))};
}
I inv(I a){assert(a.l>0);return {down(1/a.h),up(1/a.l)};}
I sq(I a){
    double x=a.l*a.l,y=a.h*a.h;
    return {(a.l<=0&&a.h>=0)?0:down(min(x,y)),up(max(x,y))};
}
I root(I a){assert(a.l>0);return {down(sqrt(a.l)),up(sqrt(a.h))};}
struct P{I x,y;};
P operator-(P a,P b){return {a.x-b.x,a.y-b.y};}
P operator+(P a,P b){return {a.x+b.x,a.y+b.y};}
P operator*(I c,P a){return {c*a.x,c*a.y};}
P rot(P a){return {I(0)-a.y,a.x};}
I norm(P a){return sq(a.x)+sq(a.y);}
struct Step {int k,i,j; I sign,r2,s2,fourrs;};
struct Clearance{int a,b,c,d; double mm;};
struct Machine{
    vector<Clearance> tests;
    double scale=1;
    vector<P> p;
    vector<Step> chain;
    I crank;
    double threshold2=0,lower=1;
    long long count=0,leaves=0;
    int deepest=0;
    bool center(int q,I t){
        // (1-t², 2t)/(1+t²), rotated through q right angles, 0 <= t <= 1.
        I tt=sq(t),den=inv(1+tt);
        P u{(1-tt)*den,2*t*den};for(int i=0;i<q;i++)u=rot(u);
        p[1]=p[0]+crank*u;
        double low=1;
        for(auto &s:chain){
            P v=p[s.j]-p[s.i];I dd=norm(v);
            if(!(dd.l>0))return false;
            I c=s.r2+s.s2-dd,disc=s.fourrs-sq(c);
            if(!(disc.l>0))return false;
            double sin2=down(disc.l/s.fourrs.h);
            if(!(sin2>threshold2))return false;
            low=min(low,sin2);
            I g=inv(2*dd),a=(dd+s.r2-s.s2)*g,b=s.sign*root(disc)*g;
            p[s.k]=p[s.i]+a*v+b*rot(v);
        }
        return true;
    }
    static I dot(P a,P b){return a.x*b.x+a.y*b.y;}
    static I cross(P a,P b){return a.x*b.y-a.y*b.x;}
    static double mag(I a){return max(abs(a.l),abs(a.h));}
    bool separated(P a,P b,P c,P d,double gap){
        auto axis=[&](double x,double y){
            P e{I(x),I(y)};
            I w=dot(a,e),v=dot(b,e),u=dot(c,e),z=dot(d,e);
            double dist=max(down(min(w.l,v.l)-max(u.h,z.h)),down(min(u.l,z.l)-max(w.h,v.h)));
            if(!(dist>0))return false;
            return down(dist*scale)>up(gap*up(sqrt(norm(e).h)));
        };
        if(axis(1,0)||axis(0,1))return true;
        auto mid=[](I x){return .5*(x.l+x.h);};
        auto normal=[&](P p,P q){return axis(mid(p.y)-mid(q.y),mid(q.x)-mid(p.x));};
        auto chord=[&](P p,P q){return axis(mid(p.x)-mid(q.x),mid(p.y)-mid(q.y));};
        return normal(a,b)||normal(c,d)||chord(a,c)||chord(b,c)||chord(a,d)||chord(b,d);
    }
    bool one(int q,I t){
        double mid=(t.l+t.h)*.5;
        if(!center(q,mid))return false;
        double h=up(max(mid-t.l,t.h-mid));
        P b[64]={},v[64]={};
        assert(p.size()<=64);
        for(size_t j=0;j<p.size();j++)b[j]=p[j];
        I den=inv(sq(1+sq(t)));
        P u{(-4*t)*den,2*(1-sq(t))*den};
        for(int i=0;i<q;i++)u=rot(u);
        v[1]=crank*u;b[1]=p[1]+I(-h,h)*v[1];
        double low=1;
        for(auto&s:chain){
            // Joint k stays inside this box by the first-exit argument. While inside
            // it, a nonzero determinant fixes the same branch, and hence its velocity.
            double dx=1.e-16,dy=dx;bool good=false;
            for(int pass=0;pass<5;pass++){
                P box=p[s.k]+P{I(-dx,dx),I(-dy,dy)};
                P a=box-b[s.i],c=box-b[s.j];
                I det=cross(a,c)*s.sign;
                if(!(det.l>0))return false;
                double sin2=down(down(det.l*det.l)/up(.25*s.fourrs.h));
                if(!(sin2>threshold2))return false;
                I da=dot(a,v[s.i]),dc=dot(c,v[s.j]);
                P w=(s.sign*inv(det))*P{da*c.y-dc*a.y,a.x*dc-c.x*da};
                double nx=up(mag(w.x)*h),ny=up(mag(w.y)*h);
                if(nx<dx&&ny<dy){
                    low=min(low,sin2);good=true;
                    v[s.k]=w;b[s.k]=p[s.k]+I(-h,h)*w;break;
                }
                dx=max(dx,1.35*nx);dy=max(dy,1.35*ny);
            }
            if(!good)return false;
        }
        for(auto&f:tests)
            if(!separated(b[f.a],b[f.b],b[f.c],b[f.d],f.mm))return false;
        lower=min(lower,low);return true;
    }
    bool split(int q,double a,double b,int depth=0){
        if(++count>4000000)return false;
        if(one(q,I(a,b))){leaves++; deepest=max(deepest,depth);return true;}
        if(depth>=45)return false;
        double m=(a+b)*0.5;
        return split(q,a,m,depth+1)&&split(q,m,b,depth+1);
    }
    void read(){
        int n,m;cin>>n>>m>>threshold2;
        p.resize(n);for(auto&v:p){double x,y;cin>>x>>y;v={I(x),I(y)};}
        crank=root(norm(p[1]-p[0]));
        for(int z=0;z<m;z++){
            int k,i,j;cin>>k>>i>>j;
            P v=p[j]-p[i],w=p[k]-p[i];
            I a=norm(w), b=norm(p[k]-p[j]),cross=v.x*w.y-v.y*w.x;
            assert(cross.l>0||cross.h<0);
            chain.push_back({k,i,j,I(cross.l>0?1:-1),a,b,4*a*b});
        }
        int count=0;cin>>scale>>count;
        for(int i=0;i<count;i++){
            Clearance f;cin>>f.a>>f.b>>f.c>>f.d>>f.mm;
            tests.push_back(f);
        }
    }
};
int main(){
    static_assert(numeric_limits<double>::is_iec559);
    string k;
    while(cin>>k){
        Machine m;m.read();bool ok=true;
        for(int q=0;q<4&&ok;q++)ok=m.split(q,0,1);
        cout<<k<<","<<ok<<","<<m.leaves<<","<<m.deepest<<","<<setprecision(17)<<(ok?m.lower:0)<<endl;
    }
}
