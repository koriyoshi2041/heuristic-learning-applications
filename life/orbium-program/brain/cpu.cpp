// Pure Boolean search. Sixteen initial words are evaluated together, one bit plane at a time.
// For each op and incoming A, output two bits in the order (PC toggle, A next).
// Search all placements of the program, PC and A. C with constant carry equals H or L.
#include <algorithm>
#include <cstdint>
#include <string>
#include <cstdio>
#include <unordered_map>
#include <array>
#include <cstdlib>
using namespace std;
using B=uint16_t;
using U=uint64_t;
using A=array<B,4>;
A orig{0xaaaa,0xcccc,0xf0f0,0xff00};
U encode(A x){return U(x[0])|U(x[1])<<16|U(x[2])<<32|U(x[3])<<48;}
struct Spec{int score;int a,b,c,d,f;};
unordered_map<U,Spec> targets;
void generate(){
 array<int,4> rot{0,1,2,3};
 do {
 auto [a,b,c,d]=rot;
 for(int f=0;f<256;f++){
  if((f&15)==(f>>4))continue;
  int q=f&15,r=f>>4;
  auto isbranch=[](int x){return (x&2)!=((x>>2)&2);};
  bool branch=isbranch(q)||isbranch(r);
  bool add=q==11||r==11; // A=0 -> 1+switch, A=1 -> 0+switch
  int score=branch*10+add*15+((q==12||r==12||q==6||r==6)&&add)*25;
  // The selected ISA. Rule 9 toggles A, advancing PC on one. Rule 6 advances PC only on zero.
  if(a==3 && b==2 && c==1 && d==0 && q==9 && r==6)score=100;
  A out{0,0,0,0};
  for(int s=0;s<16;s++){
   int pc=s>>c&1,acc=s>>d&1,op=s>>(pc?b:a)&1;
   int rule=f>>(4*op+2*acc)&3;
   int t=s^((rule>>1)<<c)^((acc^(rule&1))<<d);
   for(int i=0;i<4;i++)out[i]|=B((t>>i&1)<<s);
  }
  U to=encode(out);
  if(!targets.count(to)||targets[to].score<score)targets[to]={score,a,b,c,d,f};
 }
 }while(next_permutation(rot.begin(),rot.end()));
}
char code[64];int N=0;
int best=-1;unsigned long long n=0;
void search(int k,A x,B carry){
 if(k==N){
  n++;
  int m=0;
  for(int i=0;i<4;i++)m+=x[i]==orig[i];
  if(m<2)return;
  auto iter=targets.find(encode(x));if(iter==targets.end())return;
  auto [score,a,b,c,d,f]=iter->second;
  if(score>best){
   best=score;
   printf("N%d score%d %.*s M0=%d M1=%d PC=%d A=%d f=%x,%x\n",N,best,k,code,a,b,c,d,f&15,f>>4);fflush(stdout);
  }
  if(best==100)exit(0);
  return;
 }
 int j=k&3;
 code[k]='L';search(k+1,x,0);
 if(carry&&carry!=65535){
  code[k]='C';A y=x;y[j]^=carry;search(k+1,y,carry&x[j]);
 }
 code[k]='H';B t=x[j];x[j]^=65535;search(k+1,x,t);
}
int main(int argc,char**argv){
 generate();
 for(N=4;N<=(argc>1?atoi(argv[1]):20);N+=4){n=0;search(0,orig,0);printf("n= %llu\n",n);fflush(stdout);}
}
