#include "mid.h"
int main(){
 const double period=1./(2.2+1.4*tanh(g[0]));
 ofstream f("mid_openloop.csv");f<<setprecision(10);
 f<<"hz,part,sample,tick,base,post,tail,success\n";
 for(int hz:{180,360,720}){
  vector<int> ticks;
  for(int k=-10;k<=10;k++)for(int dt=-2;dt<=2;dt++)
    ticks.push_back(round((5.9+k*period)*hz)+dt*(hz/180));
  int counts[105]={}; int best=0;
  for(int part:{0,1}) {
   for(int sample=(part?201:80);sample<(part?329:100);sample++){
    State a=start_body(hz,1,sample,.001);
    vector<State> frames;
    for(int s=0;s<=9*hz;s++){frames.push_back(a);moveone(a,s,hz);}
    for(int i=0;i<105;i++)if(part==0||i==best){
      int t=ticks[i];
      auto base=delta(frames[t],t,hz);
      auto post=delta(rotate_pair(frames[t],4,6,999),t,hz);
      bool good=base.d>4&&post.d<-1&&post.tail<-1;
      f<<hz<<","<<part<<","<<sample<<","<<t<<","<<base.d<<","<<post.d<<","<<post.tail<<","<<good<<"\n";
      if(part==0)counts[i]+=good;
    }
   }
   best=max_element(counts,counts+105)-counts;f.flush();
  }
 }
}
