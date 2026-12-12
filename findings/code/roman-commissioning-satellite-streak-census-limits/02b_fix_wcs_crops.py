import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys; sys.path.insert(0,"code")
import numpy as np, pandas as pd, asdf
from s3util import get
W="work/muse_satstreak"; TMP=f"{W}/tmp"; os.makedirs(TMP,exist_ok=True); os.makedirs(f"{W}/crops",exist_ok=True)
C=pd.read_csv(f"{W}/candidates_stageA.csv")
def conv(w,px,py):
    r=w.pixel_to_world(float(px),float(py))
    try: return float(r.ra.deg), float(r.dec.deg)
    except Exception: return float(r[0].ra.deg), float(r[0].dec.deg)
for (prog,exp,filt,det),g in C.groupby(["prog","exp","filt","det"]):
    fl=str(filt).lower(); key=f"roman/public/{prog}/L2/{exp}_wfi{int(det):02d}_{fl}_wcs.asdf"; dest=f"{TMP}/wcs_tmp.asdf"
    get(key,dest)
    with asdf.open(dest) as af:
        w=af["roman"].wcs_l2
        for idx in g.index:
            c=C.loc[idx]
            ra1,dec1=conv(w,c.x1,c.y1); ra2,dec2=conv(w,c.x2,c.y2); ram,decm=conv(w,c.cx,c.cy)
            dra=(ra1-ra2)*np.cos(np.radians(decm)); pa=float(np.degrees(np.arctan2(dra,dec1-dec2))%180)
            C.loc[idx,["ra1","dec1","ra2","dec2","ra_mid","dec_mid","pa_sky"]]=[ra1,dec1,ra2,dec2,ram,decm,pa]
    os.remove(dest); print("wcs fixed",prog,exp,det,flush=True)
C.to_csv(f"{W}/candidates_stageA.csv",index=False)
EXP=pd.read_csv(f"{W}/exposures_frozen.csv")
firsts={}
for _,r in EXP.iterrows():
    if r.cls=="first" and str(r.prog) not in firsts: firsts[str(r.prog)]=r
for prog,r in firsts.items():
    exp=str(r.exp); filt=str(r.filt).lower(); det=9
    key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"; dest=f"{TMP}/cal_tmp.asdf"
    get(key,dest)
    with asdf.open(dest) as af:
        ro=af["roman"]; data=np.asarray(ro["data"],dtype=np.float32); dq=np.asarray(ro["dq"])
    os.remove(dest)
    s=data[::8,::8].ravel(); s=s[np.isfinite(s)]; bkg=float(np.median(s)); sig=float(1.4826*np.median(np.abs(s-bkg)))
    np.savez_compressed(f"{W}/crops/crop_{prog}_{exp}_wfi09.npz",data=data[1536:2560,1536:2560],dq=dq[1536:2560,1536:2560],bkg=bkg,sig=sig)
    print("crop saved",prog,exp,flush=True)
