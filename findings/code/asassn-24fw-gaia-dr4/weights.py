"""Independent exact contrasts using six pivot rows and FLINT ball arithmetic."""
from flint import arb as R,arb_mat,ctx
from pathlib import Path
import csv,sys,math
import numpy as np
from scipy.linalg import qr
ctx.prec=240
pi=R.pi()
rows=[]
def arr(s):return [j.strip() for j in s.strip('()').split(',')]
def pack(b):
    a=float(b)
    assert abs(b-R(a))<R('1e-12')
    return a
for r in csv.DictReader(open('observations.csv')):
    pts=[]
    for j,flag in enumerate(arr(r['used_by_agis_al'])):
        if not j or flag!='true':continue
        def num(k):return R(arr(r[k])[j])
        angle=pi*num('scan_pos_angle')/180
        w=1/num('centroid_pos_error_al')**2
        t=(num('obs_time_tcb')+R(r['obs_time_bary_corr']))/31557600000000000-R('7.5')
        s,c=angle.sin(),angle.cos()
        pts.append((t,w,[s,c,s*t,c*t,-num('colour_factor_al'),R(r['parallax_factor_al']),num('centroid_pos_al')]))
    if pts:
        assert all(abs(t)<R('2.41') for t,w,b in pts)
        for j in [0,1]: assert all(b[j]*pts[0][2][j]>0 for t,w,b in pts)
        den=sum(p[1] for p in pts)
        avg=[sum(w*b[j] for t,w,b in pts)/den for j in range(7)]
        rows.append((int(r['transit_id']),pts,den,avg))
rows.sort()
N=len(rows)
assert N==73 and sum(len(p[1]) for p in rows)==639
U=arb_mat([a[:6] for i,p,w,a in rows])
var=[1/w+R('.0004') for i,p,w,a in rows]
y=[a[-1] for i,p,w,a in rows]
piv=list(map(int,qr(np.array([[float(x) for x in a[:6]] for _,_,_,a in rows]).T,pivoting=True)[2][:6]))
A=arb_mat([[U[j,i] for j in piv] for i in range(6)])
print('Pivot indices',piv)
banks={}
m0=R('0.06860')
assert R('.08')**3 < m0**3*R('1.26')**2
# These witnesses use a different exact cancellation than the earlier weighted right inverse.
def build(name,level,group,floor='20'):
    weights=list(zip(*[l.split() for l in Path(name+'.txt').read_text().splitlines() if l.strip()]))
    columns=[];short=[];far=[]
    for m,wi in enumerate(weights):
        d=list(map(R,wi))
        v=U.transpose()*arb_mat([[u] for u in d])
        k=R(round(float(-v[5,0])*1e8))/100000000
        v[5,0]=v[5,0]+k
        delta=A.solve(v)
        for j,i in enumerate(piv):d[i]-=delta[j,0]
        check=U.transpose()*arb_mat([[u] for u in d])
        for j in range(6):assert abs(check[j,0]+(k if j==5 else 0))<R('1e-48')
        score=sum(i*j for i,j in zip(d,y))
        sd2=sum((a+(R(floor)**2-400)/1000000)*b*b for a,b in zip(var,d))
        ww=[];cum=[R(0),R(0)];kernel=[R(0),R(0)];norm=R(0);area=R(0)
        last=rows[0][1][0][0];groups=[]
        for h,(_,points,total,av) in enumerate(rows):
            assert h==0 or points[0][0]>last
            ww.append([pack(d[h]*av[z]) for z in [0,1]])
            assert abs(d[h])<30
            if not groups or points[0][0]-last>R(4)/R('365.25'):groups.append(R(0))
            groups[-1]+=d[h]
            for t,w,b in points:
                dt=t-last
                for j in [0,1]:
                    kernel[j]+=dt*cum[j]
                    cum[j]+=d[h]*w*b[j]/total
                nextnorm=(kernel[0].abs_upper()**2+kernel[1].abs_upper()**2).sqrt()
                area+=dt*(norm+nextnorm)/2
                norm=nextnorm
                last=t
        assert len(groups)==33
        sd2+=sum(g*g for g in groups)*R(group)**2
        banks.setdefault(name,[]).append((score,k,sum((a-R('.0004'))*b*b for a,b in zip(var,d)),sum(x*x for x in d),sum(x*x for x in groups),sum(abs(x) for x in d)))
        margin=(score-R('.085')*k)/sd2.sqrt()
        assert margin>R(level)
        cap=pack(k/m0)-1e-7
        assert R(cap)*m0<k
        short.append(sum(abs(x) for x in d)/R(cap))
        far.append(4*pi*pi*area/R(cap))
        print(name,m,'margin',float(margin),'cap',cap,'short',float(short[-1]),'far',float(far[-1]))
        columns.append((cap,ww))
    assert any(z<R('1.125' if name in ('stress0_55_7.1','stress0_40_8.0','stress10_50_7.0','stress0_60_6.6') else '.6875') for z in short)
    assert any(z<R('18.0625') for z in far)
    with open(name+'.dat','w') as f:
        print(len(columns),*[x[0] for x in columns],file=f)
        for h,(_,points,_,_) in enumerate(rows):
            print(pack(points[0][0])-1e-10,pack(points[-1][0])+1e-10,*[z for _,w in columns for z in w[h]],file=f)
build('full','10.20','0')
for item in (sys.argv[1:] if __name__=='__main__' else []):
    f,g,r=item.removeprefix('stress').split('_')
    build(item,r,str(int(g)*.001),f)
