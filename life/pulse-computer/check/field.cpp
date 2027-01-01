// Independent, synchronous scalar-grid replay. All coordinates and their 6-neighborhood
// are rebuilt from polylines. Runtime knows only undirected adjacency and scalar values.
#include <array>
#include <vector>
#include <string>
#include <iostream>
#include <cmath>
#include <algorithm>
#include <unordered_map>
#include <map>
#include <cstdio>
#include <cstdlib>
#include <chrono>
using namespace std;
using Point=array<int,3>;
struct Hash{size_t operator()(const Point& a)const{
 uint64_t t=(uint64_t(a[0]+4096)<<40)+(uint64_t(a[1]+4096)<<20)+uint64_t(a[2]+4096);return (t^(t>>29))*0x9e3779b97f4a7c15ULL;
}};
void require(bool ok,const string &msg){if(!ok){cerr<<msg<<endl;exit(1);}}
const int d[3]={128,224,320};
struct Cell{int n[4]={};int v=0,q=0,seen=-1,degree=0;};
vector<Cell> cell(1);
vector<Point> pos(1);
unordered_map<Point,int,Hash> index3;
map<string,int> site,threshold;
vector<vector<int>> wires;
vector<int> A,B;
int width,tick,declared,vcount,pcount,clockId;
long long adjacency=0,edges=0;
int insert(Point u,int phase,string name){
 bool vertex=!name.empty();int k=vertex?threshold.at(name):1;
 require(!vertex||phase==0,"Nonzero vertex phase");
 int id=cell.size();auto [it,ok]=index3.emplace(u,id);
 if(!ok){
    require(vertex&&site.count(name)&&site[name]==it->second,"Overlapping wires or mismatched junction");
    return it->second;
 }
 if(vertex){require(!site.count(name),"Duplicate vertex");site[name]=id;}
 cell.emplace_back();pos.push_back(u);cell[id].v=cell[id].q=2*phase+k;return id;
}
void geometry(){
 cin>>width>>tick>>declared>>vcount>>pcount;
 index3.reserve(declared*2);
 for(int i=0;i<vcount;i++){string name;int k;cin>>name>>k;threshold[name]=k;}
 for(int i=0;i<pcount;i++){
  string a,b;int span,count;cin>>a>>b>>span>>count;
  Point u{};for(auto& v:u)cin>>v;
  vector<int> path={insert(u,0,a)};
  for(int j=1;j<count;j++){
   Point v;for(auto& z:v)cin>>z;int axis=-1;
   for(int k=0;k<3;k++)if(v[k]!=u[k]){require(axis<0,"Diagonal segment");axis=k;}
   require(axis>=0,"Zero segment");
   while(v!=u){
    u[axis]+=v[axis]>u[axis]?1:-1;
    int t=path.size();
    path.push_back(insert(u,t%3,t==span?b:""));
   }
  }
  require(int(path.size())==span+1,"Declared span mismatch");edges+=span;
  if(b=="A"||b=="B"){
    auto& vec=b=="A"?A:B;
    for(int k=0;k<width;k++){require(span>k*tick,"Readout exceeds return line");vec.push_back(path[span-k*tick]);}
  }
  if(b=="E"){require(span>(width-1)*tick,"Clock line too short");clockId=path[span-(width-1)*tick];}
  wires.push_back(std::move(path));
 }
 require(cin.good()&&cell.size()==declared+1&&site.size()==vcount&&A.size()==width&&B.size()==width&&clockId,"Read geometry mismatch");
 for(int i=1;i<=declared;i++){
  auto& c=cell[i];for(int axis=0;axis<3;axis++)for(int dir:{-1,1}){
    Point u=pos[i];u[axis]+=dir;
    auto it=index3.find(u);if(it==index3.end())continue;
    require(c.degree<4,"Excess neighbors");c.n[c.degree++]=it->second;adjacency++;
  }
 }
 // Account for every actual coordinate adjacency, exactly once.
 vector<unsigned> marks(declared+1);
 for(auto &path:wires)for(int k=1;k<int(path.size());k++){
   int p=path[k-1],q=path[k];if(p>q)swap(p,q);
   const auto& a=cell[p];int j=0;while(j<a.degree&&a.n[j]!=q)j++;
   require(j<a.degree&&!(marks[p]>>j&1),"Missing or duplicated edge");
   marks[p]|=1u<<j;
 }
 require(adjacency==2*edges,"Unexpected spatial adjacency");
 cout<<"cells "<<declared<<" vertices "<<site.size()<<" paths "<<wires.size()<<" undirected_neighbors "<<adjacency/2<<" unplanned 0"<<endl;
}
double window(double delta,double a,double b){
 delta=abs(delta);
 if(delta<=a)return 1.;if(delta>=b)return 0.;
 double u=(delta-a)/(b-a);
 return 1.-u*u*u*(10.+u*(6.*u-15.));
}
int scalar(int x,int neighbors){
 double U=(4096.*x+neighbors)/512.,u=x;bool middle=false;
 for(int i=0;i<3;i++)for(int k=1;k<=2;k++){
  const int q=2*i+k;
  double rise=window(U-(4096.*q+k*d[(i+2)%3]+12.)/512.,.024,.035);
  double fall=window(U-4096.*(q+d[i])/512.-1.5,1.6,2.5);
  if((rise>0.&&rise<1.)||(fall>0.&&fall<1.))middle=true;
  u+=d[i]*(rise-fall);
 }
 if(middle)return -1;
 return int(clamp(u,0.,512.));
}
// Index by the actual central value and actual neighbor sum. A transition
// in a smoothing shoulder aborts the exact-integer verification instead of rounding.
static int lut[513][3073];
void tables(){
 for(int x=0;x<=512;x++)for(int y=0;y<=3072;y++)lut[x][y]=scalar(x,y);
 for(int y=0;y<=3072;y++)require(lut[0][y]==0,"Vacuum response");
 for(int i=1;i<=declared;i++){
  Cell& c=cell[i];int sum=0;for(int j:c.n)sum+=cell[j].q;
  require(lut[c.q][sum]==c.q,"Unstable resting value");
 }
}
int readword(const vector<int>& ids){
 int v=0;
 for(int k=0;k<int(ids.size());k++){
  auto& c=cell[ids[k]];
  require(c.v==c.q||c.v==c.q+128,"Unexpected endpoint value");
  if(c.v!=c.q)v|=1<<k;
 }return v;
}
int main(int argc,char **argv){
 auto start=chrono::steady_clock::now();
 geometry();tables();
 const int rounds=argc>1?atoi(argv[1]):384;
 vector<int> hot,next;hot.reserve(256);next.reserve(256);
 for(string name:{"B","K","S0","S1","L0","L1"})hot.push_back(site.at(name));
 hot.push_back(clockId);
 for(int i:hot)cell[i].v+=d[(cell[i].q-1)/2];
 vector<int> initial;for(auto &c:cell)initial.push_back(c.v);
 long long evaluations=0;
 int peak=hot.size(),firstEqual=0,bad=0;int expectedA=0,expectedB=1;
 FILE *csv=fopen(argc>2?argv[2]:"period.csv","w");
 fprintf(csv,"round,step,A,B,expected_A,expected_B,P,C,pulses,different_cells\n");
 Cell *f=cell.data();
 const int stride=width*tick,mask=(1<<width)-1;
 for(int r=0;r<=rounds;r++){
  int a=readword(A),b=readword(B),p=readword({site.at("P")}),c=readword({site.at("C")});
  int diff=0,count=0;
  for(int i=1;i<=declared;i++){diff+=initial[i]!=f[i].v;count+=f[i].q!=f[i].v;}
  require(count==hot.size(),"Active set mismatch");
  if(!diff&&r&&!firstEqual)firstEqual=r;
  fprintf(csv,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",r,r*stride,a,b,expectedA,expectedB,p,c,count,diff);
  fflush(csv);
  if((r<=5)||!(r%32)||r==rounds){
   double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
   printf("round %d t %d A %d B %d P %d C %d hot %d diff %d elapsed %.3f\n",r,r*stride,a,b,p,c,count,diff,elapsed);fflush(stdout);
  }
  if(a!=expectedA||b!=expectedB||p!=(r&1)||c!=0){
    cerr<<"First divergence from Fibonacci/PC oracle at round "<<r<<" vs "<<expectedA<<","<<expectedB<<endl;bad++;if(bad==1)break;
  }
  int h=(expectedA+expectedB)&mask;expectedA=expectedB;expectedB=h;
  if(r==rounds)break;
  for(int step=r*stride;step<(r+1)*stride;step++){
   next.clear();
   auto test=[&](int i){
    auto& x=f[i];
    if(x.seen==step)return;x.seen=step;
    int sum=f[x.n[0]].v+f[x.n[1]].v+f[x.n[2]].v+f[x.n[3]].v;
    int v=lut[x.v][sum];evaluations++;
    if(__builtin_expect(v<0,0)){cerr<<"Shoulder t="<<step<<" value="<<x.v<<" nbr="<<sum<<" id="<<i<<endl;exit(2);}
    if(v!=x.q){
      if(__builtin_expect(v!=x.q+d[(x.q-1)/2],0)){cerr<<"Nonstandard level"<<endl;exit(3);}
      next.push_back(i);
    }
   };
   for(int i:hot){
      test(i);auto& x=f[i];
      for(int j=0;j<x.degree;j++)test(x.n[j]);
   }
   for(int i:hot)f[i].v=f[i].q;
   for(int i:next)f[i].v=f[i].q+d[(f[i].q-1)/2];
   next.swap(hot);
   if(hot.size()>peak)peak=hot.size();
   if(step+1==18432){
     int probe=0;for(int i=1;i<=declared;i++)probe+=f[i].v!=initial[i];
     printf("step %d different_cells %d (period divided by 1193)\n",step+1,probe);fflush(stdout);
   }
  }
 }
 fclose(csv);
 printf("evaluations %lld peak %d first_return %d errors %d\n",evaluations,peak,firstEqual,bad);
 if(bad||(rounds==384&&firstEqual!=384))return 4;
}
