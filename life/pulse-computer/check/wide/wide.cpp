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
void require(bool ok,const string &msg){if(!ok){cerr<<msg<<endl;exit(1);}}
const int d[3]={128,224,320};

// One sortable array plus one Cell per coordinate. No voxel box or per-path cell lists.
struct Cell{int n[4]={};int seen=-1;uint16_t v=0;uint8_t q=0,degree=0;};
struct Record{uint64_t code;int id;bool operator<(const Record&r)const{return code<r.code;}};
vector<Cell> cell;
vector<Record> points;
map<string,int> site,threshold;
map<string,uint64_t> fixedpos;
vector<int> A,B;
int width,tick,declared,vcount,pcount,clockId;
long long edges=0,neighbors=0;
uint64_t pack(Point u){
 uint64_t key=0;
 for(int x:u){
  int v=x+32768;
  if(v<=0||v>=(1<<21)-1){cerr<<"Coordinate overflow"<<endl;exit(5);}
  key=(key<<21)|v;
 }
 return key;
}
int insert(Point u,int phase,const string *name){
 uint64_t key=pack(u);int k=1;
 if(name){
  if(phase!=0){cerr<<"Vertex phase mismatch"<<endl;exit(5);}
  k=threshold.at(*name);
  if(site.count(*name)){
    require(fixedpos[*name]==key,"Mismatched shared vertex coordinates");return site.at(*name);
  }
  fixedpos[*name]=key;site[*name]=cell.size();
 }
 int id=cell.size();points.push_back({key,id});cell.emplace_back();
 auto&c=cell.back();c.v=c.q=2*phase+k;
 return id;
}
void geometry(){
 cin>>width>>tick>>declared>>vcount>>pcount;
 points.reserve(declared);cell.reserve(declared+1);cell.emplace_back();
 for(int i=0;i<vcount;i++){string name;int k;cin>>name>>k;threshold[name]=k;}
 A.resize(width);B.resize(width);
 for(int i=0;i<pcount;i++){
  string a,b;int span,count;cin>>a>>b>>span>>count;
  Point u{};for(auto&v:u)cin>>v;
  insert(u,0,&a);int t=0;
  bool isE=b=="E",isA=b=="A",isB=b=="B";
  require(span>1,"Wire needs unique interior");
  for(int j=1;j<count;j++){
   Point v;for(auto&z:v)cin>>z;int axis=-1;
   for(int k=0;k<3;k++)if(v[k]!=u[k]){require(axis<0,"Diagonal segment");axis=k;}
   require(axis>=0,"Zero segment");
   while(v!=u){
    u[axis]+=v[axis]>u[axis]?1:-1;++t;
    int id=insert(u,t%3,t==span?&b:nullptr);
    if((isA||isB)&&(span-t)%tick==0&&(span-t)/tick<width)(isA?A:B)[(span-t)/tick]=id;
    if(isE&&span-t==(width-1)*tick)clockId=id;
   }
  }
  require(t==span,"Declared span mismatch");edges+=span;
 }
 require(cin.good()&&cell.size()==declared+1&&site.size()==vcount&&clockId,"Read geometry mismatch");
 for(int i=0;i<width;i++)require(A[i]&&B[i],"Missing data port");
 sort(points.begin(),points.end());
 for(int i=1;i<declared;i++)if(points[i-1].code==points[i].code){cerr<<"Repeated coordinates"<<endl;exit(5);}
 // Since every pair of polyline neighbors necessarily shares a face and every interior
 // is unique, equality of counts proves there are no unintended adjacencies.
 for(int shift:{0,21,42}){
  size_t j=0;
  for(auto u:points){
   uint64_t key=u.code+(1ULL<<shift);
   while(j<points.size()&&points[j].code<key)++j;
   if(j==points.size())break;
   if(points[j].code==key){
    int a=u.id,b=points[j].id;
    auto& x=cell[a];auto& y=cell[b];
    if(x.degree>=4||y.degree>=4){cerr<<"Extra neighbors"<<endl;exit(6);}
    x.n[x.degree++]=b;y.n[y.degree++]=a;++neighbors;
   }
  }
 }
 require(neighbors==edges,"Unplanned face adjacency");
 vector<Record>().swap(points);
 cout<<"cells "<<declared<<" vertices "<<site.size()<<" paths "<<pcount<<" neighbors "<<neighbors<<" extra 0 tick "<<tick<<endl;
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

int main(){
 auto start=chrono::steady_clock::now();geometry();tables();
 vector<int> pc={site.at("P"),site.at("P1"),site.at("P2")},rom;
 vector<int> hot={site.at("B"),site.at("K"),clockId},next;hot.reserve(256);next.reserve(256);
 int program[]={3,3,2,3,1,3,0,3};
 for(int i=0;i<8;i++)for(int j=0;j<3;j++){
  string n=string(1,"SLJ"[j])+to_string(i);int id=site.at(n);
  rom.push_back(id);if(program[i]>>j&1)hot.push_back(id);
 }
 for(int id:hot)cell[id].v+=d[(cell[id].q-1)/2];
 int peak=hot.size();long long evaluations=0;
 FILE *csv=fopen("raw.csv","w");fprintf(csv,"tick,step,A,B,PC,C,K,ROM,pulses\n");
 Cell *f=cell.data();
 for(int step=0;step<=24*width*tick;step++){
   if(step%tick==0){
    int i=step/tick;
    int a=readword(A),b=readword(B),p=readword(pc),c=readword({site.at("C")}),k=readword({site.at("K")}),r=readword(rom);
    fprintf(csv,"%d,%d,%d,%d,%d,%d,%d,%d,%zu\n",i,step,a,b,p,c,k,r,hot.size());fflush(csv);
    if(i%width==0){
     double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
     printf("round %2d step %d A %d B %d PC %d C %d K %d ROM %06x pulses %zu time %.3f\n",i/width,step,a,b,p,c,k,r,hot.size(),elapsed);fflush(stdout);
    }
    if(i==24*width)break;
   }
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

 }
 fclose(csv);cout<<"updates "<<evaluations<<" peak "<<peak<<endl;
}
