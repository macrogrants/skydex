import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY (no Gaia matching, no orphan list):
# parent-sample counts per mag tier / n_dates / nn, faint-stratum cluster counts,
# Gaia cache sizes. Read-only reuse of sibling caches.
import json, numpy as np, pandas as pd
import pyarrow.parquet as pq

OUT="work/muse_keporphanx"; os.makedirs(OUT, exist_ok=True)
res={}
S=pd.read_parquet("work/muse_kepgaia4new/sample_1087.parquet")
res["sample_rows"]=int(len(S))
bins=[(0,17),(17,18),(18,19),(19,19.5),(19.5,20),(20,21.5)]
res["sample_by_mag"]={f"{a}-{b}": int(((S.mag_f146>a)&(S.mag_f146<=b)).sum()) if a>0 else int((S.mag_f146<=b).sum()) for a,b in bins}
res["sample_n_dates"]={str(k):int(v) for k,v in S.n_dates.value_counts().sort_index().items()}
res["sample_nn_lt2"]=int((S.nn_arcsec<2).sum()); res["sample_nn_lt1p5"]=int((S.nn_arcsec<1.5).sum())
res["sample_epoch_mjd_med"]=float(S.epoch_mjd.median()); res["sample_det_med"]=float(S.n_det.median())
res["sample_cols"]=list(S.columns)
C=pq.read_table("work/muse_keppmroman/clusters.parquet", columns=["mag_med","n","n_exp"]).to_pandas()
res["clusters_rows"]=int(len(C))
res["clusters_faint_20_21p5_n_ge3"]=int(((C.mag_med>20)&(C.mag_med<=21.5)&(C.n>=3)).sum())
res["clusters_le20_n_ge3"]=int(((C.mag_med<=20)&(C.n>=3)).sum())
del C
for f in ("work/muse_kepgaia4new/gaia/gaia4_1087.csv","work/pm/kepler1087/gaia_all.parquet"):
    try:
        pf=pq.ParquetFile(f); res[f]={"rows":int(pf.metadata.num_rows)}
    except Exception:
        n=sum(1 for _ in open(f)); res[f]={"rows_lines":int(n)}
with open(f"{OUT}/stepzero.json","w") as fh: json.dump(res,fh,indent=2)
print(json.dumps(res,indent=2))
