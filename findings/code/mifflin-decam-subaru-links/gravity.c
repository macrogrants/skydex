#include <math.h>
static inline void rate(double *grid,double *gm,double t,double *q,double *v){
 v[0]=q[3];v[1]=q[4];v[2]=q[5];v[3]=0;v[4]=0;v[5]=0;
 int day=(int)(t-43000); double h=t-43000-day;
 double w0=-h*(h-1)*(h-2)/6,w1=(h+1)*(h-1)*(h-2)/2,w2=-(h+1)*h*(h-2)/2,w3=(h+1)*h*(h-1)/6;
 double *g=grid+30*day;
 for(int b=0;b<10;b++,g+=3){
  double x=w0*g[-30]+w1*g[0]+w2*g[30]+w3*g[60]-q[0];
  double y=w0*g[-29]+w1*g[1]+w2*g[31]+w3*g[61]-q[1];
  double z=w0*g[-28]+w1*g[2]+w2*g[32]+w3*g[62]-q[2];
  double r=x*x+y*y+z*z, f=gm[b]/(r*sqrt(r));v[3]+=x*f;v[4]+=y*f;v[5]+=z*f;
 }
}
void advance(double *grid,double *gm,double *s,double *e,double *out,int n,double cadence){
 for(int k=0;k<n;k++,out+=6){
  int steps=1+(int)(fabs(e[k]-s[k])/cadence);
  double h=(e[k]-s[k])/steps,a[6],b[6],c[6],d[6],u[6];
  for(int i=0;i<steps;i++){
   double t=s[k]+h*i;rate(grid,gm,t,out,a);
   for(int j=0;j<6;j++)u[j]=out[j]+h*.5*a[j];rate(grid,gm,t+.5*h,u,b);
   for(int j=0;j<6;j++)u[j]=out[j]+h*.5*b[j];rate(grid,gm,t+.5*h,u,c);
   for(int j=0;j<6;j++)u[j]=out[j]+h*c[j];rate(grid,gm,t+h,u,d);
   for(int j=0;j<6;j++)out[j]+=h*(a[j]+2*b[j]+2*c[j]+d[j])/6;
  }
 }
}