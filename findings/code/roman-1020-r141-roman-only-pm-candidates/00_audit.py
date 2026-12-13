import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, glob, json
root="."
def schema(p):
    try:
        m=pq.read_metadata(p); return m.num_rows, m.schema_arrow.names
    except Exception as e:
        return f"ERR {e}", []
for name,p in [
 ("ucd_p04_det",f"{root}/work/ucd/s1020_p04/det.parquet"),
 ("ucd_p04_master",f"{root}/work/ucd/s1020_p04/master.parquet"),
 ("irvar_orion_det",f"{root}/work/irvar/master/orion_det.parquet"),
 ("irvar_orion_master",f"{root}/work/irvar/master/orion_master.parquet"),
 ("gaiadr4ecl_det303",f"{root}/work/muse_gaiadr4ecliptic/det303.parquet"),
 ("gaiadr4ecl_master303",f"{root}/work/muse_gaiadr4ecliptic/master303.parquet"),
]:
    n,cols=schema(p); print(f"== {name} rows={n}\n cols={cols}",flush=True)
# p04 det epoch/filter summary (design only)
try:
    d=pd.read_parquet(f"{root}/work/ucd/s1020_p04/det.parquet")
    print("p04 det shape",d.shape)
    for c in d.columns:
        if d[c].dtype.kind in "fiu" and d[c].notna().sum()>0:
            print(f"  {c}: min={d[c].min()} max={d[c].max()} nunq={d[c].nunique()}")
    if "epoch" in d: print(d.groupby(["epoch"]).size())
    if "filt" in d: print(d.groupby(["epoch","filt"]).size() if "epoch" in d else d.groupby(["filt"]).size())
    if "mjd" in d and "epoch" in d: print(d.groupby("epoch")["mjd"].agg(["min","max","median"]))
except Exception as e: print("p04det ERR",e)
try:
    d=pd.read_parquet(f"{root}/work/muse_gaiadr4ecliptic/det303.parquet")
    print("det303 shape",d.shape, list(d.columns))
    for c in ("mjd","filt","exp"):
        if c in d: print(c, d[c].min(), d[c].max(), d[c].nunique())
except Exception as e: print("det303 ERR",e)
# gaia caches
for pat in ["dr4_s1020_p04.csv","dr3_s1020_p04.csv","dr4_1083_303stare.csv","dr3_1083_303stare.csv","dr4_1083_orion_irvar.csv"]:
    g=glob.glob(f"{root}/work/muse_gaiadr4ecliptic/gaia/{pat}")
    if g:
        try:
            df=pd.read_csv(g[0],nrows=3); n=sum(1 for _ in open(g[0]))-1
            print(pat,"rows~",n,"cols",list(df.columns))
        except Exception as e: print(pat,"ERR",e)
    else: print(pat,"MISSING")
# exposures summaries
for p in [f"{root}/data/index/exposures_1020.csv", f"{root}/work/irvar/l4/orion_index.csv", f"{root}/work/muse_gaiadr4ecliptic/exposures303_chosen.csv"]:
    try:
        e=pd.read_csv(p); print(p, e.shape, list(e.columns))
        tc=[c for c in e.columns if "mjd" in c.lower() or c.lower() in ("start","t0")]
        for c in tc: print("  ",c,e[c].min(),e[c].max(),e[c].nunique())
        if "filt" in e: print(e["filt"].value_counts().to_dict())
    except Exception as ex: print(p,"ERR",ex)
# tracklets
for p in [f"{root}/work/muse_gaiadr4sso/tracklets.csv", f"{root}/work/movers/candidates/candidates_final.csv"]:
    try:
        t=pd.read_csv(p); print(p,t.shape,list(t.columns)); print(t.head(3).to_string())
    except Exception as e: print(p,"ERR",e)
print("DONE")
