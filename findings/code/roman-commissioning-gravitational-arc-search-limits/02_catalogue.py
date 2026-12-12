import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

# Catalogue support (no pixels): per frozen cluster/control, annulus median colour
# and sources near flagged features are extracted in 04_features.py using this table's medians.
C = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
rows = []
for _, r in C.iterrows():
    prog = str(r.prog)
    df = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet", columns=["ra", "dec", "m158", "C1", "sn158", "snshort", "short_filt"])
    dra = (df.ra.values - float(r.ra)) * np.cos(np.radians(float(r.dec))) * 3600.0
    ddec = (df.dec.values - float(r.dec)) * 3600.0
    rad = np.hypot(dra, ddec)
    ann = (rad >= 10) & (rad <= float(r.R))
    bright = ann & (df.m158.values >= 19) & (df.m158.values <= 21) & (df.snshort.values >= 3) & np.isfinite(df.C1.values)
    rows.append(dict(tid=str(r.cluster_id), prog=prog, R=float(r.R), n_annulus=int(ann.sum()),
                     n_bright=int(bright.sum()),
                     med_C1_bright=float(np.median(df.C1.values[bright])) if bright.sum() else np.nan,
                     short_filt=str(df.short_filt.mode().values[0]) if len(df) else ""))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("work/muse_arcs/results/annulus_medians.csv", index=False)
print("saved")
