#include <math.h>
void recur(int n, double *x,double *keep, double *out){
 double m=0;
 for (int i=0;i<n;i++){
   m=x[i]+keep[i]*(m-x[i]);out[i]=m;
 }
}
