import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import csv, io, urllib.request, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
CLUST={"1049":(149.97053079189956,2.465842241591269),"1062":(58.20922072180269,-49.450038118376696),"1084":(262.04197722163764,72.78655985762306),"1061":(52.46083,-52.58)}
COLS=["ra","dec","x_psf","y_psf","ellipticity","orientation_sky","orientation_pix","semimajor","semiminor","fwhm","sharpness","nn_distance","is_extended","psf_flux","psf_flux_err","kron_flux","kron_flux_err","psf_flags","image_flags","segment_area"]
def pick_exp(prog):
    ra0,dec0=CLUST[prog]; best=None
    for r in csv.DictReader(open(f"data/index/exposures_{prog}.csv")):
        if r["filt"]!="F158" or r["quality"]!="OK": continue
        dra=(float(r["target_ra"])-ra0)*np.cos(np.deg2rad(dec0)); ddec=float(r["target_dec"])-dec0
        d=np.hypot(dra,ddec)
        if best is None or d<best[0]: best=(d,r)
    return best
def fetch(prog,exp):
    rows=[]
    for det in range(1,19):
        key=f"{BASE}/{prog}/L4/{exp}_wfi{det:02d}_f158_cat.parquet"
        try:
            with urllib.request.urlopen(urllib.request.Request(key,headers={"User-Agent":"muse-clustershear-audit/1.0"}),timeout=180) as r:
                raw=r.read()
        except Exception as e:
            print(prog,exp,det,"FAIL",e,flush=True); continue
        t=pq.read_table(io.BytesIO(raw),columns=COLS)
        d=t.to_pandas(); d["det"]=det; rows.append(d)
        print(prog,exp,det,len(d),flush=True)
    return pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
def stats(d,label):
    e=d.ellipticity.values.astype(float); pa=np.deg2rad(d.orientation_sky.values.astype(float))
    ev=e*np.exp(2j*pa)
    ok=np.isfinite(ev.real)&np.isfinite(ev.imag)
    ev=ev[ok]
    if len(ev)<10: return dict(label=label,n=int(len(d)),n_ok=int(ok.sum()))
    med=np.median(ev.real)+1j*np.median(ev.imag)
    dev=np.concatenate([ev.real-med.real,ev.imag-med.imag]); sig=1.4826*np.median(np.abs(dev-np.median(dev)))
    return dict(label=label,n=int(len(d)),n_ok=int(len(ev)),frac_ok=float(ok.mean()),
      e_med_abs=float(abs(med)),sigma_e=float(sig),e_p50=float(np.median(np.abs(ev))),
      e_p84=float(np.percentile(np.abs(ev),84)),semi_med=float(np.nanmedian(d.semimajor.values)),
      fwhm_med=float(np.nanmedian(d.fwhm.values)),sharp_med=float(np.nanmedian(d.sharpness.values)))
out=[]
os.makedirs("work/muse_clustershear/audit_raw",exist_ok=True)
for prog in ["1049","1062","1084","1061"]:
    dist,r=pick_exp(prog); exp=r["exp"]
    print("PICK",prog,exp,"dist_deg",dist,"exptime",r["exptime"],flush=True)
    d=fetch(prog,exp)
    if len(d)==0: continue
    d.to_parquet(f"work/muse_clustershear/audit_raw/{prog}_{exp}_f158_slim.parquet",index=False)
    flux=d.kron_flux.values.astype(float); flux=np.where(flux>0,flux,d.psf_flux.values.astype(float))
    with np.errstate(all="ignore"): mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
    d["mag"]=mag; d["snr"]=d.psf_flux.values/d.psf_flux_err.values
    ext=d.is_extended.fillna(False).values.astype(bool)
    for lo,hi in [(17,20),(20,22),(22,23.5),(23.5,25),(25,26.5),(26.5,28)]:
        m=(mag>=lo)&(mag<hi)
        out.append(dict(prog=prog,exp=exp,ext="point",**stats(d[m&~ext],f"{prog} point {lo}-{hi}")))
        out.append(dict(prog=prog,exp=exp,ext="ext",**stats(d[m&ext],f"{prog} ext {lo}-{hi}")))
    out.append(dict(prog=prog,exp=exp,ext="all",**stats(d,f"{prog} all")))
    # per-detector bright point median vector (PSF proxy)
    m=(mag>=17.5)&(mag<=21.5)&(~ext)
    sub=d[m]
    for det,g in sub.groupby("det"):
        out.append(dict(prog=prog,exp=exp,ext=f"PSFdet{int(det)}",**stats(g,f"{prog} PSF det{det}")))
pd.DataFrame(out).to_csv("work/muse_clustershear/results/audit_stats.csv",index=False)
print(pd.DataFrame(out).to_string())
