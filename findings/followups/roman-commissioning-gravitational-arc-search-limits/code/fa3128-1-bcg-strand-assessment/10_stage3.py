import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
def sky_off(ra,dec,ra0=RA0,dec0=DEC0): return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
be,bn=sky_off(*BCG)
pd.set_option("display.width",260); pd.set_option("display.max_columns",50)
P={}
for filt in ["f158","f062","f106","f146","f213"]:
    z=np.load(f"{RES}/polar_{filt}_BCG.npz"); P[filt]=dict(rc=z["rc"],pc=z["pc"],sub=z["sub"],sigma=float(z["sigma"]))

def ridge_window(filt,rlo=5.0,rhi=9.0,palo=175,pahi=300):
    rc_,pc_,sub,sig=P[filt]["rc"],P[filt]["pc"],P[filt]["sub"],P[filt]["sigma"]
    rows=[]
    for i,p in enumerate(pc_):
        if p<palo or p>pahi: continue
        m=(rc_>=rlo)&(rc_<=rhi)&np.isfinite(sub[i])
        j=np.where(m)[0][np.argmax(sub[i][m])]
        if sub[i][j]<5*sig: continue
        rref=rc_[j]
        if 0<j<len(rc_)-1:
            den=sub[i][j-1]-2*sub[i][j]+sub[i][j+1]
            if den<0:
                off=0.5*(sub[i][j-1]-sub[i][j+1])/den
                if abs(off)<=1: rref=rc_[j]+off*(rc_[1]-rc_[0])
        rows.append(dict(pa=float(p),r=float(rref),val=float(sub[i][j]),snr=float(sub[i][j]/sig)))
    return pd.DataFrame(rows)

def circle_fit(E,N):
    A=np.vstack([2*E,2*N,np.ones_like(E)]).T; b=E**2+N**2
    sol,*_=np.linalg.lstsq(A,b,rcond=None); xc,yc,c=sol; R=np.sqrt(max(c+xc**2+yc**2,0))
    resid=np.hypot(E-xc,N-yc)-R
    return float(xc),float(yc),float(R),float(np.sqrt(np.mean(resid**2)))

def perpa_width(filt,tr):
    rc_,pc_,sub=P[filt]["rc"],P[filt]["pc"],P[filt]["sub"]; ws=[];pks=[]
    for _,row in tr.iterrows():
        i=int(np.argmin(np.abs(pc_-row.pa))); prof=sub[i]; rpk=row.r
        jl=int(np.argmin(np.abs(rc_-(rpk-1.5)))); jr=int(np.argmin(np.abs(rc_-(rpk+1.5))))
        base=np.interp(rc_,[rc_[jl],rc_[jr]],[prof[jl],prof[jr]])
        exc=prof-base; j=int(np.argmin(np.abs(rc_-rpk)))
        pk=exc[j]
        if pk<=0: continue
        half=pk/2; a=j
        while a>jl and exc[a]>half: a-=1
        b=j
        while b<jr and exc[b]>half: b+=1
        def interp(j1,j2):
            y1,y2=exc[j1],exc[j2]; return rc_[j1]+(half-y1)*(rc_[j2]-rc_[j1])/(y2-y1) if y2!=y1 else rc_[j1]
        ws.append(interp(b,b-1)-interp(a,a+1)); pks.append(pk)
    return ws,pks

tracks={}
for filt in ["f158","f062","f106","f146","f213"]:
    tr=ridge_window(filt); tracks[filt]=tr
    tr.to_csv(f"{RES}/cleanridge_{filt}.csv",index=False)
    E=tr.r.values*np.sin(np.radians(tr.pa.values)); N=tr.r.values*np.cos(np.radians(tr.pa.values))
    if len(tr)>=5:
        xc,yc,R,rms=circle_fit(E,N)
        # jackknife
        jx=[];jy=[];jR=[]
        for k in range(len(E)):
            m=np.ones(len(E),bool); m[k]=False
            a,b,c=circle_fit(E[m],N[m])[:3]; jx.append(a); jy.append(b); jR.append(c)
        print(f"{filt} cleanridge n={len(tr)} PA {tr.pa.min():.0f}-{tr.pa.max():.0f} rmed {np.median(tr.r):.2f} rstd {np.std(tr.r):.2f} "
              f"circle centre relBCG ({xc:+.2f},{yc:+.2f}) |off| {np.hypot(xc,yc):.2f} R {R:.2f} rms {rms:.2f} "
              f"jack centre ({np.mean(jx):+.2f}±{np.std(jx)*np.sqrt(len(E)-1):.2f},{np.mean(jy):+.2f}±{np.std(jy)*np.sqrt(len(E)-1):.2f}) Rjack {np.mean(jR):.2f}±{np.std(jR)*np.sqrt(len(E)-1):.2f}",flush=True)
    ws,pks=perpa_width(filt,tr)
    if ws: print(f"  perPA FWHM median {np.median(ws):.2f}as (IQR {np.percentile(ws,25):.2f}-{np.percentile(ws,75):.2f}) peak_excess median {np.median(pks):.4f} MJy/sr mu {31.4-2.5*np.log10(np.median(pks)*23504.4):.2f} mag/as2 n={len(ws)}",flush=True)
print("\nf158 clean ridge:\n",tracks["f158"].to_string(),flush=True)

# tangential angle wrt BCG for f158 clean ridge: angle between ridge line (neighbour diff) and tangent
tr=tracks["f158"]
E=tr.r.values*np.sin(np.radians(tr.pa.values)); N=tr.r.values*np.cos(np.radians(tr.pa.values))
taus=[]
for i in range(1,len(tr)-1):
    if tr.pa.values[i+1]-tr.pa.values[i]>10: continue
    d=np.array([E[i+1]-E[i],N[i+1]-N[i]]); rad=np.array([E[i],N[i]])/max(tr.r.values[i],1e-9)
    tang=np.array([-rad[1],rad[0]])
    c=abs(np.dot(d,tang))/(np.linalg.norm(d)+1e-12)
    taus.append(np.degrees(np.arccos(min(c,1))))
print("tangential deviation wrt BCG (deg, median/range):",np.median(taus),np.min(taus),np.max(taus),flush=True)

# DES entry distances to clean ridge polyline (f158)
def dist_poly(px,py,xs,ys):
    best=1e9
    for i in range(len(xs)-1):
        x1,y1,x2,y2=xs[i],ys[i],xs[i+1],ys[i+1]; dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
        t=0 if L2==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
        best=min(best,np.hypot(px-(x1+t*dx),py-(y1+t*dy)))
    return best
for nm,(ra,dec) in [("DES1_A",(52.735917,-52.471431)),("DES2",(52.734046,-52.469921)),("DES3",(52.734526,-52.470770)),("OWD2",(52.736680,-52.471940)),("SMH",(52.735833,-52.471194)),("m18.83",(52.734634,-52.471075))]:
    e,n=sky_off(ra,dec); px,py=e-be,n-bn
    print(f"{nm}: r_BCG {np.hypot(px,py):.2f} PA {np.degrees(np.arctan2(px,py))%360:.0f} dist_to_cleanridge {dist_poly(px,py,E,N):.2f}as",flush=True)

# sizes of on-strand / knot sources from L4
l4=pd.read_csv(f"{RES}/l4_rows_within150as.csv")
def l4near(ra,dec,tag):
    print(f"-- {tag} ({ra},{dec})")
    for filt,g in l4.groupby("_filter"):
        d=np.hypot((g.ra_psf.values-ra)*np.cos(np.radians(DEC0)),g.dec_psf.values-dec)*3600
        j=int(np.argmin(d))
        if d[j]<2.5:
            r=g.iloc[j]
            print(f"  {filt} sep {d[j]:.2f} kron_mag {31.4-2.5*np.log10(r.kron_flux) if r.kron_flux>0 else np.nan:.2f} semimaj {r.semimajor:.2f} semimin {r.semiminor:.2f} fwhm {r.fwhm:.2f} ext {r.is_extended} sharp {r.sharpness:.2f} label {r.label}",flush=True)
        else: print(f"  {filt} nearest sep {d[j]:.2f} (>2.5, none)",flush=True)
l4near(52.734634,-52.471075,"m18.83 on-strand")
l4near(52.735833,-52.471194,"SMH cluster galaxy")
l4near(52.736193,-52.471111,"inner knot m20.38")
# east knot PA92.5 r5.29 rel BCG
era=BCG[0]+5.29*np.sin(np.radians(92.5))/(3600*np.cos(np.radians(DEC0))); edec=BCG[1]+5.29*np.cos(np.radians(92.5))/3600
print("east knot sky approx",era,edec,flush=True)
l4near(era,edec,"east knot")
s2=pd.read_csv(f"{RES}/sample2_within150as.csv")
e2,n2=sky_off(s2.ra.values,s2.dec.values); ee,nn=sky_off(era,edec)
d=np.hypot(e2-ee,n2-nn); j=int(np.argmin(d))
print(f"nearest sample2 to east knot: sep {d[j]:.2f} ra {s2.ra.values[j]} dec {s2.dec.values[j]} m158 {s2.m158.values[j]} C1 {s2.C1.values[j]}",flush=True)
print("DONE")
