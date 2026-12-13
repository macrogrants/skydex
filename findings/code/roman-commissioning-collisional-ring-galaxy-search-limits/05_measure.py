"""Ring measurements for ring-like cases + synthetic measurer check (RULES.md §Measurements).
usage: 05_measure.py <codes...>   (no codes -> synthetic check only)
outputs: work/muse_ringgalaxies/measurements.csv (if codes), prints synthetic recovery.
Method: bg-subtract (3-4.9arcsec median); nucleus = max of 5x5-smoothed stamp within 1arcsec of centre;
radial profile about nucleus (0.15arcsec bins) -> crest R1 in 0.5-3.5arcsec; annulus-band
(R1+-0.3arcsec) bright pixels (>70th pct of band) excess-weighted centroid = ring centre;
iterate profile about centroid -> R; offset = |nucleus-centroid| (arcsec, /R);
coverage = fraction of 24 sectors whose R+-0.2arcsec band mean exceeds interior (r<0.5R about centroid) mean."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
HALF=90; PX=0.055
def smooth(a):
    pad=np.pad(a,2,mode="edge"); out=np.zeros_like(a,dtype=float)
    for dy in range(5):
        for dx in range(5): out+=pad[dy:dy+a.shape[0],dx:dx+a.shape[1]]
    return out/25.0
def profile(I,cx,cy):
    yy,xx=np.mgrid[0:I.shape[0],0:I.shape[1]]
    r=np.hypot(xx-cx,yy-cy)*PX
    bins=np.arange(0,3.65,0.15); centres=0.5*(bins[:-1]+bins[1:]); prof=np.full(len(centres),np.nan)
    for i in range(len(centres)):
        m=(r>=bins[i])&(r<bins[i+1])
        if m.sum()>=5: prof[i]=float(I[m].mean())
    return r,centres,prof
def crest(centres,prof):
    idx=np.where((centres>=0.5)&(centres<=3.5))[0]
    if len(idx)==0 or np.all(np.isnan(prof[idx])): return np.nan
    return float(centres[idx[np.nanargmax(prof[idx])]])
def measure(stamp):
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    r0=np.hypot(xx-HALF,yy-HALF)*PX
    bg=np.nanmedian(stamp[(r0>=3.0)&(r0<=4.9)])
    I=np.where(np.isfinite(stamp-bg),stamp-bg,0.0).astype(float)
    sm=smooth(I)
    m=r0<=1.0
    smm=np.where(m,sm,-np.inf)
    ny,nx=np.unravel_index(np.argmax(smm),smm.shape)
    nuc_x,nuc_y=float(nx-HALF)*PX,float(ny-HALF)*PX
    _,cen,prof=profile(I,nx,ny); R1=crest(cen,prof)
    # annulus centroid about nucleus
    rn=np.hypot(xx-nx,yy-ny)*PX
    band=(rn>=R1-0.3)&(rn<=R1+0.3)
    thr=np.nanpercentile(I[band],70) if band.sum()>10 else np.inf
    sel=band&(I>thr)
    w=np.clip(I[sel]-thr,0,None)
    if sel.sum()<10 or w.sum()<=0: return dict(nuc_dx=nuc_x,nuc_dy=nuc_y,R=R1,R_about_nucleus=R1,offset=np.nan,offset_frac=np.nan,coverage=np.nan,crest_over_interior=np.nan)
    cx=float(np.average(xx[sel],weights=w)); cy=float(np.average(yy[sel],weights=w))
    _,cen2,prof2=profile(I,cx,cy); R=crest(cen2,prof2)
    if not np.isfinite(R): R=R1
    # interior mean about centroid r<0.5R ; coverage sectors
    rc=np.hypot(xx-cx,yy-cy)*PX; ang=np.arctan2(yy-cy,xx-cx)
    interior=float(I[rc<0.5*R].mean()) if (rc<0.5*R).sum()>=5 else np.nan
    bandm=(rc>=R-0.2)&(rc<=R+0.2)
    cov=0; tot=0; profmax=np.nanmax(prof2[(cen2>=0.5)&(cen2<=3.5)]) if np.any((cen2>=0.5)&(cen2<=3.5)) else np.nan
    for k in range(24):
        a0=-np.pi+k*np.pi/12; a1=a0+np.pi/12
        mm=bandm&(ang>=a0)&(ang<a1)
        if mm.sum()>=3:
            tot+=1
            if np.isfinite(interior) and float(I[mm].mean())>interior: cov+=1
    off=float(np.hypot(nx-cx,ny-cy)*PX)
    return dict(nuc_dx=nuc_x,nuc_dy=nuc_y,ring_cx_dx=float(cx-HALF)*PX,ring_cy_dy=float(cy-HALF)*PX,
                R=float(R),R_about_nucleus=float(R1),offset=off,offset_frac=float(off/R) if R else np.nan,
                coverage=float(cov/tot) if tot else np.nan,crest_over_interior=float(profmax/interior) if interior and interior>0 else np.nan)
if __name__=="__main__":
    codes=sys.argv[1:]
    rows=[]
    for code in codes:
        z=np.load("work/muse_ringgalaxies/stamps/%s.npz"%code)
        d=measure(z["s_f158"].astype(float)); d["code"]=code; rows.append(d)
        print(code,{k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items()},flush=True)
    if rows: pd.DataFrame(rows).to_csv("work/muse_ringgalaxies/measurements.csv",index=False)
    # synthetic measurer check
    rng=np.random.default_rng(20261212)
    # noise sigma: median robust scatter across provided stamps, else synthetic branch uses fixed scale
    sig=30.0
    if codes:
        sc=[]
        for code in codes[:10]:
            z=np.load("work/muse_ringgalaxies/stamps/%s.npz"%code); a=z["s_f158"].astype(float)
            sc.append(1.4826*np.nanmedian(np.abs(a-np.nanmedian(a))))
        sig=float(np.median(sc))
    yy,xx=np.mgrid[0:181,0:181]; X=(xx-HALF)*PX; Y=(yy-HALF)*PX
    print("synthetic check (noise sigma=%.1f nJy/px from stamps)"%sig,flush=True)
    for Rtrue,offtrue in [(0.8,0.0),(0.8,0.24),(1.2,0.0),(1.2,0.36),(1.8,0.0),(1.8,0.54)]:
        # ring centre at origin; nucleus offset by offtrue in x
        rr=np.hypot(X,Y)
        ring=800*np.exp(-0.5*((rr-Rtrue)/0.18)**2)
        nuc=1500*np.exp(-0.5*((np.hypot(X-offtrue,Y))/0.12)**2)
        st=(ring+nuc+rng.normal(0,sig,(181,181))).astype("f4")
        d=measure(st)
        print("true R=%.1f off=%.2f -> Rmeas=%.2f offmeas=%.2f nuc=(%.2f,%.2f) ringc=(%.2f,%.2f) cov=%.2f"%(Rtrue,offtrue,d["R"],d["offset"],d["nuc_dx"],d["nuc_dy"],d.get("ring_cx_dx",np.nan),d.get("ring_cy_dy",np.nan),d["coverage"]),flush=True)
