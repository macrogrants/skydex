import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""02 source selection from L4 catalogues of the 9 selected exposures (frozen
RULES.md): bright isolated sources, AB(kron)<19, 60 px from edges, at most the
20 brightest per (exposure, detector). Also saves per-detector catalogue xy
arrays (catxy/) used later for victim-emptiness checks."""
import sys, os
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from catread import read_remote_parquet_columns
from loadgate import load1, gate
from s3util import ls

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
os.makedirs(W + "catxy", exist_ok=True)

SIZES = {}
for prog in ("1020", "1083"):
    _, keys = ls(f"roman/public/{prog}/L4/")
    for k, m, s in keys:
        if k.endswith("_cat.parquet") and "_p_" not in k:
            SIZES[k] = s
print("cat sizes", len(SIZES), flush=True)

COLS = ["x_psf", "y_psf", "ra", "dec", "kron_flux", "image_flags"]
SEL = pd.read_csv(W + "selected_exposures.csv", dtype={"prog": str, "exp": str})
targets = []
for it in SEL.itertuples():
    prog, exp, filt = str(it.prog), str(it.exp), str(it.filt)
    for det in range(1, 19):
        gate()
        key = f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
        out, meta, nb = read_remote_parquet_columns(key, SIZES[key], COLS)
        x = out["x_psf"].astype(float); y = out["y_psf"].astype(float)
        kron = out["kron_flux"].astype(float); flags = out["image_flags"].astype(int)
        ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(kron) & (kron > 0)
        np.save(f"{W}catxy/{prog}_{exp}_{filt}_wfi{det:02d}.npy", np.c_[x[ok], y[ok]].astype("f4"))
        ab = np.where(ok, 31.4 - 2.5*np.log10(np.maximum(kron, 1e-30)), np.nan)
        cand = np.where(ok & (x > 60) & (x < 4028) & (y > 60) & (y < 4028) & (ab < 19.0))[0]
        if len(cand) == 0:
            print(it.stratum, exp, filt, det, "no candidates", flush=True); continue
        allidx = np.where(ok)[0]
        tree = cKDTree(np.c_[x[allidx], y[allidx]])
        pos = {v: i for i, v in enumerate(allidx)}
        neigh = tree.query_ball_point(np.c_[x[cand], y[cand]], 12.0)
        iso = np.ones(len(cand), bool)
        for k, m in enumerate(neigh):
            tk = kron[cand[k]]
            for j in m:
                if j != pos[cand[k]] and kron[allidx[j]] > 0.01*tk:
                    iso[k] = False; break
        cand = cand[iso]
        if len(cand) == 0:
            print(it.stratum, exp, filt, det, "none isolated", flush=True); continue
        order = cand[np.argsort(-kron[cand])[:20]]
        for ci in order:
            targets.append(dict(stratum=str(it.stratum), prog=prog, exp=exp, filt=filt, det=det,
                                x=float(x[ci]), y=float(y[ci]), ra=float(out["ra"][ci]), dec=float(out["dec"][ci]),
                                kron=float(kron[ci]), ab=float(ab[ci]), image_flags=int(flags[ci]),
                                sat=bool(flags[ci] & 2)))
        print(it.stratum, exp, filt, f"wfi{det:02d}", "kept", len(order), "load", load1(), flush=True)

T = pd.DataFrame(targets)
T["source_id"] = np.arange(len(T))
T.to_csv(W + "targets.csv", index=False)
print("TOTAL targets", len(T), flush=True)
if len(T):
    print(T.groupby(["stratum", "sat"]).size().to_string(), flush=True)
print("DONE select", flush=True)
