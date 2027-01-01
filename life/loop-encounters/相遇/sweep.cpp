// Both source loops are present at t=0. Retain an empty guard around the complete active rectangle.
#include <cassert>
#include <cstdio>
#include <algorithm>
#include <array>
#include <string>
using namespace std;
using U=unsigned char;
constexpr int X=1220,Y=1220,W=2521,H=2451; int maxTime=1208;
static U lut[32768],seed[9][150],cab[2][W*H];
int pos(int x,int y){return (Y+y)*W+X+x;}
bool exact(U*a,int x,int y,int m,bool turn) {
 for(int i=0;i<150;i++)if(a[pos(x+i%15,y+i/15)]!=seed[m][turn?149-i:i])return false;
 return true;
}
void run(int lo,int hi,int distance,int gap,int edit,int sign) {
 int xl=-1,xr=distance+10,yt=-gap-1,yb=10;
 for(auto&b:cab)fill(b,b+W*H,0);
 auto a=cab[0],b=cab[1];
 for(int i=0;i<150;i++){
  a[pos(i%15,i/15)]=seed[lo][i];
  a[pos(distance-5+i%15,-gap+i/15)]=seed[hi][149-i];
 }
 string result;
 for(int t=0;t<=maxTime;t++) {
  if(edit&&t==edit){
    if(sign&1) a[pos(distance+1,-gap+12)]=0;
    if(sign&2) a[pos(8,-3)]=0;
  }
  if(t&&t%151==0){
    int shift=t/151*11;
    result+=exact(a,shift,0,lo,false)?'1':'0';
    result+=exact(a,distance-5-shift,-gap,hi,true)?'1':'0';
  }
  int p=xl-1,q=xr+1,r=yt-1,s=yb+1;
  assert(p+X>0&&q+X<W-1&&r+Y>0&&s+Y<H-1);
  for(int y=r;y<=s;y++){
    int l=pos(p,y),h=pos(q,y);
    for(int i=l;i<=h;i++)b[i]=lut[(a[i]<<12)|(a[i-W]<<9)|(a[i+1]<<6)|(a[i+W]<<3)|a[i-1]];
    if(b[l])xl=p;if(b[h])xr=q;
  }
  if(any_of(b+pos(p,r),b+pos(q,r)+1,[](U v){return v!=0;}))yt=r;
  if(any_of(b+pos(p,s),b+pos(q,s)+1,[](U v){return v!=0;}))yb=s;
  swap(a,b);
 }
 printf("%d,%d,%d,%d,%d,%d,%s\n",lo,hi,distance,gap,edit,sign,result.c_str());
}
int main(int argc,char **argv){ if (argc>1) maxTime=atoi(argv[1]);
 FILE*f=fopen("../lineages.in","rb");assert(fread(lut,1,32768,f)==32768);assert(fread(seed[1],1,1200,f)==1200);fclose(f);
 printf("lower,upper,distance,gap,edit,mask,pass_lower_upper_each_round\n");
 for(int lo:{4,6})for(int hi:{4,6}){
   for(int edit:{0,144,145,146})for(int sign:{1,2,3})if((lo==6||!(sign&2))&&(hi==6||!(sign&1))&&edit)run(lo,hi,31,14,edit,sign);
   for(int dx=20;dx<=48;dx++){
    for(int dy=11;dy<=17;dy++)run(lo,hi,dx,dy,0,0);
    fflush(stdout);
   }
 }
}
