"""Frozen bar classifier (RULES.md 2026-12-12). Shared verbatim by real-sample classifier and injection scorer."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np
PX=0.055; HALF=90
def moments(arr, r50_cat):
    """e/PA in inner (r<=1.2*r50c) and outer annulus (1.2*r50c<r<=min(2.5*r50c,2.5arcsec)), r50c clipped [0.4,1.2] arcsec."""
    yy,xx=np.mgrid[0:arr.shape[0],0:arr.shape[1]]; dx=(xx-HALF)*PX; dy=(yy-HALF)*PX; r=np.hypot(dx,dy)
    bg=np.nanmedian(arr[(r>=3.0)&(r<=4.9)]); I=np.clip(np.where(np.isfinite(arr),arr,bg)-bg,0,None)
    r50c=float(np.clip(r50_cat,0.4,1.2))
    def em(mask):
        w=I[mask]; x=dx[mask]; y=dy[mask]; tot=w.sum()
        if tot<=0 or mask.sum()<10: return np.nan,np.nan,0.0
        mx=(w*x).sum()/tot; my=(w*y).sum()/tot; X=x-mx; Y=y-my
        cxx=(w*X*X).sum()/tot; cyy=(w*Y*Y).sum()/tot; cxy=(w*X*Y).sum()/tot
        tr=cxx+cyy; det=np.sqrt(max((cxx-cyy)**2+4*cxy*cxy,0.0)); l1=max((tr+det)/2,1e-30); l2=max((tr-det)/2,0.0)
        e=1-np.sqrt(l2/l1); pa=(0.5*np.degrees(np.arctan2(2*cxy,cxx-cyy)))%180.0
        # arctan2(2cxy, cxx-cyy)/2 gives major-axis angle from x-axis; keep stamp-frame deg, consistent within stamp
        return float(e),float(pa),float(tot)
    ein,pain,fin=em(r<=1.2*r50c); eout,paout,fout=em((r>1.2*r50c)&(r<=min(2.5*r50c,2.5)))
    dpa=abs(pain-paout)%180.0; dpa=min(dpa,180-dpa) if np.isfinite(dpa) else np.nan; dpa=min(dpa,180-dpa); dpa=abs(dpa-0) if dpa<=90 else 180-dpa
    # PA modulo 180, difference folded to [0,90]
    dpa=abs(pain-paout)%180.0
    if dpa>90: dpa=180-dpa
    return dict(e_in=ein,pa_in=pain,e_out=eout,pa_out=paout,pa_diff=float(dpa) if np.isfinite(dpa) else np.nan,flux_in=fin,flux_out=fout,peak_bg=float(bg))
def classify(m):
    if not np.isfinite(m["e_in"]): return "disk_nobar","no_moment"
    ein,eout,dpa=m["e_in"],m["e_out"],m["pa_diff"]
    if ein>=0.40 and (((eout==eout and ein-eout>=0.15 and dpa>=20)) or (eout==eout and eout<0.25 and ein>=0.45)): return "bar_clear","frozen_moment_rule"
    if ein>=0.35: return "bar_weak","e_in>=0.35_fails_clear"
    return "disk_nobar","e_in<0.35"
