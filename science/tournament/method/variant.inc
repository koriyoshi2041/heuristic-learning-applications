int choose(int *me,int *them,int n,int mode){
 if(!n)return 0;
 if(mode==1)return them[n-1];
 if(mode==2)return (n>=2 && them[n-1] && them[n-2]);
 if(mode==3)return count(them,them+n,1)>0;
 if(!count(them,them+n,1))return 0;
 if(n>=4 && mode!=4){
  int a=0,b=0,c=0,d=0;
  for(int j=max(1,n-36);j<n;j++){
   if(me[j-1]){b++; d+=1-them[j];}
   else{a++; c+=them[j];}
  }
  if(b>=2 && d==b && c>=2)return 1;
  if(b>=5 && a>=5 && d*a+c*b>=a*b*.8 && c>=4)return 1;
  if(b>=8 && d*2>=b && c>=3)return 1;
 }
 if(mode!=5 && n>=6 && them[n-1] && !me[n-1]){
  bool cycle=true;
  for(int i=0;i<4;i++)if(them[n-4+i]!=i%2 || me[n-4+i]==i%2)cycle=false;
  if(cycle)return 0;
 }
 return them[n-1];
}
