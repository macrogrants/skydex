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

# centres: bcg, far controls, alt (Abell only)
centres = []
for _, c in Bp.iterrows():
    ab = bool(c.is_abell)
    centres.append(dict(cid=c.cluster_id, kind="bcg", ra=float(c.ra), dec=float(c.dec), is_abell=ab, angle=np.nan))
    if ab:
        centres.append(dict(cid=c.cluster_id, kind="alt_bcg", ra=SIMBAD_BCG_ABELL[0], dec=SIMBAD_BCG_ABELL[1], is_abell=True, angle=np.nan))
    Rc = RING_ABELL if ab else RING_OTHER
    for k in range(8):
        ang = np.radians(45 * k)
        ra = c.ra + (Rc * np.sin(ang)) / (3600.0 * np.cos(np.radians(c.dec)))
        dec = c.dec + (Rc * np.cos(ang)) / 3600.0
        centres.append(dict(cid=c.cluster_id, kind="control", ra=float(ra), dec=float(dec), is_abell=ab, angle=float(45 * k)))
for c in centres:
    X, Y = tangent(c["ra"], c["dec"], ra0, dec0)
    c["X"] = float(X); c["Y"] = float(Y)
    c["edges"] = np.array(bins_for(c["is_abell"]), float)
    c["ann"] = ann_for(c["is_abell"])
NC = len(centres)
NT = len(T)
TX, TY = tangent(T.ra_c.values, T.dec_c.values, ra0, dec0)
tree = cKDTree(np.column_stack([TX, TY]))

def usable(fin, mk, sb):
    return np.isfinite(sb) & (fin >= 0.5) & (fin > 0) & (mk <= 0.9 * fin) & (mk < fin)

def load_tile(ti):
    cp = f"work/muse_bcgenvelope/cache/{prog}/tile_{ti:04d}.npz"
    z = np.load(cp)
    return z["sb"], z["fin"], z["maskf"], z["ra"], z["dec"]

# ---- pass 1: per-tile pedestals per centre + global annulus values + sigma_sp
ped = np.full((NT, NC), np.nan)
ped_flag = np.zeros((NT, NC), dtype=int)  # 0 annulus, 1 far, 2 progmedian (filled later)
n_ann_mat = np.zeros((NT, NC), dtype=int)
n_inner_mat = np.zeros((NT, NC), dtype=int)
ann_global_vals = [[] for _ in range(NC)]
ann_global_w = [[] for _ in range(NC)]
t0 = time.time()
for ti in range(NT):
    try:
        sb, fin, mk, ra, dec = load_tile(ti)
    except Exception as e:
        print("LOADFAIL", ti, type(e).__name__, flush=True); continue
    Xsp, Ysp = tangent(ra.ravel(), dec.ravel(), ra0, dec0)
    _, nearest = tree.query(np.column_stack([Xsp, Ysp]), k=1, workers=1)
    mine = (nearest == ti)
    if not mine.any():
        continue
    sbv_all = sb.ravel(); finv_all = fin.ravel(); mkv_all = mk.ravel()
    use_all = usable(finv_all, mkv_all, sbv_all) & mine
    for ci, c in enumerate(centres):
        dx = Xsp - c["X"]; dy = Ysp - c["Y"]
        r = np.hypot(dx, dy)
        sel_ann = use_all & (r >= c["ann"][0]) & (r < c["ann"][1])
        n_ann = int(sel_ann.sum())
        n_ann_mat[ti, ci] = n_ann
        n_inner_mat[ti, ci] = int((use_all & (r >= 12) & (r < 230)).sum())
        w = (finv_all[sel_ann] - mkv_all[sel_ann])
        if n_ann:
            ann_global_vals[ci].append(sbv_all[sel_ann].astype(np.float32))
            ann_global_w[ci].append(w.astype(np.float32))
        if n_ann >= 50:
            ped[ti, ci] = weighted_median(sbv_all[sel_ann], w); ped_flag[ti, ci] = 0
        else:
            sel_far = use_all & (r >= c["ann"][1]) & (r < 1100)
            if int(sel_far.sum()) >= 50:
                ped[ti, ci] = weighted_median(sbv_all[sel_far], (finv_all[sel_far] - mkv_all[sel_far]))
                ped_flag[ti, ci] = 1
    del sb
    if (ti + 1) % 20 == 0:
        print(prog, "pass1", ti + 1, "/", NT, "elapsed", round(time.time() - t0, 1), flush=True)

global_bg = np.full(NC, np.nan); sigma_sp = np.full(NC, np.nan)
for ci in range(NC):
    if ann_global_vals[ci]:
        v = np.concatenate(ann_global_vals[ci]); w = np.concatenate(ann_global_w[ci])
        global_bg[ci] = weighted_median(v, w)
        sigma_sp[ci] = 1.4826 * np.median(np.abs(v - np.median(v)))
    # program-median fallback for tiles with no pedestal
    good = np.isfinite(ped[:, ci])
    med = np.nanmedian(ped[good, ci]) if good.any() else global_bg[ci]
    miss = ~good
    ped[miss, ci] = med; ped_flag[miss, ci] = 2

ped_rows = []
for ti in range(NT):
    for ci, c in enumerate(centres):
        ped_rows.append(dict(prog=prog, tile_idx=ti, cell=T.cell.iloc[ti], visit=str(T.visit.iloc[ti]),
                             cid=c["cid"], kind=c["kind"], angle=c["angle"], pedestal=ped[ti, ci],
                             ped_flag=int(ped_flag[ti, ci]), n_ann_usable=int(n_ann_mat[ti, ci]),
                             n_inner_usable=int(n_inner_mat[ti, ci]), global_bg=global_bg[ci]))
pd.DataFrame(ped_rows).to_csv(f"work/muse_bcgenvelope/results/pedestals_{prog}.csv", index=False)

# ---- pass 2: accumulate profiles
class BinAccum:
    def __init__(self, edges):
        self.edges = np.asarray(edges, float); self.nb = len(edges) - 1
        n = self.nb
        self.sum_w = np.zeros(n); self.sum_wsb_c = np.zeros(n); self.sum_wsb_raw = np.zeros(n)
        self.n_fin = np.zeros(n); self.n_tot = np.zeros(n)
        self.sum_fin_pix = np.zeros(n); self.sum_mask_pix = np.zeros(n)
        self.q_sum_w = np.zeros((4, n)); self.q_sum_wsb_c = np.zeros((4, n))
        self.q_fin_pix = np.zeros((4, n)); self.q_mask_pix = np.zeros((4, n)); self.q_n_fin = np.zeros((4, n))
    def add(self, dx, dy, sb_c, sb_raw, fin, mk, want_quad):
        r = np.hypot(dx, dy)
        idx = np.searchsorted(self.edges, r, side="right") - 1
        sel = (idx >= 0) & (idx < self.nb) & (r >= self.edges[0])
        if not sel.any():
            return
        idx = idx[sel]; nb = self.nb
        self.n_tot += np.bincount(idx, minlength=nb)
        fin_sp = fin[sel] >= 0.5
        self.n_fin += np.bincount(idx[fin_sp], minlength=nb)
        self.sum_fin_pix += np.bincount(idx, weights=fin[sel] * 100.0, minlength=nb)
        self.sum_mask_pix += np.bincount(idx, weights=mk[sel] * 100.0, minlength=nb)
        use = fin_sp & (fin[sel] > 0) & (mk[sel] <= 0.9 * fin[sel]) & (mk[sel] < fin[sel]) & np.isfinite(sb_c[sel])
        if use.any():
            w = fin[sel][use] - mk[sel][use]
            self.sum_w += np.bincount(idx[use], weights=w, minlength=nb)
            self.sum_wsb_c += np.bincount(idx[use], weights=w * sb_c[sel][use], minlength=nb)
            self.sum_wsb_raw += np.bincount(idx[use], weights=w * sb_raw[sel][use], minlength=nb)
        if want_quad:
            pa = (np.degrees(np.arctan2(dx[sel], dy[sel])) + 360.0) % 360.0
            q = np.minimum((pa // 90).astype(int), 3)
            key = q * nb + idx
            self.q_fin_pix += np.bincount(key, weights=fin[sel] * 100.0, minlength=4 * nb).reshape(4, nb)
            self.q_mask_pix += np.bincount(key, weights=mk[sel] * 100.0, minlength=4 * nb).reshape(4, nb)
            self.q_n_fin += np.bincount(key[fin_sp], minlength=4 * nb).reshape(4, nb)
            if use.any():
                kk = key[use]; w = fin[sel][use] - mk[sel][use]
                self.q_sum_w += np.bincount(kk, weights=w, minlength=4 * nb).reshape(4, nb)
                self.q_sum_wsb_c += np.bincount(kk, weights=w * sb_c[sel][use], minlength=4 * nb).reshape(4, nb)

acc_all = [BinAccum(c["edges"]) for c in centres]
acc_visit = {}  # (ci, visit) -> BinAccum, bcg/alt only
visit_of_tile = [str(v) for v in T.visit.values]
for ti in range(NT):
    try:
        sb, fin, mk, ra, dec = load_tile(ti)
    except Exception:
        continue
    Xsp, Ysp = tangent(ra.ravel(), dec.ravel(), ra0, dec0)
    _, nearest = tree.query(np.column_stack([Xsp, Ysp]), k=1, workers=1)
    mine = (nearest == ti)
    sbv = sb.ravel(); finv = fin.ravel(); mkv = mk.ravel()
    for ci, c in enumerate(centres):
        need = c["ann"][1]
        # quick reject by tile centre distance
        if np.hypot(TX[ti] - c["X"], TY[ti] - c["Y"]) > need + 300:
            continue
        dx = Xsp - c["X"]; dy = Ysp - c["Y"]
        r = np.hypot(dx, dy)
        sel = mine & (r < c["edges"][-1])
        if not sel.any():
            continue
        sb_c = sbv - ped[ti, ci]
        want_q = c["kind"] in ("bcg", "alt_bcg")
        acc_all[ci].add(dx[sel], dy[sel], sb_c[sel], sbv[sel], finv[sel], mkv[sel], want_q)
        if want_q:
            vk = (ci, visit_of_tile[ti])
            if vk not in acc_visit:
                acc_visit[vk] = BinAccum(c["edges"])
            acc_visit[vk].add(dx[sel], dy[sel], sb_c[sel], sbv[sel], finv[sel], mkv[sel], False)
    del sb
    if (ti + 1) % 20 == 0:
        print(prog, "pass2", ti + 1, "/", NT, "elapsed", round(time.time() - t0, 1), flush=True)

def extract(a, c):
    edges = a.edges; nb = a.nb
    areas = np.pi * (edges[1:] ** 2 - edges[:-1] ** 2)
    sp_area = (PS_ARCSEC * SP) ** 2
    exp_bin = areas / sp_area
    with np.errstate(invalid="ignore", divide="ignore"):
        sb_c = np.where(a.sum_w > 0, a.sum_wsb_c / np.maximum(a.sum_w, 1e-30), np.nan)
        sb_raw = np.where(a.sum_w > 0, a.sum_wsb_raw / np.maximum(a.sum_w, 1e-30), np.nan)
    cov = a.n_fin / exp_bin
    masked = np.where(a.sum_fin_pix > 0, a.sum_mask_pix / np.maximum(a.sum_fin_pix, 1), np.nan)
    return sb_c, sb_raw, cov, masked, areas

rows = []
for ci, c in enumerate(centres):
    sb_c, sb_raw, cov, masked, areas = extract(acc_all[ci], c)
    for b in range(acc_all[ci].nb):
        rows.append(dict(prog=prog, cid=c["cid"], kind=c["kind"], angle=c["angle"], ra=c["ra"], dec=c["dec"],
                         is_abell=c["is_abell"], visit="ALL", bin=b, rlo=float(c["edges"][b]), rhi=float(c["edges"][b+1]),
                         rmid=float(0.5*(c["edges"][b]+c["edges"][b+1])),
                         sb_corr=sb_c[b], sb_raw=sb_raw[b], global_bg=global_bg[ci],
                         excess_global=(sb_raw[b] - global_bg[ci]),
                         cov=cov[b], masked_frac=masked[b], n_fin_sp=float(acc_all[ci].n_fin[b]),
                         sigma_sp=sigma_sp[ci]))
for (ci, vk), a in sorted(acc_visit.items()):
    c = centres[ci]
    sb_c, sb_raw, cov, masked, areas = extract(a, c)
    for b in range(a.nb):
        rows.append(dict(prog=prog, cid=c["cid"], kind=c["kind"], angle=c["angle"], ra=c["ra"], dec=c["dec"],
                         is_abell=c["is_abell"], visit=vk, bin=b, rlo=float(c["edges"][b]), rhi=float(c["edges"][b+1]),
                         rmid=float(0.5*(c["edges"][b]+c["edges"][b+1])),
                         sb_corr=sb_c[b], sb_raw=sb_raw[b], global_bg=global_bg[ci],
                         excess_global=(sb_raw[b] - global_bg[ci]),
                         cov=cov[b], masked_frac=masked[b], n_fin_sp=float(a.n_fin[b]),
                         sigma_sp=sigma_sp[ci]))
pd.DataFrame(rows).to_csv(f"work/muse_bcgenvelope/results/profiles_{prog}.csv", index=False)

qrows = []
for ci, c in enumerate(centres):
    if c["kind"] not in ("bcg", "alt_bcg"):
        continue
    a = acc_all[ci]
    sp_area = (PS_ARCSEC * SP) ** 2
    areas = np.pi * (a.edges[1:] ** 2 - a.edges[:-1] ** 2)
    for q in range(4):
        with np.errstate(invalid="ignore", divide="ignore"):
            qsb = np.where(a.q_sum_w[q] > 0, a.q_sum_wsb_c[q] / np.maximum(a.q_sum_w[q], 1e-30), np.nan)
            qmask = np.where(a.q_fin_pix[q] > 0, a.q_mask_pix[q] / np.maximum(a.q_fin_pix[q], 1), np.nan)
        qcov = a.q_n_fin[q] / np.maximum((areas / sp_area) / 4.0, 1e-30)
        for b in range(a.nb):
            qrows.append(dict(prog=prog, cid=c["cid"], kind=c["kind"], quadrant=q, bin=b,
                              rlo=float(a.edges[b]), rhi=float(a.edges[b+1]),
                              sb_corr=qsb[b], cov=qcov[b], masked_frac=qmask[b]))
pd.DataFrame(qrows).to_csv(f"work/muse_bcgenvelope/results/quadrants_{prog}.csv", index=False)
pd.DataFrame(centres).drop(columns=["edges", "ann"]).to_csv(f"work/muse_bcgenvelope/results/centres_{prog}.csv", index=False)
print(prog, "profiles done centres", NC, "elapsed", round(time.time() - t0, 1), flush=True)
