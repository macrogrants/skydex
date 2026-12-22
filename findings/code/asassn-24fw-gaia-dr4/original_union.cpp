// Standalone inclusion solver. Binary64 RN, no transcendental library calls.
// g++ -O3 -std=c++20 -fopenmp -ffp-contract=off -fno-fast-math union.cpp -o union
#include <cmath>
#include <bit>
#include <cstdint>
#include <cassert>
#include <cstdio>
#include <algorithm>
#include <vector>
#include <array>
#include <limits>
#include <cfenv>
#include <cstdlib>
using namespace std;
static_assert(numeric_limits<double>::is_iec559);
// One representable outward step, including either signed zero. No infinities allowed.
inline double up(double x){
 if(x==0) return numeric_limits<double>::denorm_min();
 auto w=bit_cast<uint64_t>(x);return bit_cast<double>(x>0?w+1:w-1);
}
inline double dn(double x){return -up(-x);}
struct I {double l,h; I(double x=0):l(x),h(x){} I(double a,double b):l(a),h(b){}};
I operator+(I x,I y){return {dn(x.l+y.l),up(x.h+y.h)};}
I operator-(I x,I y){return {dn(x.l-y.h),up(x.h-y.l)};}
I operator-(I x){return {-x.h,-x.l};}
I operator*(I x,I y){
 double a=x.l*y.l,b=x.l*y.h,c=x.h*y.l,d=x.h*y.h;
 return {dn(min(min(a,b),min(c,d))),up(max(max(a,b),max(c,d)))};
}
I inv(I x){assert(x.l>0);return {dn(1/x.h),up(1/x.l)};}
I rt(I x){assert(x.h>=0);return {max(0.,dn(sqrt(max(0.,x.l)))),up(sqrt(x.h))};}
I hull(I x,I y){return {min(x.l,y.l),max(x.h,y.h)};}
double sizeAbs(I x){return max(-x.l,x.h);}
const I pi(3.141592653589792,3.141592653589794);
const I tau=2*pi;
constexpr int Q=16384, H=16*Q, R=32768, D=8192;
I sn[2*H+1],cs[2*H+1],g1[4*R+2],g2[4*R+2],g3[4*R+2];
I series[4][20];
// Taylor sum of (-x^2)^j/(2j+a)! through j=19. Remainder at |x|<=4 <1e-22.
I eval(double x,int a){
 I m=series[a][19];double xx=-x*x; // dyadic grids, exact product
 for(int i=18;i>=0;--i) m=m*xx+series[a][i];
 return m+I(-1e-21,1e-21);
}
void init(){
 I z=1;
 for(int j=0;j<=41;j++){
   if(j)z=z*inv(I(j));
   for(int a=0;a<4;a++)if(j>=a&&j-a<40&&(j-a)%2==0)series[a][(j-a)/2]=z;
 }
 for(int j=0;j<=H;++j){
  double x=double(j)/(Q*4);I s=eval(x,1)*x,c=eval(x,0);
  for(int k=0;k<2;++k){I l=2*s*c;c=c*c-s*s;s=l;}
  sn[H+j]=s;sn[H-j]=-s;cs[H+j]=cs[H-j]=c;
 }
 for(int j=0;j<=4*R;++j){
  double x=double(j)/R;
  g1[j]=eval(x,1);g2[j]=eval(x,2);g3[j]=eval(x,3);
 }
}
// For every M and e in a box, certify lower/upper E lattice neighbours directly.
// No need to track cycle changes, sin sign at the root or floating residual tolerances.
template<bool lower> inline int ecc(double M,I e){
 int a=-H,b=H;
 while(b-a>1){
  int j=a+(b-a)/2;double E=double(j)/Q;I s=sn[H+j];
  double test=lower?up(E-dn(s.l*(s.l>=0?e.l:e.h))):dn(E-up(s.h*(s.h>=0?e.h:e.l)));
  if(test<=M)a=j;else b=j;
 }
 return lower?a:b;
}
void trig(I M,I e,I &s,I &c){
 assert(M.l>=-14&&M.h<=14);
 int a=ecc<true>(M.l,e),b=ecc<false>(M.h,e);assert(a<b);
 s=hull(sn[H+a],sn[H+b]);c=hull(cs[H+a],cs[H+b]);
 // Extrema at integer multiples of pi/2. Test floor and ceil grid indices.
 int j0=int((double(a)/Q)*.63662)-2,j1=int((double(b)/Q)*.63662)+2;
 for(int j=j0;j<=j1;j++){
  I p=pi*(j*(Q/2.));
  if(p.l>b||p.h<a)continue;
  switch((j%4+4)%4){case 0:c.h=1;break;case 1:s.h=1;break;case 2:c.l=-1;break;case 3:s.l=-1;break;}
 }
}
// On the low-u branch invert F=q*s+(1-u*q)*s^3*g3(s sqrt(u)).
// g3 is decreasing: 3 sin z - z(2+cos z) <=0. Compare only one certified side.
template<bool lower> inline double universal(double target,double q,double u,I su){
 if(target<=0)return 0;
 int a=0,b=10*D;
 double e=lower?up(1-dn(u*q)):dn(1-up(u*q));
 while(b-a>1){
  int j=(a+b)/2;double s=double(j)/D;
  // j^3 <2^50, exact on this grid.
  double s3=s*s*s;
  int n=lower?int(max(0.,dn(s*su.l))*R):int(up(s*su.h)*R)+1;
  double v=lower?up(up(q*s)+up(up(e*s3)*g3[n].h)):dn(dn(q*s)+dn(dn(e*s3)*g3[n].l));
  if(v<=target)a=j;else b=j;
 }
 return double(lower?a:b)/D;
}
struct Node{I u,b,t;int branch,depth;};
struct Data{I t,x[32],y[32];} data73[73];
struct Sum{I xa,xb,ya,yb;
 void add(I a,I b,I x,I y){xa=xa+a*x;xb=xb+b*x;ya=ya+a*y;yb=yb+b*y;}
 double bound(){
  double r=0;
  for(double sign:{1.,-1.}){
   double p=sizeAbs(xa+sign*yb),q=sizeAbs(xb-sign*ya);
   r=max(r,up(sqrt(up(up(p*p)+up(q*q)))));
  }
  assert(isfinite(r)&&r>0);return r;
 }
};
double cap[32];int num;
int enclose(Node n){
 I u=n.u,b=n.b,T=n.t,su=rt(u),slo=rt(u.l),shi=rt(u.h);
 // long: b=q, T=pericentre epoch; regular: b=e, T=mean anomaly in turns at t=0
 I freq=u*su,coef=n.branch?rt(1-b*b)*inv(u):rt(b*(2-u*b)),axis=n.branch?inv(u):I();
 I x[73],y[73];int row=0;
 for(auto &d:data73){
  I X,Y;
  if(n.branch){
   I M=tau*(d.t*freq+T),s,c;trig(M,b,s,c);X=c*axis;Y=s*coef;
  }else{
   I h=tau*(d.t-T);
   int sign=h.l>=0?1:(h.h<=0?-1:0);
   double dl=sign==1?h.l:(sign==-1?-h.h:0.),dh=sizeAbs(h);
   double sl=universal<true>(dl,b.h,u.l,slo),sh=universal<false>(dh,b.l,u.h,shi);
   assert(sl<=sh && sh<10);
   // Actual arguments lie in [0,pi]. g1 and g2 decreasing also to 3.6.
   int lo=int(max(0.,dn(sl*su.l))*R),hi=int(up(sh*su.h)*R)+1;
   assert(hi<4*R&&lo<=hi);
   I s(sl,sh);
   X=-(s*s)*I(g2[hi].l,g2[lo].h);
   Y=s*coef*I(max(0.,g1[hi].l),g1[lo].h);
   if(sign<0)Y=-Y;else if(!sign)Y=hull(Y,-Y);
  }
  x[row]=X;y[row]=Y;++row;
 }
 for(int j=0;j<num;++j){
  Sum a;
  for(int i=0;i<73;i++)a.add(data73[i].x[j],data73[i].y[j],x[i],y[i]);
  if(a.bound()<cap[j])return j;
 }
 return -1;
}
pair<Node,Node> split(Node n){
 I u=n.u,b=n.b,t=n.t;
 // Heuristic only. Both closed children always retained.
 double a=(u.h-u.l)*(n.branch?3.3+.5/u.h:21.0);
 double q=(b.h-b.l)*(n.branch?1.0/sqrt(1.01-b.l):.55/sqrt(.02+b.h));
 double z=(t.h-t.l)*(n.branch?5.5:1.);
 int j=(a>=z&&a>=q)?0:(q>z?1:2);
 Node m=n;I &x=j==0?n.u:(j==1?n.b:n.t),&y=j==0?m.u:(j==1?m.b:m.t);
 double w=(x.l+x.h)/2;assert(w>x.l&&w<x.h);
 x.h=y.l=w;n.depth++;m.depth++;return {n,m};
}
struct Count{long long nodes=0, leaves=0;int depth=0;array<long long,32> hit{};};
void visit(Node n,Count& r){
 auto bounds=enclose(n);r.nodes++;r.depth=max(r.depth,n.depth);
 if(bounds>=0){r.leaves++;r.hit[bounds]++;return;}
 if(n.depth>=62){
  fprintf(stderr,"FAIL u %.15g %.15g b %.15g %.15g t %.15g %.15g\n",n.u.l,n.u.h,n.b.l,n.b.h,n.t.l,n.t.h);abort();
 }
 auto [l,h]=split(n);visit(l,r);visit(h,r);
}
int main(int argc,char**argv){
 assert(argc==2 && fegetround()==FE_TONEAREST && up(0)>0 && dn(0)<0 && dn(1)<1 && up(-1)>-1);
 int typ=atoi(argv[1]);assert(typ>=0&&typ<=3);
 assert(scanf("%d",&num)==1&&num>=1&&num<=32);
 for(int j=0;j<num;j++)assert(scanf("%lf",&cap[j])==1&&cap[j]>0);
 for(auto &d:data73){
  assert(scanf("%lf%lf",&d.t.l,&d.t.h)==2&&d.t.l<=d.t.h);
  for(int j=0;j<num;j++)assert(scanf("%lf%lf%lf%lf",&d.x[j].l,&d.x[j].h,&d.y[j].l,&d.y[j].h)==4&&d.x[j].l<=d.x[j].h&&d.y[j].l<=d.y[j].h);
 }
 init();Node root{I(0,.125),I(0,4.25),I(-8.75,8.75),0,0};
 if(typ==1)root={I(.125,.75),I(0,1),I(-.5,.5),1,0};
 if(typ==3)root={I(.0799,.0810),I(0,4.8),I(-10.1,10.1),0,0};
 if(typ==2)root.u=I(.0799,.0810);
 vector<Node> v(1,root);
 while(v.size()<2048){
  int k=v.size();for(int i=0;i<k;i++){auto [l,h]=split(v[i]);v[i]=l;v.push_back(h);}
 }
 Count all;all.nodes=v.size()-1;
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<int(v.size());i++){
  Count p;visit(v[i],p);
  #pragma omp critical
  {
   all.nodes+=p.nodes;all.leaves+=p.leaves;all.depth=max(all.depth,p.depth);
   for(int j=0;j<num;j++)all.hit[j]+=p.hit[j];
  }
 }
 assert(all.nodes==2*all.leaves-1);
 printf("COMPLETE branch=%d num=%d nodes=%lld leaves=%lld maxdepth=%d hits",typ,num,all.nodes,all.leaves,all.depth);
 long long count=0;
 for(int j=0;j<num;j++){printf(" %lld",all.hit[j]);count+=all.hit[j];}
 assert(count==all.leaves);puts("");
}
