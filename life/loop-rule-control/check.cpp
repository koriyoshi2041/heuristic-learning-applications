// A radius-one synchronous CA. Re-evaluate only a changed cell and its four neighbours.
// At 1,963 steps the causal cone stays strictly inside the 4,100 x 4,100 workspace.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
using namespace std;
constexpr int N=4100,C=1980,B=N*C+C;
using cell=unsigned char;
cell table[32768],covered[32768],A[150],D[150];
int read_cell(){int v;cin>>v;assert(cin&&v>=0&&v<8);return v;}
int main(){
 for(int i=0;i<32768;i++){table[i]=read_cell();covered[i]=read_cell();}
 for(auto &p:A)p=read_cell();
 for(auto &p:D)p=read_cell();
 cout<<"rule,edit,step,match_orig,match_comb,outside_diffs_at_151,first_nonempty_default_input_t,first_x,first_y,first_CNESW,pillar_height_x19,live_all\n";
 for(int clear:{0,1}){
  vector<cell> wt;
  for(int edit:{0,1}){
   vector<cell> a(N*N),mark(N*N);
   vector<int> front;
   for(int j=0;j<150;j++)a[B+j%15+j/15*N]=A[j];
   auto add=[&](int i){for(int j:{i,i-1,i+1,i-N,i+N})if(!mark[j]){mark[j]=1;front.push_back(j);}};
   for(int j=0;j<150;j++)add(B+j%15+j/15*N);
   int ft=-1,fx=0,fy=0,fs=0;
   for(int t=1;t<=151*13;t++){
    vector<pair<int,cell>> diffs;
    for(int j:front){
     mark[j]=0;
     int q=(a[j]<<12)+(a[j-N]<<9)+(a[j+1]<<6)+(a[j+N]<<3)+a[j-1];
     if(!covered[q] && a[j] && ft<0){
       ft=t-1;fx=j%N-C;fy=j/N-C;fs=q;
     }
     cell v=(clear&&!covered[q])?0:table[q];
     if(a[j]!=v)diffs.emplace_back(j,v);
    }
    front.clear();
    for(auto [j,v]:diffs){a[j]=v;add(j);}
    if(t==110&&edit){
     int start=B+N*8+11;
     for(int i=0;i<6;i++)assert(a[start+i]=="104104"[i]-'0');
     rotate(a.begin()+start,a.begin()+start+1,a.begin()+start+6);
     for(int i=0;i<6;i++)add(start+i);
    }
    int outside=-1;
    if(t==151){
     if(!edit)wt=a;
     else{
      outside=0;
      for(int j=0;j<N*N;j++)
       if(a[j]!=wt[j]&&!(j%N>=C+11&&j%N<C+26&&j/N>=C&&j/N<C+10))outside++;
     }
    }
    if(t%151==0){
     int z=B+(t/151)*11,m=0,n=0;
     for(int j=0;j<150;j++){cell x=a[z+j%15+j/15*N];m+=x==A[j];n+=x==D[j];}
     int h=0;
     while(h<1979&&a[B+19-(h+1)*N])h++;
     cout<<(clear?"clear":"golly")<<','<<edit<<','<<t<<','<<m<<','<<n<<',';
     if(outside>=0)cout<<outside;
     cout<<',';
     if(ft>=0)cout<<ft<<','<<fx<<','<<fy<<','<<oct<<fs<<dec;
     else cout<<",,,";
     cout<<','<<h<<','<<a.size()-count(a.begin(),a.end(),0)<<'\n';
     if(!clear){assert((edit?n:m)==150);if(edit&&t==151)assert(outside==0);}
    }
   }
  }
 }
}
