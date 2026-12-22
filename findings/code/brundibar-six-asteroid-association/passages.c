// REBOUND 4.4.10 non-mutating heartbeat. Track straight chord closest approach between
// successive force evaluations. WHFast safe_mode=0 stores positions at the kick (half step).
#include "rebound.h"
#include <stdio.h>
#include <math.h>
static FILE* stream;
static double prev[128][3],last;
static int have,hybrid;
void setup(const char* name, int h){stream=fopen(name,"w");hybrid=h;fprintf(stream,"track,body,lookback_yr,chord_au,step_au,speed_au_day\n");}
void finish(void){fflush(stream);fclose(stream);}
void watch(struct reb_simulation* r){
 const double t=(hybrid==2 ? -r->t : r->t)-((!hybrid && !r->ri_whfast.is_synchronized)?0.5*r->dt_last_done:0.);
 if(have && t>=last) return;
 const int n=r->N_active;
 for(int i=n;i<r->N;i++) for (int j=8;j<=9;j++){
   int m=2*(i-n)+(j-8);
   const struct reb_particle *p=r->particles;
   const double a=p[i].x-p[j].x,b=p[i].y-p[j].y,c=p[i].z-p[j].z;
   double d2=a*a+b*b+c*c;
   if(have && d2<.01){
     double x=prev[m][0],y=prev[m][1],z=prev[m][2];
     double u=a-x,v=b-y,w=c-z,q=u*u+v*v+w*w;
     if(q>0.){
      double f=-(x*u+y*v+z*w)/q;
      if(f>=0. && f<1.){
       double h=x+f*u,k=y+f*v,l=z+f*w,dist=sqrt(h*h+k*k+l*l);
       if(dist<.015)fprintf(stream,"%d,%d,%.8f,%.11g,%.11g,%.11g\n",i-n,j==8?1:4,-(last+f*(t-last))/365.25,dist,sqrt(d2),sqrt(q)/(last-t));
      }
     }
   }
   prev[m][0]=a;prev[m][1]=b;prev[m][2]=c;
 }
 last=t;have=1;
}
