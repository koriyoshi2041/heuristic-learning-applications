int choose(int *me,int *them,int n,int mode){
 if(!n)return 0;
 if(mode==1)return them[n-1];
 if(mode==2)return (n>=2 && them[n-1] && them[n-2]);
 if(mode==3)return count(them,them+n,1)>0;
 if(them[n-1])return 1;
 if(n<12 || !me[n-2] || mode==4)return 0;
 int help=0,refuse=0,doubleresponse=0;
 for(int j=max(1,n-48);j<n;j++){
  if(me[j-1]){if(them[j])refuse++;else help++;}
  if(j>=2 && me[j-1] && me[j-2] && them[j])doubleresponse++;
 }
 if(mode!=5 && doubleresponse)return 0;
 return help>=4 && refuse==0;
}
