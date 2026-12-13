import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, urllib.request, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
COLS=["ra","dec","x_psf","y_psf","ellipticity","orientation_sky","orientation_pix","semimajor","semiminor","fwhm","sharpness","nn_distance","is_extended","psf_flux","psf_flux_err","kron_flux","kron_flux_err","psf_flags","image_flags","segment_area"]
sel=pd.read_csv("work/muse_weakpeak/results/exposure_selection_1049.csv",dtype=str)
prog="1049"; exps=sorted(sel.exp.tolist())
os.makedirs(f"work/muse_weakpeak/slim/{prog}",exist_ok=True)
meta=[]
print(prog,"exposures",len(exps),flush=True)
for exp in exps:
    for det in range(1,19):
        out=f"work/muse_weakpeak/slim/{prog}/{exp}_wfi{det:02d}_f158.parquet"
        if os.path.exists(out):
            meta.append(dict(prog=prog,exp=exp,det=det,status="cached",rows=-1)); continue
        key=f"{BASE}/{prog}/L4/{exp}_wfi{det:02d}_f158_cat.parquet"
        try:
            with urllib.request.urlopen(urllib.request.Request(key,headers={"User-Agent":"muse-weakpeak-fetch/1.0"}),timeout=300) as r: raw=r.read()
            d=pq.read_table(io.BytesIO(raw),columns=COLS).to_pandas(); del raw
            flux=d.psf_flux.values.astype(float)
            with np.errstate(all="ignore"): mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            keep=np.isfinite(d.ellipticity.values)&np.isfinite(d.orientation_sky.values)&np.isfinite(mag)&(mag>=17.0)&(mag<=26.0)
            d=d[keep].copy(); d["det"]=det; d["prog"]=prog; d["exp"]=exp; d["magpsf"]=mag[keep]
            d.to_parquet(out,index=False)
            meta.append(dict(prog=prog,exp=exp,det=det,status="ok",rows=len(d)))
        except Exception as e:
            meta.append(dict(prog=prog,exp=exp,det=det,status=f"FAIL {e}",rows=0)); print("FAIL",prog,exp,det,e,flush=True)
    print(prog,exp,"done",flush=True)
pd.DataFrame(meta).to_csv("work/muse_weakpeak/results/fetch_log_1049.csv",index=False)
print(pd.DataFrame(meta).status.value_counts().to_string())
print("rows kept",pd.DataFrame(meta).query("status==chr(111)+chr(107)").rows.sum() if False else pd.DataFrame(meta)[pd.DataFrame(meta).status=="ok"].rows.sum())
