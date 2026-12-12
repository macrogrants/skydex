"""Corrected sanity (b): min highz-master separation per sample-subset star (RULES amendment)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.spatial import cKDTree
ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"
samp = pd.read_csv(f"{OUT}/sample.csv")
sub = samp.sample(n=min(500, len(samp)), random_state=20261212)
def unit(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)]
best = np.full(len(sub), np.inf)
U = unit(sub.ra.values, sub.dec.values)
for fn in range(4):
    hz = pq.read_table(f"{ROOT}/work/highz/master/1084_{fn}.parquet", columns=["ra", "dec"]).to_pandas()
    hz = hz[np.isfinite(hz.ra.values) & np.isfinite(hz.dec.values)]
    tree = cKDTree(unit(hz.ra.values, hz.dec.values))
    chord, _ = tree.query(U, k=1)
    s = np.degrees(2*np.arcsin(np.clip(chord/2, 0, 1)))*3600
    best = np.minimum(best, s)
    print(f"chunk {fn}: min-sep<1arcsec so far {int((best<1).sum())}/{len(sub)}", flush=True)
print(f"SANITY_B corrected: {int((best<1).sum())}/{len(sub)} = {float((best<1).mean()):.3f} within 1 arcsec; "
      f"median min sep={np.median(best):.3f} arcsec; p90={np.quantile(best,0.9):.3f}")
pd.DataFrame(dict(rid=sub.rid.values, ra=sub.ra.values, dec=sub.dec.values, sep_arcsec=best)).to_csv(f"{OUT}/sanity_b.csv", index=False)
