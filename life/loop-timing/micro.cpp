// Exhaustive point mutations and adjacent swaps, using exact perturbations relative to the reference trajectory.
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
long long found=0;
void trial(int t,int j,int stride,int len,int move, int value=0){
 const auto *b=refgrid[t];
 int *src=list1,*dst=list2;int ns=0,np=0;
 auto *f=alt[0],*g=alt[1];
 for(int i=0;i<len;i++){
  int p=j+i*stride;
  int v=len==1?value:b[j+((i+move+len)%len)*stride];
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
    int outside=0;
    for(int i=0;i<ns;i++){int q=src[i];outside+=!(q%N>=C+11&&q%N<C+26&&q/N>=C&&q/N<C+10);}
    if(found<=1000){
      printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",t,j%N-C,j/N-C,stride==N,len,move,b[j],value,label[s],outside);fflush(stdout);
    }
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
 puts("t,x,y,vertical,length,rotate_left,old_first,replacement_if_single,variant,outside");
 fprintf(stderr,"length,trials,original,one,two,line,comb\n");
 for(int len=1;len<=6;len++){
  for(int t=150;t>=0;t--)for(int y=0;y<10;y++)for(int x=0;x<26;x++){
   int j=B+y*N+x;
   if(len==1){
    for(int v=0;v<8;v++)trial(t,j,1,1,0,v);
   }else{
    for(int h:{1,N}){
     if((h==1?x+len>26:y+len>10))continue;
     if(len>2){
      bool ok=true;
      for(int p=0;p<len;p++)if(refgrid[t][j+p*h]==2){ok=false;break;}
      if(!ok)continue;
     }
     trial(t,j,h,len,1);
     if(len>2)trial(t,j,h,len,-1);
    }
   }
  }
  auto &s=stats[len];fprintf(stderr,"%d,%lld,%lld,%lld,%lld,%lld,%lld\n",len,s.count,s.orig,s.one,s.two,s.line,s.comb);fflush(stderr);
  if(found&&len>=2)break;
 }
}
