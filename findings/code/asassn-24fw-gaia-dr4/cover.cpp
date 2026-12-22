// Independent all-period enclosure. Read verified FLINT tables and signed scan weights.
// Compile without unsafe math or contraction. Input times padded in weights.py.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#include <limits>
#include <omp.h>
using namespace std;
constexpr double tau=6.2831853071795864769,guard=1.e-9;
constexpr int N=16384,J=N*8,n=73,L=20;
struct Two{double a,b;};
Two circ[32*N+1],halfangle[J+1];
double t0[n],t1[n],wx[L][n],wy[L][n],cap[L];
int K;
struct Cube{double a,b,c,d,e,f;};  // inverse axis; eccentricity or q; phase or passage
struct Range{double x,y,dx,dy;};
inline double sine(int i){return i<0?-circ[-i].a:circ[i].a;}
inline int rootE(double M,double e0,double e1,bool lower){
    // |E-M|<=1. For a bracket update it suffices to prove one inequality.
    int m=(int)(M*N), l=m-N-4,r=m+N+4;
    while(r-l>1){
        int j=l+(r-l)/2;
        double s=sine(j);
        double b=j*(1./N)-s*((s>0)==lower?e0:e1);
        if(b<M) l=j;else r=j;
    }
    return lower?l:r;
}
inline Two scale(double s,double u,double d0,double d1){
    double a=s>0?s*d0:s*d1,b=s>0?s*d1:s*d0;
    return {(a+b)*.5,(b-a)*.5+u*d1+2.e-8};
}
inline void ordinary(const Cube& b,Range* v){
    double f0=b.a*sqrt(b.a), f1=b.b*sqrt(b.b);
    double A=1/b.b,B=1/b.a, C=sqrt((1-b.d)*(1+b.d))*A,D=sqrt((1-b.c)*(1+b.c))*B;
    for(int i=0;i<n;i++){
        double ml=tau*(b.e+t0[i]*(t0[i]>0?f0:f1))-guard;
        double mh=tau*(b.f+t1[i]*(t1[i]>0?f1:f0))+guard;
        int l=rootE(ml,b.c,b.d,true),r=rootE(mh,b.c,b.d,false);
        int m=(l+r)/2;
        double delta=max(m-l,r-m)*(1./N);
        double s=sine(m),c=circ[abs(m)].b;
        Two x=scale(c,min(delta,delta*(abs(s)+.5*delta)),A,B);
        Two y=scale(s,min(delta,delta*(abs(c)+.5*delta)),C,D);
        v[i]={x.a,y.a,x.b,y.b};
    }
}
inline int below(double z){return max(0,min(J,int(z*J-1)));}
inline int above(double z){return min(J,int(z*J+2));}
// h = 2 sin(|E|/2)/sqrt(u), lag equation q*h*sqrt(1-x^2)+h^3*B(x).
inline double rootH(double M,double q,double a,double b,bool lower){
    if(M<=0)return 0;
    int l=0,r=8*N;
    while(r-l>1){
        int j=(l+r)/2; double h=j*(1./N);
        double z=h*a,w=h*b;
        if((lower?w:z)>1.-(lower?guard:-guard)){ r=j;continue; }
        int lo=below(z),hi=above(w);
        double bound=lower?h*(q*halfangle[lo].b+h*h*halfangle[hi].a)
                          :h*(q*halfangle[hi].b+h*h*halfangle[lo].a);
        if(bound<M)l=j;else r=j;
    }
    return (lower?l:r)*(1./N);
}
inline void passage(const Cube& b,Range* v){
    double a=.5*sqrt(b.a),d=.5*sqrt(b.b);
    double f0=sqrt(b.c*(2-b.b*b.c)),f1=sqrt(b.d*(2-b.a*b.d));
    for(int i=0;i<n;i++){
        double l=t0[i]-b.f,r=t1[i]-b.e;
        double h0=rootH(tau*max(l,-r)-guard,b.d,a,d,true);
        double h1=rootH(tau*max(abs(l),abs(r))+guard,b.c,a,d,false);
        double y0=f0*h0*halfangle[above(d*h1)].b;
        double y1=f1*h1*halfangle[below(a*h0)].b;
        if(l<=0){
            if(r>=0)y0=-y1;
            else {double tmp=y0;y0=-y1;y1=-tmp;}
        }
        double x0=-.5*h1*h1,x1=-.5*h0*h0;
        v[i]={.5*(x1+x0),.5*(y0+y1),.5*(x1-x0)+2.e-8,.5*(y1-y0)+2.e-8};
    }
}
struct Stats{long long hits[L]={},nodes=0;int depth=0;double maximum=0;};
inline bool accept(Range* r,Stats& s){
    for(int j=0;j<K;j++){
        double a=0,b=0,c=0,d=0,da=0,db=0,dc=0,dd=0;
        for(int i=0;i<n;i++){
            double p=wx[j][i],q=wy[j][i];
            a+=p*r[i].x; b+=p*r[i].y; c+=q*r[i].x; d+=q*r[i].y;
            da+=abs(p)*r[i].dx; db+=abs(p)*r[i].dy;
            dc+=abs(q)*r[i].dx; dd+=abs(q)*r[i].dy;
        }
        double x1=abs(a+d)+da+dd,x2=abs(a-d)+da+dd,y1=abs(c-b)+db+dc,y2=abs(c+b)+db+dc;
        double val=sqrt(max(x1*x1+y1*y1,x2*x2+y2*y2))+1e-5;
        if(val<cap[j]){
            ++s.hits[j];s.maximum=max(s.maximum,val/cap[j]);return true;
        }
    }
    return false;
}
Two bisect(Cube b,bool slow,Cube& A,Cube& B){
    A=b;B=b;
    double u=b.b-b.a,w=b.d-b.c,h=b.f-b.e;
    if(slow){u*=36;w*=.72;h*=1.8;}
    else {u*=max(2.8,1.1/b.a);w*=.25/sqrt(max(.02,1.-b.c));}
    if(u>=max(w,h))A.b=B.a=(b.a+b.b)/2;
    else if(w>h)A.d=B.c=(b.c+b.d)/2;
    else A.f=B.e=(b.e+b.f)/2;
    return {0,0};
}
void traverse(Cube b,bool slow,int depth,Stats& s){
    ++s.nodes;s.depth=max(s.depth,depth);
    Range r[n];
    if(slow)passage(b,r);else ordinary(b,r);
    if(accept(r,s))return;
    if(depth>65){fprintf(stderr,"UNCOVERED %.15g %.15g %.15g\n",b.a,b.c,b.e);abort();}
    Cube A,B;bisect(b,slow,A,B);
    traverse(A,slow,depth+1,s);traverse(B,slow,depth+1,s);
}
int main(int argc,char** argv){
    static_assert(numeric_limits<double>::is_iec559);
    assert(argc==2);int mode=atoi(argv[1]);bool slow=mode==0;
    ifstream f("lookup.bin",ios::binary);
    f.read((char*)circ,sizeof circ);f.read((char*)halfangle,sizeof halfangle);assert(f.good());
    cin>>K;assert(0<K&&K<=L);
    for(int j=0;j<K;j++){cin>>cap[j];assert(cap[j]>1&&cap[j]<500);}
    for(int i=0;i<n;i++){
        cin>>t0[i]>>t1[i];assert(t0[i]>-2.41&&t1[i]<2.41&&t0[i]<=t1[i]);
        for(int j=0;j<K;j++){cin>>wx[j][i]>>wy[j][i];assert(abs(wx[j][i])<=30&&abs(wy[j][i])<=30);}
    }
    assert(!cin.fail());
    vector<Cube> cells{slow?Cube{0,.125,0,4.25,-8.75,8.75}:mode==2?Cube{.6875,1.125,0,1,-.5,.5}:Cube{.125,.6875,0,1,-.5,.5}};
    for(int i=0;i<12;i++){
        vector<Cube> next;
        for(auto q:cells){Cube A,B;bisect(q,slow,A,B);next.push_back(A);next.push_back(B);}
        cells.swap(next);
    }
    vector<Stats> stats(cells.size());
    #pragma omp parallel for schedule(dynamic,1)
    for(int i=0;i<int(cells.size());i++)traverse(cells[i],slow,12,stats[i]);
    Stats total;
    for(auto s:stats){
        long long leaf=0;
        for(int j=0;j<K;j++){leaf+=s.hits[j];total.hits[j]+=s.hits[j];}
        assert(2*leaf-1==s.nodes);
        total.nodes+=s.nodes;total.depth=max(total.depth,s.depth);total.maximum=max(s.maximum,total.maximum);
    }
    printf("PASS %s roots %zu subnodes %lld depth %d worst_ratio %.14g leaves",slow?"half-angle":mode==2?"extension":"eccentric",cells.size(),total.nodes,total.depth,total.maximum);
    for(int j=0;j<K;j++)printf(" %lld",total.hits[j]);
    puts("");
}
