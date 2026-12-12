"""Final table: one row per candidate with the best z-window break statistic.
Outputs: work/spec/verdict.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
if __name__ == "__main__":
    C = pd.read_csv("./candidates.csv")
    try:
        BR = pd.read_csv("spec/break.csv")
    except Exception:
        BR = pd.DataFrame()
    rows = []
    for r in C.itertuples():
        files = sorted(glob.glob("spec/ext/%s__*.npz" % r.cid))
        best = None
        if len(files):
            try:
                z = np.load(files[0])
                best = dict(best_z=None, nframes=len(files))
            except Exception:
                pass
        sub = BR[BR.cid == r.cid] if len(BR) else None
        rec = dict(cid=r.cid, ra=r.ra, dec=r.dec, kron_abmag=r.kron_abmag, sharpness=r.sharpness,
                   nframes=len(files))
        if sub is not None and len(sub):
            # best by most negative (most blue-side deficit) sn_mean
            row = sub.sort_values("sn_mean").iloc[0]
            rec.update(best_z=row["z"], sn_mean=row["sn_mean"], sn_blue=row["sn_blue"], brk_nm=row["brk_nm"], n_break=len(sub))
        rows.append(rec)
    R = pd.DataFrame(rows)
    R.to_csv("spec/verdict.csv", index=False)
    print(R.to_string(index=False))
