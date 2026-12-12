import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json
import numpy as np, pandas as pd
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
def sky_off(ra,dec,ra0=RA0,dec0=DEC0): return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
be,bn=sky_off(*BCG)
pd.set_option("display.width",260); pd.set_option("display.max_columns",50)

# ---- polar profiles (BCG centre) printed for PA 180-300, r 3-13 ----
P={}
for filt in ["f158","f062","f106","f146","f213"]:
    z=np.load(f"{RES}/polar_{filt}_BCG.npz"); P[filt]=dict(rc=z["rc"],pc=z["pc"],sub=z["sub"],sigma=float(z["sigma"]))
    print(filt,"sigma=%.5g"%P[filt]["sigma"],flush=True)
rc=P["f158"]["rc"]; pc=P["f158"]["pc"]
sel_r=(rc>=3)&(rc<=13)
for filt in ["f158"]:
    sub=P[filt]["sub"]
    print(f"\n{filt} background-subtracted median profile (data units), PA rows 175-300, r=3..13as")
    cols=[f"{r:.1f}" for r in rc[sel_r]]
    print("PA\\r "+" ".join(f"{c:>7s}" for c in cols))
    for i,p in enumerate(pc):
        if 175<=p<=300:
            print(f"{p:6.1f} "+" ".join(f"{v:7.3f}" if np.isfinite(v) else "    nan" for v in sub[i,sel_r]))

# ---- ridge tracking ----
def track(filt,pa_seed,r_seed,pa_lo,pa_hi,win=1.5):
    rc_,pc_,sub,sig=P[filt]["rc"],P[filt]["pc"],P[filt]["sub"],P[filt]["sigma"]
    pts=[]
    # index of seed PA bin
    i0=int(np.argmin(np.abs(pc_-pa_seed)))
    def best(i,rpred):
        row=sub[i]; cand=[j for j in range(len(rc_)) if abs(rc_[j]-rpred)<=win and 3<=rc_[j]<=25 and np.isfinite(row[j]) and row[j]==np.nanmax(row[(np.abs(rc_-rpred)<=win)])]
        if not cand: return None
        j=cand[0]
        if row[j]<5*sig: return None
        # parabolic refine
        rref=rc_[j]
        if 0<j<len(rc_)-1:
            den=row[j-1]-2*row[j]+row[j+1]
            if den<0:
                off=0.5*(row[j-1]-row[j+1])/den
                if abs(off)<=1: rref=rc_[j]+off*(rc_[1]-rc_[0])
        return float(pc_[i]),float(rref),float(row[j])
    # forward
    rpred=r_seed; seq={i0:best(i0,r_seed)}
    for i in range(i0+1,len(pc_)):
        if pc_[i]>pa_hi: break
        b=best(i,rpred)
        if b: seq[i]=b; rpred=b[1]
        else: rpred=seq[max(seq)][1] if seq else r_seed
    rpred=r_seed
    for i in range(i0-1,-1,-1):
        if pc_[i]<pa_lo: break
        b=best(i,rpred)
        if b: seq[i]=b; rpred=b[1]
    out=[seq[i] for i in sorted(seq) if seq[i]]
    return pd.DataFrame(out,columns=["pa","r","val"])

def circle_fit(E,N):
    A=np.vstack([2*E,2*N,np.ones_like(E)]).T; b=E**2+N**2
    sol,*_=np.linalg.lstsq(A,b,rcond=None); xc,yc,c=sol; R=np.sqrt(max(c+xc**2+yc**2,0))
    resid=np.hypot(E-xc,N-yc)-R
    return float(xc),float(yc),float(R),float(np.sqrt(np.mean(resid**2)))

def fwhm_of(medianprof,rc_,rpeak):
    j=int(np.argmin(np.abs(rc_-rpeak))); peak=medianprof[j]
    if not np.isfinite(peak) or peak<=0: return np.nan
    half=peak/2; 
    # left crossing
    jl=j
    while jl>0 and medianprof[jl]>half: jl-=1
    jr=j
    while jr<len(rc_)-1 and medianprof[jr]>half: jr+=1
    def interp(j1,j2):
        y1,y2=medianprof[j1],medianprof[j2]
        if y2==y1: return rc_[j1]
        return rc_[j1]+(half-y1)*(rc_[j2]-rc_[j1])/(y2-y1)
    rl=interp(jl,jl+1) if jl<j else rc_[j]; rr=interp(jr,jr-1) if jr>j else rc_[j]
    return float(rr-rl)

seeds=[("main",247.5,6.2,175,300),("innerSMH",217.5,3.8,190,245),("inner2",217.5,5.7,190,250),("outer",222.5,10.9,200,250)]
ridge_rows=[]; ridge_pts={}
for sname,pa_s,r_s,lo,hi in seeds:
    for filt in ["f158","f062","f106","f146","f213"]:
        tr=track(filt,pa_s,r_s,lo,hi)
        if len(tr)<3:
            print(sname,filt,"track len",len(tr),flush=True); continue
        tr["ridge"]=sname; tr["filter"]=filt; ridge_rows.append(tr)
        ridge_pts[(sname,filt)]=tr
        E=tr.r.values*np.sin(np.radians(tr.pa.values)); N=tr.r.values*np.cos(np.radians(tr.pa.values))
        xc,yc,R,rms=circle_fit(E,N)
        # fixed-centre (BCG) rms
        rms0=float(np.sqrt(np.mean((tr.r.values-np.median(tr.r.values))**2)))
        # median profile over ridge PAs -> width, peak
        sub=P[filt]["sub"]; pc_=P[filt]["pc"]; rc_=P[filt]["rc"]
        idx=[int(np.argmin(np.abs(pc_-p))) for p in tr.pa.values]
        medp=np.nanmedian(sub[idx,:],axis=0)
        fw=fwhm_of(medp,rc_,float(np.median(tr.r.values)))
        jpk=int(np.argmax(np.where((rc_>=3)&(rc_<=25),medp,-np.inf)))
        print(f"{sname} {filt}: nPA={len(tr)} PA {tr.pa.min():.0f}-{tr.pa.max():.0f} rmed={np.median(tr.r):.2f} "
              f"circle centre offset E={xc:+.2f} N={yc:+.2f} |off|={np.hypot(xc,yc):.2f} Rfit={R:.2f} rms={rms:.2f} rms_fixedBCG={rms0:.2f} "
              f"FWHM={fw:.2f} peakmed={medp[jpk]:.4f} at r={rc_[jpk]:.2f}",flush=True)
        tr.to_csv(f"{RES}/ridge_{sname}_{filt}.csv",index=False)
print("ridge tracking done",flush=True)

# ---- SB calibration: pixel sum within 1.6as of BCG vs L4 aper16 (f062 label1: 66902 nJy) ----
pix_area_sr=(0.055*np.pi/648000)**2
for filt in ["f062","f158"]:
    g=np.load(f"{RES}/grid_{filt}.npy")
    n=g.shape[0]; ax=(np.arange(n)-n//2)*0.055  # E rel RA0 approx (grid built ix from E+40, centre at 40/0.055)
    # grid index: ix = round((E+40)/0.055); E=0 at ix=727.27 not centre. rebuild coords:
    E1=(np.arange(n))*0.055-40; N1=E1.copy()
    EE,NN=np.meshgrid(E1,N1)
    m=np.hypot(EE-be,NN-bn)<=1.6
    bgm=(np.hypot(EE-be,NN-bn)>=2.4)&(np.hypot(EE-be,NN-bn)<=2.8)
    s=np.nansum(g[m]-np.nanmedian(g[bgm]))
    print(filt,"BCG r1.6as pixel sum(data)=",s," x71.1 (MJy/sr->nJy/pix) =",s*71.1,"nJy ; x325 (if nJy/pix direct /pixarea?) ",s/0.055**2,flush=True)
print("pix_area_sr",pix_area_sr,"MJy/sr->nJy per pix factor",pix_area_sr*1e15,"per arcsec2 factor",pix_area_sr*1e15/0.055**2)
