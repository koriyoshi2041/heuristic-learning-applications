// Launch one late reader on a completed byte at step 1359; test its first copy at step 1510.
// Conditional sparse update: recompute cells whose own state or a neighbor has
// changed since the preceding update. At t=0 all nonzero cells are changes.
#include <cstdio>
#include <vector>
#include <string>
#include <array>
#include <cassert>
#include <algorithm>
using namespace std;
using U=unsigned char;
constexpr int W=356,H=1040,X=65,Y=1000;
U lut[32768],seeds[8][150],a[W*H];
int todo_tag[W*H],tick;
int pos(int x,int y){return (Y+y)*W+X+x;}
int dist(int x,int y,int b,bool rotate){
 int result=0;
 for(int i=0;i<150;i++)result+=a[pos(x+i%15,y+i/15)]!=seeds[b?5:3][rotate?149-i:i];
 return result;
}
vector<int> todo;vector<pair<int,U>> delta;
void mark(int i){assert(i%W>2&&i%W<W-3&&i/W>2&&i/W<H-3);
 for(int k:{i-W,i-1,i,i+1,i+W})if(todo_tag[k]!=tick){todo_tag[k]=tick;todo.push_back(k);}
}
void step(){
 delta.clear();
 for(int i:todo){
  U next=lut[(a[i]<<12)|(a[i-W]<<9)|(a[i+1]<<6)|(a[i+W]<<3)|a[i-1]];
  if(a[i]!=next)delta.push_back({i,next});
 }
 ++tick;todo.clear();
 for(auto [i,v]:delta){a[i]=v;mark(i);}
}
const char* word[]={"071071","107107"};
int main(){
 FILE*in=fopen("../lineages.in","rb");assert(fread(lut,1,32768,in)==32768);assert(fread(seeds,1,1200,in)==1200);fclose(in);
 puts("byte,probe,input,fronts,trail,reader_misses,flips");
 int tot=0,errors=0;
 for(int probe=1;probe<=8;probe++)for(int n=0;n<256;n++){
  ++tick;todo.clear();fill(a,a+W*H,0);int d=26+probe*22;
  for(int i=0;i<150;i++){
   int k=pos(i%15,i/15);a[k]=seeds[3][i];mark(k);
   
  }
  string target,actual,seen;int flips=0,reader=0;
  for(int i=0;i<8;i++)target+=char('0'+((n>>(7-i))&1));
  int steps=151*(probe?10:13); int y=-14-((8-probe)*151+1)/2; d=probe*11+15;
  for(int t=0;t<=steps;t++){
   int r=t/151;
   if(t%151==104 && r<8){
    int v=target[r]-'0';int off=pos(11*r+11,8);
    bool diff=false;
    for(int i=0;i<6;i++){
      U x=word[v][i]-'0';
      if(a[off+i]!=x){a[off+i]=x;mark(off+i);diff=true;}
    }
    flips+=diff;
   }
   if(probe&&t==151*9){
    for(int i=0;i<150;i++){
     int k=pos(d+i%15,y+i/15);assert(a[k]==0);
     a[k]=seeds[3][149-i];mark(k);
    }
   }
   if(t>0&&t%151==0){
    int x=r*11;
    char c=!dist(x,0,0,false)?'0':!dist(x,0,1,false)?'1':'?';
    actual+=c;
    assert(c==target[min(7,r-1)]);
    if(probe&&t==steps){
     reader=dist(d-11,y,0,true);
     if(t<steps)assert(reader==0);
    }
   }
   if(t<steps)step();
  }
  if(probe){
   tot++;
   if((reader>0)!=(target[probe-1]=='1'))errors++;
  }else{
   for(int i=1;i<=12;i++){
    int k=pos(i*11+8,-1);
    int b=a[k]!=0;
    seen+=char('0'+b);
    assert(b==target[min(7,i-1)]-'0');
   }
  }
  printf("%d,%d,%s,%s,%s,%d,%d\n",n,probe,target.c_str(),actual.c_str(),seen.c_str(),reader,flips);
  if(n==255)fprintf(stderr,"probe=%d, total=%d, errors=%d\n",probe,tot,errors);
 }
}
