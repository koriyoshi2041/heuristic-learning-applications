#include "mid.h"
double shortv(State a,int tick,int hz,double sec){
 double start=center(a.p),v=0;
 for(int j=0;j<round(hz*sec);j++)moveone(a,tick+j,hz);
 return mom(a).x/7;
}
int main(){
 const double period=1./(2.2+1.4*tanh(g[0]));
 #ifdef HELDOUT
 ofstream f("mid_adapt_test.csv");
 #else
 ofstream f("mid_adapt_pilot.csv");
 #endif
 f<<"hz,sample,sec,threshold,at,score,attempts,base,clock,clock_tail,post,tail,frame\n"<<setprecision(10);
 for(int hz:{180,360,720}){
 #ifdef HELDOUT
 for(int sample=201;sample<329;sample++){
 #else
 for(int sample=80;sample<100;sample++){
 #endif
   State a=start_body(hz,1,sample,.001);
   vector<State> frames;
   for(int s=0;s<=9*hz;s++){frames.push_back(a);moveone(a,s,hz);}
   int t=hz*177/30;
   auto clock=delta(rotate_pair(frames[t],4,6,999),t,hz);
 #ifdef HELDOUT
   for(double sec:{SEC})for(double threshold:{TH}){
 #else
   for(double sec:{.5,1.,1.5})for(double threshold:{.2,.0,-.2}){
 #endif
    int at=-1,n=0;double score=0;
    for(int k=-10;k<=10&&at<0;k++)for(int dt=-2;dt<=2;dt++){
      int tick=round((5.9+k*period)*hz)+dt*(hz/180);
      auto b=rotate_pair(frames[tick],4,6,999);
      score=shortv(b,tick,hz,sec);n++;
      if(score<threshold){at=tick;break;}
    }
    if(at<0)at=hz*9;
    auto post=at==hz*9?delta(frames[at],at,hz):delta(rotate_pair(frames[at],4,6,999),at,hz);
    auto base=delta(frames[at],at,hz);
    f<<hz<<","<<sample<<","<<sec<<","<<threshold<<","<<double(at)/hz<<","<<score<<","<<n<<","<<base.d<<","<<clock.d<<","<<clock.tail<<","<<post.d<<","<<post.tail<<","<<at<<"\n";
   }
 }
 f.flush();
 }
}
