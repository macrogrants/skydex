import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Parent detections for program 1007 F146. Preferred path (RULES): read-only
# reuse of the sibling muse_1007pmroman det_1007.parquet cache if its
# done-marker exists. Fallback: fetch the 1224 public 1007 F146 L4 detector
# catalogues with identical cuts, adapted from muse_1007pmroman/01_fetch.py
# (extract/mid_mjd, credited there), deleting each catalogue after use.
import warnings, re, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
OUT="work/muse_1007orphan"; os.makedirs(OUT+"/cat_scratch",exist_ok=True)
t0=time.time()
def log(s): print("%.1fs %s"%(time.time()-t0,s),flush=True)
if os.path.exists("work/muse_1007pmroman/det_1007.done") and os.path.exists("work/muse_1007pmroman/det_1007.parquet"):
    log("REUSE sibling cache work/muse_1007pmroman/det_1007.parquet (read-only)")
    raise SystemExit(0)
log("sibling cache absent; fetching 1007 F146 catalogues (fallback path)")
from astropy.time import Time
import sys; sys.path.insert(0,"code")
from s3util import get
import pyarrow.parquet as pq
RA0,RA1,DEC0,DEC1=293.70,295.05,46.00,46.75
COLS=["ra_psf","dec_psf","x_psf","y_psf","psf_flux","psf_flux_err","sharpness","is_extended","det"]
def extract(df,exp,det_fb,mjd,prog):
    fl=df.psf_flux.values.astype(float); fe=df.psf_flux_err.values.astype(float)
    with np.errstate(divide="ignore",invalid="ignore"):
        snr=fl/fe; mag=31.4-2.5*np.log10(np.where(fl>0,fl,np.nan))
    ra=df.ra_psf.values.astype(float); dec=df.dec_psf.values.astype(float)
    sharp=df.sharpness.values.astype(float)
    ext=df.is_extended.values.astype(bool) if "is_extended" in df else np.zeros(len(df),bool)
    good=(fl>0)&(fe>0)&np.isfinite(snr)&(snr>=10)&np.isfinite(mag)&(mag<=21.5)&(sharp>=0.3)&(sharp<=1.3)&(~ext)&np.isfinite(ra)&np.isfinite(dec)&(ra>=RA0)&(ra<=RA1)&(dec>=DEC0)&(dec<=DEC1)
    if not good.any(): return None
    detv=df.det.values.astype(int) if "det" in df else np.full(len(df),det_fb)
    return pd.DataFrame(dict(ra=ra[good],dec=dec[good],mjd=np.full(int(good.sum()),float(mjd)),exp=exp,
        det=detv[good].astype(np.int16),mag=mag[good].astype(np.float32),snr=snr[good].astype(np.float32),
        sharp=sharp[good].astype(np.float32),x=df.x_psf.values.astype(float)[good],y=df.y_psf.values.astype(float)[good],prog=np.int16(prog)))
def mid_mjd(meta):
    s=meta.get(b"roman.meta.exposure.start_time",b"").decode(); e=meta.get(b"roman.meta.exposure.end_time",b"").decode()
    return 0.5*(Time(s,format="isot").mjd+Time(e,format="isot").mjd)
keys=[]
for line in open("data/index/keys.tsv"):
    k=line.split("\t")[0]; p=k.split("/")
    if len(p)>=5 and p[2]=="1007" and p[3]=="L4" and "_wfi" in p[4] and p[4].endswith("_f146_cat.parquet"):
        keys.append(k)
keys=sorted(keys); parts=[]
for i,k in enumerate(keys):
    dest=OUT+"/cat_scratch/tmp_cat.parquet"
    if os.path.exists(dest): os.remove(dest)
    get(k,dest)
    pf=pq.ParquetFile(dest); mjd=mid_mjd(pf.metadata.metadata or {})
    df=pd.read_parquet(dest)
    fn=k.split("/")[-1]; exp=fn.split("_wfi")[0]
    det_fb=int(re.search(r"_wfi(\d+)_",fn).group(1))
    r=extract(df,exp,det_fb,mjd,1007)
    if r is not None: parts.append(r)
    os.remove(dest)
    if i%100==0: log("cat %d/%d kept %d"%(i,len(keys),sum(len(p) for p in parts)))
out=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
out.to_parquet(OUT+"/det_1007.parquet",index=False)
open(OUT+"/det_1007.done","w").write("rows %d\n"%len(out))
log("FETCH DONE rows %d"%len(out))
