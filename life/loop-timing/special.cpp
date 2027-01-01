// Test replication of a point edit and all subsets of the six-cell intervention.
#include <iostream>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <cassert>
#include <array>
#include <cstring>
using namespace std;
constexpr int N=340,C=154,B=N*C+C,L=N*N;
using cell=unsigned char;
cell table[32768],covered[32768],seed[5][150],refgrid[152][L],alt[2][L],marked[L];
int list1[L],list2[L],sites[L],label[]={8,1,2,4,6};
int read_cell(){int v;cin>>v;assert(cin&&v>=0&&v<8);return v;}
inline int code(const cell *a,int j){
 return (a[j]<<12)+(a[j-N]<<9)+(a[j+1]<<6)+(a[j+N]<<3)+a[j-1];
}
struct Stat{long long count=0,orig=0,comb=0,line=0,one=0,two=0;};
Stat stats[12];
long long found=0, exact=0;
void trial(int t,int j,int stride,int len,int move, int value=0){
 const auto *b=refgrid[t];
 int *src=list1,*dst=list2;int ns=0,np=0;
 auto *f=alt[0],*g=alt[1];
 if(move==1){
  f[j]=b[j]^value;src[ns++]=j;
 }else for(int i=0;i<6;i++)if(value&(1<<i)){
  int p=j+i;
  int v=b[j+((i+1)%6)];
  if(v!=b[p]){src[ns++]=p;f[p]=(cell)(b[p]^v);}
 }
 if(!ns)return;
 Stat &st=stats[len];st.count++;
 for(int k=t;k<151&&ns;k++){
  const cell *r=refgrid[k],*r1=refgrid[k+1];np=0;
  for(int i=0;i<ns;i++){
   int h=src[i];
   for(int q:{h,h-1,h+1,h-N,h+N})if(!marked[q]){marked[q]=1;sites[np++]=q;}
  }
  int nn=0;
  for(int k=0;k<np;k++){
   int q=sites[k];marked[q]=0;
   int v=table[code(f,q)^code(r,q)]^r1[q];
   if(v){g[q]=v;dst[nn++]=q;}
  }
  for(int i=0;i<ns;i++)f[src[i]]=0;
  ns=nn;swap(src,dst);swap(f,g);
 }
 if(!ns){st.orig++;return;}
 if(move==1){
  int nf=0;
  for(int i=0;i<150;i++){
   int p=B+11+i%15+i/15*N;
   if((refgrid[151][p]^f[p])!=(B+i%15+i/15*N==j?value:seed[0][i])){nf=1;break;}
  }
  if(!nf)exact++;
 }
 for(int s=0;s<5;s++){
  int nf=0;
  for(int i=0;i<150;i++){
   int p=B+11+i%15+i/15*N;
   if((refgrid[151][p]^f[p])!=seed[s][i]){nf=1;break;}
  }
  if(!nf){
   if(!s)st.orig++;
   else {
    found++;
    if(s==1)st.one++;if(s==2)st.two++;if(s==3)st.line++;if(s==4)st.comb++;
    if(move==0)assert(value==63&&s==4);
   }
  }
 }
 for(int i=0;i<ns;i++)f[src[i]]=0;
}
int main(){
 for(int i=0;i<32768;i++){table[i]=read_cell();covered[i]=read_cell();}
 for(auto &q:seed)for(auto &x:q)x=read_cell();
 for(int i=0;i<150;i++)refgrid[0][B+i%15+i/15*N]=seed[0][i];
 for(int k=0;k<151;k++){
  auto *r=refgrid[k];
  for(int j=N+1;j<L-N-1;j++)refgrid[k+1][j]=table[code(r,j)];
 }
 for(int i=0;i<150;i++)assert(refgrid[151][B+11+i%15+i/15*N]==seed[0][i]);
 for(int y=0;y<10;y++)for(int x=0;x<15;x++)for(int v=0;v<8;v++){
  int j=B+y*N+x;
  if(v!=refgrid[0][j])trial(0,j,1,1,1,v);
 }
 puts("test,trials,hits");
 printf("single_site_self_copy,%lld,%lld\n",stats[1].count,exact);
 for(int sub=1;sub<64;sub++)trial(110,B+8*N+11,1,6,0,sub);
 printf("nonempty_subsets_comb,%lld,%lld\n",stats[6].count,stats[6].comb);
 assert(stats[1].count==1050 && stats[6].count==63 && stats[6].comb==1 && found==1);
}
