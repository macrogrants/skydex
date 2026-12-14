import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Catalogue-level predecessor-exposure latent check (RULES frozen):
# read-only reuse of the muse_1061varnative per-exposure light-curve
# cache. For each finalist, its per-exposure detections (within 1as);
# in the preceding exposure on the same detector (same filter sequence),
# is there a bright (mag<=18.5) detection within 2.5px of the same pixel?
# Finalists absent from the cache -> NOT_RUN-NO-CACHE-ROW. The full L2
# predecessor-pixel test is NOT RUN (stated); no verdict rests on latent
# exclusion (single visit by design).
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT = "work/muse_1061orphan"
F = pd.read_csv(f"{OUT}/finalists_pixel.csv")

def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]

CACHE = "work/muse_1061varnative/results/lightcurves.parquet"
rows = []
try:
    D = pd.read_parquet(CACHE)
    print("cache", len(D), list(D.columns), flush=True)
    # Amendment A1 mechanics: cache uses ra_psf/dec_psf/x_psf/y_psf
    ren = {"ra_psf": "ra", "dec_psf": "dec", "x_psf": "x", "y_psf": "y"}
    D = D.rename(columns={k: v for k, v in ren.items() if k in D.columns})
    need = {"ra", "dec", "mag", "x", "y"}
    have = need.issubset(set(D.columns))
except Exception as e:
    D = None; have = False; print("cache read fail", repr(e), flush=True)

if D is not None and have:
    # exposure order per (filter, detector) by median t, if available
    if "exp" in D.columns and "det" in D.columns and "filt" in D.columns:
        E = D.groupby(["filt", "exp", "det"]).t.median().reset_index().sort_values(["filt", "det", "t"])
        E["prev_exp"] = E.groupby(["filt", "det"]).exp.shift(1)
        prevmap = {((r.filt, r.exp, r.det)): r.prev_exp for r in E.itertuples()}
        byexp = {(f, e, d): g for (f, e, d), g in D.groupby(["filt", "exp", "det"])}
    else:
        prevmap = {}; byexp = {}
        print("cache lacks exp/det/filt columns: predecessor check impossible", flush=True)
    tree = cKDTree(unit(D.ra.values, D.dec.values))
    for _, r in F.iterrows():
        idx = tree.query_ball_point(unit([r.ra], [r.dec])[0], 2 * np.sin(np.radians(1.0 / 3600) / 2))
        sub = D.iloc[idx].copy() if idx else D.iloc[0:0]
        if len(sub):
            sep = 2 * np.arcsin(np.clip(np.linalg.norm(unit(sub.ra, sub.dec) - unit([r.ra], [r.dec])[0], axis=1) / 2, 0, 1)) * 206264.80624709636
            sub = sub[sep <= 1.0]
        if len(sub) == 0:
            rows.append(dict(rid=int(r.rid), n_det_cat=0, n_exp=0, n_with_prev=0, prev_bright_hits=0,
                             latent="NOT_RUN-NO-CACHE-ROW")); continue
        hits = 0; nprev = 0; exps = set()
        if prevmap:
            for _, drow in sub.iterrows():
                exps.add(drow.exp)
                pe = prevmap.get((drow.filt, drow.exp, drow.det))
                if pe is None or (isinstance(pe, float) and np.isnan(pe)): continue
                nprev += 1
                g = byexp.get((drow.filt, pe, drow.det))
                if g is None: continue
                near = g[(np.abs(g.x.values - drow.x) <= 2.5) & (np.abs(g.y.values - drow.y) <= 2.5) & (g.mag.values <= 18.5)]
                if len(near): hits += 1
            lat = "PASS" if hits == 0 else "SUSPECT"
        else:
            lat = "NOT_RUN-NO-EXP-COLS"
        rows.append(dict(rid=int(r.rid), n_det_cat=int(len(sub)), n_exp=len(exps), n_with_prev=int(nprev),
                         prev_bright_hits=int(hits), latent=lat))
else:
    for _, r in F.iterrows():
        rows.append(dict(rid=int(r.rid), n_det_cat=0, n_exp=0, n_with_prev=0, prev_bright_hits=0,
                         latent="NOT_RUN-NO-CACHE-ROW"))
T = pd.DataFrame(rows); T.to_csv(f"{OUT}/latent_check.csv", index=False)
print(T.to_string(index=False)); print("DONE")
