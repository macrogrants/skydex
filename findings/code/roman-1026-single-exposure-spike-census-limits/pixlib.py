import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Shared stamp measurement for planted test and real L2 stamps (RULES sec.3-4).
import numpy as np

RADII=(1.0,1.5,2.0,3.0,5.0,8.0)

def measure_stamp(data, cx, cy, dq=None):
    """data: 2D float (nJy/px), centre (cx,cy) in stamp coords (x=col).
    Returns growth/morphology metrics dict. Background annulus 12<=r<18."""
    data=np.asarray(data,float)
    yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
    rr=np.hypot(xx-cx,yy-cy)
    ann=(rr>=12)&(rr<18)&np.isfinite(data)
    bkg=float(np.median(data[ann])) if ann.sum()>=20 else 0.0
    mad=float(1.4826*np.median(np.abs(data[ann]-bkg))) if ann.sum()>=20 else np.nan
    sub=data-bkg
    F={}
    for r in RADII:
        m=(rr<=r)&np.isfinite(data)
        F[r]=float(np.nansum(sub[m])); F[f"n{r:g}"]=int(m.sum())
    f3=F[3.0]; f5=F[5.0]
    peakfrac=np.nan
    if np.isfinite(f3) and f3!=0:
        m=(rr<=2)&np.isfinite(data)
        peakfrac=float(np.nanmax(sub[m])/f3) if m.any() else np.nan
    # flux-weighted second moment r<5, UNclipped (RULES A1: zero-mean noise cancels)
    m=(rr<5)&np.isfinite(data)
    w=sub[m]; r2=(rr[m]**2)
    sigma_mom=float(np.sqrt(np.sum(w*r2)/np.sum(w)/2.0)) if w.sum()>0 else np.nan
    # windowed centroid offset (Gaussian window sigma 2 px, bg-subtracted clipped in r<6)
    mw=(rr<6)&np.isfinite(data)
    wg=np.exp(-0.5*(rr[mw]**2)/4.0)*np.clip(sub[mw],0,None)
    if wg.sum()>0:
        ncx=float(np.sum(wg*xx[mw])/wg.sum()); ncy=float(np.sum(wg*yy[mw])/wg.sum())
        coff=float(np.hypot(ncx-cx,ncy-cy))
    else:
        coff=np.nan
    sat3=0
    if dq is not None:
        sat3=int(((np.asarray(dq)[rr<=3] & 2)>0).sum())
    f3snr=float(f3/(mad*np.sqrt(max(F.get("n3",1),1)))) if mad and np.isfinite(mad) and mad>0 else np.nan
    out=dict(bkg=bkg,mad=mad,F1=F[1.0],F15=F[1.5],F2=F[2.0],F3=f3,F5=f5,F8=F[8.0],
             r15_5=(F[1.5]/f5 if f5 else np.nan), r3_5=(f3/f5 if f5 else np.nan),
             peakfrac=peakfrac,sigma_mom=sigma_mom,centroid_off=coff,dq_sat_r3=sat3,
             F3_snr=f3snr)
    return out

def verdict(m):
    """Frozen RULES sec.4 verdicts from a measure_stamp dict."""
    if not (np.isfinite(m.get("F3",np.nan)) and m["F3"]>0 and np.isfinite(m.get("F5",np.nan)) and m["F5"]>0):
        return "FAIL_OTHER"
    if m.get("dq_sat_r3",0)>0:
        return "FAIL_OTHER"
    if (np.isfinite(m.get("peakfrac",np.nan)) and m["peakfrac"]>=0.80) or \
       (np.isfinite(m.get("r15_5",np.nan)) and m["r15_5"]>=0.93) or \
       (np.isfinite(m.get("sigma_mom",np.nan)) and m["sigma_mom"]<=0.35):
        return "FAIL_CR"
    if (np.isfinite(m.get("F3_snr",np.nan)) and m["F3_snr"]<8) or \
       (np.isfinite(m.get("centroid_off",np.nan)) and m["centroid_off"]>1.5):
        return "FAIL_OTHER"
    if m["r15_5"]<=0.88 and m["peakfrac"]<=0.75 and m["sigma_mom"]>=0.45 \
       and m["centroid_off"]<=1.5 and m["F3_snr"]>=8:
        return "PASS_PSF"
    return "AMBIG"
