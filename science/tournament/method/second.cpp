#include <algorithm>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <random>
#include <cassert>
using namespace std;
using Rule=long(*)(long*,long*,long*,long*,float*,long*);
extern "C" Rule a_table[],b_table[];
// 0 = cooperate, 1 = defect; no horizon or opponent information.
int choose(int *me,int *them,int n,int mode){
 if(!n)return 0;
 if(mode==1)return them[n-1];
 if(mode==2)return (n>=2 && them[n-1] && them[n-2]);
 if(mode==3)return count(them,them+n,1)>0;
 if(n<=4)return them[n-1];
 int num=count(them+max(0,n-20),them+n,1);
 if(mode!=4 && n>=12 && num>=6){
  int trial=0,reply=0,reject=0,accept=0;
  for(int j=max(1,n-24);j<n;j++){
   if(me[j-1]){reply++; accept+=1-them[j];}
   else{trial++;reject+=them[j];}
  }
  if(trial>=4 && reject*5>=trial*2 && reply>=2 && accept*4>=reply)return 1;
  if(n>=20 && num>=9)return 1;
 }
 if(mode!=5 && num<6)return them[n-1] && them[n-2];
 return them[n-1];
}
int act(Rule *table,int id,int *me,int *them,int t,long myscore,long other,float r){
 if(id>=94)return choose(me,them,t,id-94);
 long j=t?them[t-1]:0,ja=t?me[t-1]:0,m=t+1;
 long a=table[id-31](&j,&m,&myscore,&other,&r,&ja);
 if(a!=0 && a!=1){fprintf(stderr,"invalid move %d %d %ld\n",id,t,a);abort();}
 return int(a);
}
struct Score{double a=0,b=0,am=0,bm=0;};
Score meet(int i,int j,int seed){
 mt19937 rng(seed);
 Score z;
 for(int len:{63,77,151,156,308}){
  int p[310],q[310],x=0,y=0;
  const int u[2][2]={{3,0},{5,1}};
  for(int t=0;t<len;t++){
   p[t]=act(a_table,i,p,q,t,x,y,(rng()>>8)/16777216.f);
   q[t]=act(b_table,j,q,p,t,y,x,(rng()>>8)/16777216.f);
   x+=u[p[t]][q[t]]; y+=u[q[t]][p[t]];
  }
  z.a+=x/755.;z.b+=y/755.;z.am+=x/(5.*len);z.bm+=y/(5.*len);
 }
 return z;
}
int main(int argc,char **argv){
 int reps=argc>1?atoi(argv[1]):100;
 FILE *out=fopen("second_scores.csv","w"),*diag=fopen("second_compare.csv","w");
 fprintf(out,"seed,id,original,augmented,original_match,augmented_match\n");
 fprintf(diag,"seed,opponent,mode,score,other,match_score\n");
 for(int r=0;r<reps;r++){
  double P[95][95]={},Q[95][95]={};
  for(int i=31;i<=94;i++)for(int j=i;j<=94;j++){
   Score v=meet(i,j,1000000+r*10000+i*100+j);
   if(i==j){P[i][i]=(v.a+v.b)/2;Q[i][i]=(v.am+v.bm)/2;}
   else{P[i][j]=v.a;P[j][i]=v.b;Q[i][j]=v.am;Q[j][i]=v.bm;}
  }
  for(int i=31;i<=94;i++){
   double a=0,b=0;
   for(int j=31;j<=93;j++){a+=P[i][j];b+=Q[i][j];}
   fprintf(out,"%d,%d,%.12f,%.12f,%.12f,%.12f\n",r,i,a/63,(a+P[i][94])/64,b/63,(b+Q[i][94])/64);
  }
  for(int j=31;j<=93;j++)for(int mode=0;mode<=5;mode++){
   Score v=meet(94+mode,j,9000000+r*100+j);
   fprintf(diag,"%d,%d,%d,%.12f,%.12f,%.12f\n",r,j,mode,v.a,v.b,v.am);
  }
  fflush(out);fflush(diag);
 }
}
