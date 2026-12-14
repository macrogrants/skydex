import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Frozen census + capped tiers (RULES sec.2). Fetch 18 L4 cats one at a time, slim, delete raw.
import sys, json, re, time
import numpy as np, pandas as pd
sys.path.insert(0,"code")
from s3util import ls, get
OUT="work/muse_1026flare"; TMP=os.path.join(OUT,"tmpcat"); os.makedirs(TMP,exist_ok=True); os.makedirs(os.path.join(OUT,"results"),exist_ok=True)
t0=time.time()
_,keys=ls("roman/public/1026/L4/")
cat=[k for k,_,_ in keys if re.search(r"/r0102601001001001001_0001_wfi\d+_f146_cat\.parquet$",k)]
cat.sort(); print("per-exposure cats",len(cat),flush=True)
import pyarrow.parquet as pq
WANT=["ra_psf","dec_psf","psf_flux","psf_flux_err","sharpness","fwhm","roundness1","ellipticity",
      "is_extended","x_psf","y_psf","nn_distance","aper01_flux","aper02_flux","aper04_flux","aper08_flux",
      "aper16_flux","fluxfrac_radius_50","segment_area","psf_gof","image_flags","psf_flags"]
rows=[]; meta0=None; schema=None
for k in cat:
    dest=os.path.join(TMP,os.path.basename(k)); get(k,dest)
    pf=pq.ParquetFile(dest)
    if schema is None:
        schema=pf.schema_arrow.names
        md={kk.decode():vv.decode() for kk,vv in (pf.metadata.metadata or {}).items()}
        meta0={kk:md.get(kk) for kk in ("roman.meta.exposure.start_time","roman.meta.exposure.end_time",
          "roman.meta.exposure.exposure_time","roman.meta.visit.nexposures","roman.meta.program.title",
          "roman.meta.pointing.target_ra","roman.meta.pointing.target_dec","roman.meta.instrument.optical_element")}
    cols=[c for c in WANT if c in schema]
    det=int(re.search(r"wfi(\d+)",k).group(1))
    T=pd.read_parquet(dest,columns=cols); os.remove(dest)
    for c in WANT:
        if c not in T.columns: T[c]=np.nan
    T["det"]=det
    rows.append(T)
    print("det",det,"rows",len(T),"t",round(time.time()-t0,1),flush=True)
P=pd.concat(rows,ignore_index=True)
P["snr"]=P.psf_flux/P.psf_flux_err
P["mag"]=31.4-2.5*np.log10(P.psf_flux.where(P.psf_flux>0))
P=P[np.isfinite(P.ra_psf)&np.isfinite(P.dec_psf)&(P.psf_flux>0)].copy()
P["rid"]=np.arange(len(P))
P.to_parquet(os.path.join(OUT,"results/catalogue_slim.parquet"),compression="zstd",index=False)

def n(mask): return int(np.asarray(mask).sum())
snr5=P.snr>=5; snr10=P.snr>=10
normal=P.sharpness.between(0.3,1.3); low=P.sharpness<0.3; high=P.sharpness>1.3
ext=P.is_extended.astype(bool).fillna(False)
edge=P.x_psf.between(20,4068)&P.y_psf.between(20,4068)
magwin=P.mag.between(18.0,24.0)
census=dict(meta=meta0,n_rows_all_slim=int(len(P)),n_snr5=n(snr5),n_snr10=n(snr10),
  n_normal_snr10=n(snr10&normal),n_lowsharp_snr10=n(snr10&low),n_highsharp_snr10=n(snr10&high),
  n_lowsharp_snr10_ext=n(snr10&low&ext),n_highsharp_snr10_ext=n(snr10&high&ext),
  n_lowsharp_snr10_point=n(snr10&low&~ext),n_highsharp_snr10_point=n(snr10&high&~ext),
  sharpness_nan_snr10=n(snr10&P.sharpness.isna()),
  fwhm_pcts={str(q):float(P.loc[snr10,"fwhm"].quantile(q)) for q in (0.01,0.05,0.5,0.95,0.99)},
  sharp_pcts={str(q):float(P.loc[snr10,"sharpness"].quantile(q)) for q in (0.01,0.05,0.5,0.95,0.99)},
  fluxfrac50_pcts={str(q):float(P.loc[snr10,"fluxfrac_radius_50"].quantile(q)) for q in (0.01,0.5,0.99)} if "fluxfrac_radius_50" in P else {})
# per-detector x tier table (morphology-control background)
tab=[]
for det,g in P.groupby("det"):
    s10=g.snr>=10
    tab.append(dict(det=int(det),n_snr5=int((g.snr>=5).sum()),n_snr10=int(s10.sum()),
      n_low=int((s10&(g.sharpness<0.3)).sum()),n_normal=int((s10&g.sharpness.between(0.3,1.3)).sum()),
      n_high=int((s10&(g.sharpness>1.3)).sum())))
pd.DataFrame(tab).to_csv(os.path.join(OUT,"results/census_perdet.csv"),index=False)
# mag-bin x tier
mb=[]
for lo,hi in [(0,18),(18,20),(20,21),(21,22),(22,23),(23,24),(24,30)]:
    m=P.mag.between(lo,hi)&snr10
    mb.append(dict(mag_lo=lo,mag_hi=hi,n=int(m.sum()),low=int((m&low).sum()),normal=int((m&normal).sum()),high=int((m&high).sum())))
pd.DataFrame(mb).to_csv(os.path.join(OUT,"results/census_magbin.csv"),index=False)
census["perdet"]=tab; census["magbin"]=mb
# frozen capped tiers: brightest 60 by SNR within eligibility
spike=P[snr10&magwin&edge&(low|high)].copy()
spike["side"]=np.where(spike.sharpness<0.3,"low","high")
spike=spike.sort_values(["snr","sharpness"],ascending=[False,True])
capS=spike.head(60).copy(); capS["tier"]="SPIKE"
ctrl=P[snr10&magwin&edge&normal&(~ext)&(P.nn_distance>2.0)].copy()
ctrl=ctrl.sort_values(["snr","sharpness"],ascending=[False,True])
capC=ctrl.head(60).copy(); capC["tier"]="CONTROL"
census["n_spike_eligible"]=int(len(spike)); census["n_control_eligible"]=int(len(ctrl))
census["n_spike_cap"]=int(len(capS)); census["n_control_cap"]=int(len(capC))
census["spike_cap_side"]={k:int(v) for k,v in capS.side.value_counts().items()} if len(capS) else {}
census["spike_cap_mag_range"]=[float(capS.mag.min()),float(capS.mag.max())] if len(capS) else []
census["control_cap_mag_range"]=[float(capC.mag.min()),float(capC.mag.max())] if len(capC) else []
cols=["rid","tier","det","ra_psf","dec_psf","mag","snr","sharpness","fwhm","is_extended","x_psf","y_psf","nn_distance"]+ \
     (["side"] if "side" in capS else [])
cap=pd.concat([capS[cols],capC[[c if c!="side" else c for c in cols if c in capC.columns]].assign(side="control") if False else capC],ignore_index=True)
# harmonise: ensure side column
if "side" not in cap: cap["side"]="control"
cap.loc[cap.tier=="CONTROL","side"]="control"
cap=cap[["rid","tier","side","det","ra_psf","dec_psf","mag","snr","sharpness","fwhm","is_extended","x_psf","y_psf","nn_distance"]]
cap.to_csv(os.path.join(OUT,"results/capped_sample.csv"),index=False)
json.dump(census,open(os.path.join(OUT,"results/census.json"),"w"),indent=1)
print(json.dumps({k:v for k,v in census.items() if k not in("perdet","magbin")},indent=1)[:4000],flush=True)
print(tab,flush=True); print(mb,flush=True)
print("01 DONE",round(time.time()-t0,1),"cap spike",len(capS),"ctrl",len(capC),flush=True)
