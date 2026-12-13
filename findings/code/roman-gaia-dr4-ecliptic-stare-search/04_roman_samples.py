import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, json
import pandas as pd, numpy as np, pyarrow.parquet as pq
from astropy.time import Time

OUT="work/muse_gaiadr4ecliptic/roman"; os.makedirs(OUT, exist_ok=True)
audit=pd.read_csv("work/muse_gaiadr4ecliptic/footprint_audit.csv")
meta=[]

def abmag(f):
    f=np.asarray(f,float)
    with np.errstate(invalid="ignore"):
        return np.where(f>0, 31.4-2.5*np.log10(np.where(f>0,f,np.nan)), np.nan)

# 1020 ucd masters
for p in sorted(glob.glob("work/ucd/s1020_p*/master.parquet")):
    field=p.split("/")[-2]
    pf=pq.ParquetFile(p); names=pf.schema_arrow.names
    sncols=[c for c in names if c.startswith("snmax_")]
    cols=["rid","ra","dec","mjd","n","nep","nexp","nn"]+[c for c in names if c.startswith(("f_","e_","ext_","snmax_","n_"))]
    cols=[c for c in dict.fromkeys(cols) if c in names]
    t=pq.read_table(p, columns=cols).to_pandas()
    snmax=t[sncols].max(axis=1)
    best_i=np.nanargmax(np.where(np.isfinite(t[sncols].values), t[sncols].values, -np.inf), axis=1)
    filts=[c.replace("snmax_","") for c in sncols]
    best_filt=np.array(filts, dtype=object)[best_i]
    ext_best=np.array([t[f"ext_{f}"].values[i] if f"ext_{f}" in t else np.nan for i,f in enumerate(best_filt)])
    best_flux=np.array([t[f"f_{f}"].values[i] if f"f_{f}" in t else np.nan for i,f in enumerate(best_filt)])
    q=(snmax>=10)&(t["n"]>=3)
    s=pd.DataFrame(dict(field=field, prog="1020", rid=t.rid.values, ra=t.ra.values, dec=t.dec.values,
                        mjd=t.mjd.values, ndet=t["n"].values, snmax=snmax.values, best_filt=best_filt,
                        best_flux=best_flux, best_ab=abmag(best_flux), ext_best=ext_best, nn=t["nn"].values if "nn" in t else np.nan))
    s=s[q.values if hasattr(q,"values") else q].reset_index(drop=True)
    s.to_parquet(f"{OUT}/sample_{field}.parquet", index=False)
    arow=audit[audit.field==field].iloc[0]
    meta.append(dict(field=field, prog="1020", n_sample=len(s), mjd_median=float(arow.mjd_median),
                     ra0=float(s.ra.median()), dec0=float(s.dec.median())))
    print(field, len(s), flush=True)

# 1083 Orion irvar master
p="work/irvar/master/orion_master.parquet"
pf=pq.ParquetFile(p); names=pf.schema_arrow.names
fcols=[c for c in names if c.startswith("f_")]
t=pq.read_table(p, columns=["cid","ra","dec","ndet"]+[c for c in names if c.startswith(("f_","e_","ext_","n_")) and not c.startswith(("fmin","fmax"))]).to_pandas()
snarrs=[]; filts=[]
for fc in fcols:
    ec="e_"+fc[2:]
    if ec in t:
        snarrs.append(t[fc].values/t[ec].values); filts.append(fc[2:])
SN=np.vstack(snarrs).T
snmax=np.nanmax(np.where(np.isfinite(SN),SN,-np.inf),axis=1)
best_i=np.nanargmax(np.where(np.isfinite(SN),SN,-np.inf),axis=1)
best_filt=np.array(filts,dtype=object)[best_i]
ext_best=np.array([t[f"ext_{f}"].values[i] if f"ext_{f}" in t else np.nan for i,f in enumerate(best_filt)])
best_flux=np.array([t[f"f_{f}"].values[i] for i,f in enumerate(best_filt)])
ext_any=np.zeros(len(t),bool)
for f in filts:
    if f"ext_{f}" in t: ext_any |= (t[f"ext_{f}"].values<0.5)
q=(snmax>=10)&(t["ndet"].values>=2)&ext_any
oi=pd.read_csv("work/irvar/l4/orion_index.csv")
mjd_med=float(np.median(Time(oi["exposure.start_time"].astype(str).tolist(), format="isot").mjd))
s=pd.DataFrame(dict(field="1083_orion", prog="1083", rid=t.cid.values, ra=t.ra.values, dec=t.dec.values,
                    mjd=np.full(len(t), mjd_med), ndet=t.ndet.values, snmax=snmax, best_filt=best_filt,
                    best_flux=best_flux, best_ab=abmag(best_flux), ext_best=ext_best, nn=np.nan))
s=s[q].reset_index(drop=True)
s.to_parquet(f"{OUT}/sample_1083_orion.parquet", index=False)
meta.append(dict(field="1083_orion", prog="1083", n_sample=len(s), mjd_median=mjd_med, ra0=float(s.ra.median()), dec0=float(s.dec.median())))
print("1083_orion", len(s), mjd_med, flush=True)

# 1083 303 built master
p="work/muse_gaiadr4ecliptic/master303.parquet"
t=pq.read_table(p).to_pandas(); names=list(t.columns)
sncols=[c for c in names if c.startswith("snmax_")]
SN=t[sncols].values; snmax=np.nanmax(np.where(np.isfinite(SN),SN,-np.inf),axis=1)
best_i=np.nanargmax(np.where(np.isfinite(SN),SN,-np.inf),axis=1)
filts=[c.replace("snmax_","") for c in sncols]
best_filt=np.array(filts,dtype=object)[best_i]
ext_best=np.array([t[f"ext_{f}"].values[i] if f"ext_{f}" in t else np.nan for i,f in enumerate(best_filt)])
best_flux=np.array([t[f"f_{f}"].values[i] if f"f_{f}" in t else np.nan for i,f in enumerate(best_filt)])
q=(snmax>=10)&(t["nfilt"].values>=2)&(t["ndet"].values>=3)
s=pd.DataFrame(dict(field="1083_303", prog="1083", rid=t.rid.values, ra=t.ra.values, dec=t.dec.values,
                    mjd=t.mjd.values, ndet=t.ndet.values, snmax=snmax, best_filt=best_filt,
                    best_flux=best_flux, best_ab=abmag(best_flux), ext_best=ext_best, nn=np.nan))
s=s[q].reset_index(drop=True)
s.to_parquet(f"{OUT}/sample_1083_303.parquet", index=False)
meta.append(dict(field="1083_303", prog="1083", n_sample=len(s), mjd_median=float(s.mjd.median()), ra0=float(s.ra.median()), dec0=float(s.dec.median())))
print("1083_303", len(s), flush=True)

pd.DataFrame(meta).to_csv("work/muse_gaiadr4ecliptic/roman_sample_meta.csv", index=False)
print("SAMPLES DONE")
