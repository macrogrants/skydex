import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Match slim detections to eligible sources; build (source,prog,filt,epoch,detector) units.
Frozen RULES 2026-12-14. No logR here (mag_unit only)."""
import glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

W = "work/muse_lmcnonlin"
S = pd.read_parquet(f"{W}/sources.parquet")
RA0, DEC0 = 80.28, -69.48
cosd = np.cos(np.deg2rad(DEC0))
sx = (S["ra"].to_numpy() * cosd) * 3600.0
sy = S["dec"].to_numpy() * 3600.0
tree = cKDTree(np.column_stack([sx, sy]))
files = sorted(glob.glob(f"{W}/cat_slim/*.parquet"))
print("slim files:", len(files), "sources:", len(S), flush=True)
parts = []
for fi, path in enumerate(files):
    t = pd.read_parquet(path)
    if len(t) == 0: continue
    dx = (t["ra_psf"].to_numpy(float) * cosd) * 3600.0
    dy = t["dec_psf"].to_numpy(float) * 3600.0
    dist, idx = tree.query(np.column_stack([dx, dy]), k=1, workers=1)
    # Amendment A2: mutual nearest neighbours within 0.5 arcsec only.
    dtree = cKDTree(np.column_stack([dx, dy]))
    sdist, sidx = dtree.query(np.column_stack([sx, sy]), k=1, workers=1)
    mutual = np.zeros(len(t), bool)
    cand = dist <= 0.5
    spos = idx[cand]
    mutual[np.where(cand)[0][sidx[spos] == np.where(cand)[0]]] = True
    keep = mutual
    if not keep.any(): continue
    d = t.loc[keep].copy()
    d["src"] = S["src"].to_numpy()[idx[keep]]
    d["sep"] = dist[keep]
    # at most one detection per source per file (closest); mutual NN already
    # guarantees uniqueness, this is a belt-and-braces dedupe (mechanics).
    d = d.sort_values("sep").drop_duplicates("src", keep="first")
    d["mag"] = 31.4 - 2.5 * np.log10(d["psf_flux"].to_numpy(float))
    d["sn"] = d["psf_flux"] / d["psf_flux_err"]
    d["aper_ratio"] = d["aper08_flux"] / d["psf_flux"]
    parts.append(d[["src", "prog", "filt", "epoch", "det", "exp", "mag", "sn", "sep",
                    "image_flags", "psf_flags", "sharpness", "aper_ratio", "x_psf", "y_psf"]])
    if (fi + 1) % 72 == 0: print(f"file {fi+1}/{len(files)} matched_rows={sum(len(p) for p in parts)}", flush=True)
D = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
print("matched detections:", len(D), flush=True)
D.to_parquet(f"{W}/detections_matched.parquet", index=False)
if len(D) == 0: raise SystemExit("STOP: no matched detections")
g = D.groupby(["src", "prog", "filt", "epoch", "det"], sort=True)
U = g.agg(n_det=("mag", "size"), mag_unit=("mag", "median"),
          sat_frac=("image_flags", lambda s: float((((s.astype("int64") & 2) != 0)).mean())),
          nonlin_frac=("image_flags", lambda s: float((((s.astype("int64") & 65536) != 0)).mean())),
          sharp_med=("sharpness", "median"), aper_ratio=("aper_ratio", "median"),
          sep_med=("sep", "median")).reset_index()
bi = D.loc[D.groupby(["src", "prog", "filt", "epoch", "det"])["sn"].idxmax(),
           ["src", "prog", "filt", "epoch", "det", "exp", "x_psf", "y_psf", "mag"]].rename(
    columns={"exp": "best_exp", "x_psf": "best_x", "y_psf": "best_y", "mag": "best_mag"})
U = U.merge(bi, on=["src", "prog", "filt", "epoch", "det"], how="left")
U = U.merge(S[["src", "ra", "dec", "G", "bp_rp", "nn", "det"]].rename(columns={"det": "det1018"}),
            on="src", how="left")
U.to_parquet(f"{W}/units.parquet", index=False)
cnt = U.groupby(["prog", "filt", "epoch"]).size().rename("n_units").reset_index()
cnt.to_csv(f"{W}/units_counts.csv", index=False)
print(cnt.to_string()); print("units:", len(U), "DONE 03_scan")
