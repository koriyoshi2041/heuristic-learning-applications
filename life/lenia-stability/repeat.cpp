// A finite empty plane. Only cells whose radius-12 support can touch a nonzero source are evaluated.
// Compile with a C++17 compiler and without contraction. Input comes from repeat.py.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int N=1160, C=N/2, T=N*C+C;
struct Seed{int dy,dx;double value;};
vector<Seed> seed;
array<double,625> k;
struct Field{
    vector<double> a,u;
    vector<int> live;
    Field():a(N*N),u(N*N){}
    void emit(int y,int x,int count){
        for(auto q:seed){
            int dy=y+q.dy,dx=x+q.dx;
            for(int i=0;i<count;i++){
                int j=T+N*dy+dx;
                assert(a.at(j)==0.0);
                a[j]=q.value;
                live.push_back(j);
                int t=dy;dy=-dx;dx=t;
            }
        }
        sort(live.begin(),live.end());
    }
    void advance(int steps){
        array<int,N> lo,hi;
        for(int step=0;step<steps&&!live.empty();step++){
            lo.fill(N);hi.fill(-1);
            int first=N,last=0;
            for(auto j:live){
                int y=j/N,x=j%N;
                assert(min({y,x,N-1-y,N-1-x})>=13);
                first=min(first,y-12);last=max(last,y+12);
                for(int r=y-12;r<=y+12;r++){
                    lo[r]=min(lo[r],x-12);hi[r]=max(hi[r],x+12);
                    for(int i=0;i<25;i++)
                        u[N*r+x-12+i]+=k[25*(r-y+12)+i]*a[j];
                }
            }
            live.clear();
            for(int r=first;r<=last;r++)
                for(int j=N*r+lo[r];j<=N*r+hi[r];j++){
                    double z=u[j]-.15;
                    u[j]=0;
                    double g=max(0.,1-z*z/(9.*.014*.014));g*=g;
                    a[j]=clamp(a[j]+.1*(2*g*g-1),0.,1.);
                    if(a[j]>0.)live.push_back(j);
                }
        }
    }
    double read(int y=0,int x=0,int radius=20)const{
        double sum=0;
        for(int j:live){
            int dy=j/N-C-y,dx=j%N-C-x;
            if(dy*dy+dx*dx<=radius*radius)sum+=a[j];
        }
        return sum;
    }
};
void run(string bits, array<int,3> waits, double delta){
    Field f;
    for(int i=0;i<3;i++){
        if(bits[i]=='1')f.emit(-28,-11,4);
        f.advance(240);
        if(bits[i]=='1'){
            assert(f.a.at(T-3*N-2)>0. && f.a.at(T-3*N-2)+delta<1.);
            f.a[T-3*N-2]+=delta;
        }
        f.advance(waits[i]);double held=f.read();
        f.emit(-60,-23,1);f.advance(208);
        double reply=f.read(58,23);
        int value=reply<42.704824790876586;
        assert(value==bits[i]-'0' && f.read()==0.);
        cout<<bits<<','<<i+1<<','<<waits[i]<<','<<delta<<','<<held<<','<<reply<<','<<value<<','<<f.read()<<','<<f.read(0,0,N)<<'\n';
        if(!value)f.advance(80);
    }
}
int main(){
    for(double &v:k){cin>>v;v*=.99;}
    k[312]=.01;
    Seed x;
    while(cin>>x.dy>>x.dx>>x.value)seed.push_back(x);
    assert(seed.size()>20);
    cout<<setprecision(16)<<"bits,round,wait,perturb_if_one,pre_read,remote,decoded,post_read_local,post_read_total\n";
    run("101",{100,100,100},0.);
    run("101",{10000,100,100},.001);
    run("111",{3000,3000,3000},.001);
}
