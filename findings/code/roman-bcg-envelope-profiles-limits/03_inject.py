import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_bcgenvelope")
from bcg_lib import *
from scipy.spatial import cKDTree

prog = sys.argv[1]
B = pd.read_csv("work/muse_bcgenvelope/results/bcg_list.csv", dtype={"prog": str})
Bp = B[B.prog == prog].reset_index(drop=True)
T = pd.read_csv(f"work/muse_bcgenvelope/results/tiles_bcg_{prog}.csv", dtype={"prog": str, "visit": str})
T = T.sort_values("tile_idx").reset_index(drop=True)
ra0 = float(T.ra0.iloc[0]); dec0 = float(T.dec0.iloc[0])
NT = len(T)

controls = []
for _, c in Bp.iterrows():
    ab = bool(c.is_abell)
    Rc = RING_ABELL if ab else RING_OTHER
    for k in range(8):
        ang = np.radians(45 * k)
        ra = c.ra + (Rc * np.sin(ang)) / (3600.0 * np.cos(np.radians(c.dec)))
        dec = c.dec + (Rc * np.cos(ang)) / 3600.0
        X, Y = tangent(ra, dec, ra0, dec0)
        controls.append(dict(cid=c.cluster_id, kind="control", ra=float(ra), dec=float(dec), is_abell=ab,
                             angle=float(45 * k), X=float(X), Y=float(Y), ann=ann_for(ab)))
NC = len(controls)
TX, TY = tangent(T.ra_c.values, T.dec_c.values, ra0, dec0)
tree = cKDTree(np.column_stack([TX, TY]))
EDGES = np.array(BINS_BASE, float); NB = len(EDGES) - 1

CASES = [("base", 0.0, 0.0)]
for h in (30.0, 90.0):
    for F in (1e7, 1e8):
        denom = 2 * np.pi * h * h * (np.exp(-12.0 / h) - np.exp(-230.0 / h))
        CASES.append((f"h{int(h)}_F{int(F):.0e}", h, F / denom))  # (label,h,SB0)
NK = len(CASES)

def usable(fin, mk, sb):
    return np.isfinite(sb) & (fin >= 0.5) & (fin > 0) & (mk <= 0.9 * fin) & (mk < fin)

def load_tile(ti):
    z = np.load(f"work/muse_bcgenvelope/cache/{prog}/tile_{ti:04d}.npz")
    return z["sb"], z["fin"], z["maskf"], z["ra"], z["dec"]

t0 = time.time()
# pass1 pedestals per case/tile/control
ped = np.full((NK, NT, NC), np.nan)
for ti in range(NT):
    try:
        sb, fin, mk, ra, dec = load_tile(ti)
    except Exception:
        continue
    Xsp, Ysp = tangent(ra.ravel(), dec.ravel(), ra0, dec0)
    _, nearest = tree.query(np.column_stack([Xsp, Ysp]), k=1, workers=1)
    mine = (nearest == ti)
    sbv = sb.ravel(); finv = fin.ravel(); mkv = mk.ravel()
    use0 = usable(finv, mkv, sbv) & mine
    for ci, c in enumerate(controls):
        dx = Xsp - c["X"]; dy = Ysp - c["Y"]; r = np.hypot(dx, dy)
        ann_sel = use0 & (r >= c["ann"][0]) & (r < c["ann"][1])
        w = (finv[ann_sel] - mkv[ann_sel])
        for ki, (lab, h, sb0) in enumerate(CASES):
            if sb0 == 0:
                vals = sbv[ann_sel]
            elif ann_sel.any():
                vals = sbv[ann_sel] + sb0 * np.exp(-r[ann_sel] / h)
            else:
                vals = sbv[ann_sel]
            if ann_sel.sum() >= 50:
                ped[ki, ti, ci] = weighted_median(vals, w)
            else:
                far = use0 & (r >= c["ann"][1]) & (r < 1100)
                if far.sum() >= 50:
                    v2 = sbv[far] if sb0 == 0 else sbv[far] + sb0 * np.exp(-r[far] / h)
                    ped[ki, ti, ci] = weighted_median(v2, (finv[far] - mkv[far]))
    del sb
# fallback: median over tiles per case/control
for ki in range(NK):
    for ci in range(NC):
        good = np.isfinite(ped[ki, :, ci])
        if good.any():
            ped[ki, ~good, ci] = np.median(ped[ki, good, ci])
print(prog, "inject pass1 done", round(time.time() - t0, 1), flush=True)

# pass2 accumulate (corrected SB, bins)
sum_w = np.zeros((NK, NC, NB)); sum_wsb = np.zeros((NK, NC, NB))
n_fin = np.zeros((NC, NB)); sum_fin = np.zeros((NC, NB)); sum_mask = np.zeros((NC, NB)); n_tot = np.zeros((NC, NB))
for ti in range(NT):
    try:
        sb, fin, mk, ra, dec = load_tile(ti)
    except Exception:
        continue
    Xsp, Ysp = tangent(ra.ravel(), dec.ravel(), ra0, dec0)
    _, nearest = tree.query(np.column_stack([Xsp, Ysp]), k=1, workers=1)
    mine = (nearest == ti)
    sbv = sb.ravel(); finv = fin.ravel(); mkv = mk.ravel()
    for ci, c in enumerate(controls):
        if np.hypot(TX[ti] - c["X"], TY[ti] - c["Y"]) > c["ann"][1] + 300:
            continue
        dx = Xsp - c["X"]; dy = Ysp - c["Y"]; r = np.hypot(dx, dy)
        sel = mine & (r >= 12) & (r < 230)
        if not sel.any():
            continue
        idx = np.searchsorted(EDGES, r[sel], side="right") - 1
        fv = finv[sel]; mv = mkv[sel]
        n_tot[ci] += np.bincount(idx, minlength=NB)
        fin_sp = fv >= 0.5
        n_fin[ci] += np.bincount(idx[fin_sp], minlength=NB)
        sum_fin[ci] += np.bincount(idx, weights=fv * 100.0, minlength=NB)
        sum_mask[ci] += np.bincount(idx, weights=mv * 100.0, minlength=NB)
        use = fin_sp & (fv > 0) & (mv <= 0.9 * fv) & (mv < fv) & np.isfinite(sbv[sel])
        if not use.any():
            continue
        w = (fv[use] - mv[use]); ii = idx[use]; rr = r[sel][use]; yy = sbv[sel][use]
        base_idx = np.where(use)[0]
        for ki, (lab, h, sb0) in enumerate(CASES):
            vals = yy - ped[ki, ti, ci] + (sb0 * np.exp(-rr / h) if sb0 else 0.0)
            sum_w[ki, ci] += np.bincount(ii, weights=w, minlength=NB)
            sum_wsb[ki, ci] += np.bincount(ii, weights=w * vals, minlength=NB)
    del sb
print(prog, "inject pass2 done", round(time.time() - t0, 1), flush=True)

areas = np.pi * (EDGES[1:] ** 2 - EDGES[:-1] ** 2)
sp_area = (PS_ARCSEC * SP) ** 2
cov = n_fin / (areas / sp_area)[None, :]
masked = np.where(sum_fin > 0, sum_mask / np.maximum(sum_fin, 1), np.nan)
with np.errstate(invalid="ignore", divide="ignore"):
    sb_profiles = np.where(sum_w > 0, sum_wsb / np.maximum(sum_w, 1e-30), np.nan)
valid = (cov >= 0.6) & (masked <= 0.7)
rows = []; prow = []
for ci, c in enumerate(controls):
    Fbase = np.nansum(np.where(valid[ci], sb_profiles[0, ci] * areas / np.maximum(1 - masked[ci], 0.05), 0.0))
    for ki, (lab, h, sb0) in enumerate(CASES):
        if ki == 0:
            continue
        Frec = np.nansum(np.where(valid[ci], sb_profiles[ki, ci] * areas / np.maximum(1 - masked[ci], 0.05), 0.0))
        denom = 2 * np.pi * h * h * (np.exp(-12.0 / h) - np.exp(-230.0 / h))
        Finj = sb0 * denom
        rows.append(dict(prog=prog, cid=c["cid"], angle=c["angle"], case=lab, h=h, SB0=sb0, Finj=Finj,
                         Frec=Frec, Fbase=Fbase, Frec_minus_base=Frec - Fbase,
                         rec_frac=(Frec - Fbase) / Finj, nvalid=int(valid[ci].sum())))
        for b in range(NB):
            prow.append(dict(prog=prog, cid=c["cid"], angle=c["angle"], case=lab, bin=b,
                             rlo=float(EDGES[b]), rhi=float(EDGES[b+1]),
                             sb_inj_minus_base=float(sb_profiles[ki, ci, b] - sb_profiles[0, ci, b]),
                             sb0_model=float(sb0 * np.exp(-0.5 * (EDGES[b] + EDGES[b+1]) / h)),
                             cov=float(cov[ci, b]), masked_frac=float(masked[ci, b])))
pd.DataFrame(rows).to_csv(f"work/muse_bcgenvelope/results/injections_{prog}.csv", index=False)
pd.DataFrame(prow).to_csv(f"work/muse_bcgenvelope/results/injections_profiles_{prog}.csv", index=False)
print(prog, "injections done rows", len(rows), "elapsed", round(time.time() - t0, 1), flush=True)
