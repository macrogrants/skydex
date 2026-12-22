#include<cstdio>
#include<cmath>
#include<cstring>
#include<vector>
#include<algorithm>
#include<cctype>
#include<cstdlib>
using namespace std;
char buf[120];
struct Row{double t,x,y,m;};
vector<Row> v;
int line=0, start=0,skip=0;
char id[8]={},site[4]={};
double field(int a, int b){char c=buf[b];buf[b]=0;double r=atof(buf+a);buf[b]=c;return r;}
double date(int y,int m,double d){
 if(m<3){m+=12;y--;}
 return floor(365.25*(y+4716))+floor(30.6001*(m+1))+d+2-y/100+y/400-2401525;
}
void flush(){
 int n=v.size();if(!n)return;
 double x=0,y=0,t=0,m=0,mn=1e9,mx=-1e9;int z=0;
 for(auto &a:v){
 a.x=v[0].x+remainder(a.x-v[0].x,360.);
 x+=a.x;y+=a.y;t+=a.t;mn=min(mn,a.t);mx=max(mx,a.t);
 if(a.m>5&&a.m<35){m+=a.m;z++;}
 }
 x/=n;y/=n;t/=n;m=z?m/z:0;
 double cs=cos(y*M_PI/180),xx=0,yy=0,tt=0,e=0;
 for(auto a:v){double u=(a.t-t)*24;xx+=(a.x-x)*3600*cs*u;yy+=(a.y-y)*3600*u;tt+=u*u;}
 if(tt>0){xx/=tt;yy/=tt;}
 for(auto a:v){double u=(a.t-t)*24;e+=pow((a.x-x)*3600*cs-xx*u,2)+pow((a.y-y)*3600-yy*u,2);}
 double val[8]={t,fmod(x+360,360),y,xx,yy,m,24*(mx-mn),sqrt(e/n)};
 fwrite(id,1,7,stdout);fwrite(site,1,3,stdout);
 fwrite(&n,4,1,stdout);fwrite(&start,4,1,stdout);fwrite(val,8,8,stdout);
 v.clear();
}
int main(){
 while(fgets(buf,119,stdin)){
 int l=line++;
 if(strlen(buf)<80||islower(buf[14])||strchr("RV",buf[14])||!memcmp(buf+5,"       ",7)){skip++;flush();continue;}
 double t=date(field(15,19),field(20,22),field(23,32));
 double ra=15*(field(32,34)+field(35,37)/60+field(38,44)/3600);
 double dec=(buf[44]=='-'?-1:1)*(field(45,47)+field(48,50)/60+field(51,56)/3600);
 if(t<10000||t>62000||ra>=360||abs(dec)>90){flush();skip++;continue;}
 if(memcmp(buf+5,id,7)||memcmp(buf+77,site,3)||(!v.empty()&&abs(t-v[0].t)>.53))flush();
 if(v.empty()){start=l;memcpy(id,buf+5,7);memcpy(site,buf+77,3);}
 v.push_back({t,ra,dec,field(65,70)});
 }
 flush();fprintf(stderr,"rows %d skipped %d\n",line,skip);
}
