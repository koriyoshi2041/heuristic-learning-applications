// Rigid bars. One Jacobian row pair per tip position; record extrema of signed elbow cosine.
#include <cmath>
#include <cstring>
#include <algorithm>
constexpr int P=44;
struct Point {double x,y,X[P],Y[P];};
extern "C" int propagate(const double*p,const int*top,int n,int m,int guard,double*tip,double*ineq,double*last){
 const int d=2*n-2;
 Point v[22]={};
 for(int k=2;k<n;k++)if(top[3*k]<0){
    int a=2*k-4;v[k].x=p[a];v[k].y=p[a+1];v[k].X[a]=v[k].Y[a+1]=1;
 }
 for(int t=0;t<m+guard;t++){
    double u=(t<m?double(t)/(m-1):0);
    double a=t<m?p[d-2]+u*p[d-1]:(t-m)*6.283185307179586/guard;
    v[1].x=cos(a);v[1].y=sin(a);
    v[1].X[d-2]=t<m?-v[1].y:0;v[1].Y[d-2]=t<m?v[1].x:0;
    v[1].X[d-1]=-u*v[1].y;v[1].Y[d-1]=u*v[1].x;
    for(int k=3;k<n;k++){
        int j=top[3*k]; if(j<0)continue;
        const Point&l=v[j];const Point&r=v[top[3*k+1]];
        const int a=2*k-4,b=a+1;
        double L=p[a],R=p[b],x=r.x-l.x,y=r.y-l.y,h=x*x+y*y;
        double c=(L*L+R*R-h)/(2*L*R);
        if(std::abs(c)>=1||L<=0||R<=0||h<1e-14)return k;
        // The maxima over one full revolution determine the available motion before a toggle.
        int s=c>0?1:-1;
        double* bound=ineq+(a+(s>0))*(d+1);
        if(s*c>bound[0]){
            bound[0]=s*c;
            for(int i=0;i<d;i++)
             bound[i+1]=-(s/(L*R))*(x*(r.X[i]-l.X[i])+y*(r.Y[i]-l.Y[i]));
            bound[a+1]+=s*(L-R*c)/(L*R);bound[b+1]+=s*(R-L*c)/(L*R);
        }
        double e=(1+(L*L-R*R)/h)*.5,f=top[3*k+2]*L*R*sqrt((1-c)*(1+c))/h;
        Point&z=v[k];
        z.x=l.x+e*x-f*y;z.y=l.y+e*y+f*x;
        double x1=z.x-l.x,x2=z.x-r.x,y1=z.y-l.y,y2=z.y-r.y,det=1/(x1*y2-x2*y1);
        for(int i=0;i<d;i++){
            // Differentiate the two squared-distance constraints implicitly.
            double dl=x1*l.X[i]+y1*l.Y[i],dr=x2*r.X[i]+y2*r.Y[i];
            z.X[i]=(y2*dl-y1*dr)*det;z.Y[i]=(x1*dr-x2*dl)*det;
        }
        z.X[a]+=y2*L*det;z.Y[a]-=x2*L*det;
        z.X[b]-=y1*R*det;z.Y[b]+=x1*R*det;
    }
    if(t==0)for(int i=0;i<n;i++){last[2*i]=v[i].x;last[2*i+1]=v[i].y;}
    if(t<m){
     auto&z=v[n-1];double*out=tip+2*(d+1)*t;
     out[0]=z.x;out[d+1]=z.y;
     std::copy_n(z.X,d,out+1);std::copy_n(z.Y,d,out+d+2);
    }
 }
 return 0;
}
