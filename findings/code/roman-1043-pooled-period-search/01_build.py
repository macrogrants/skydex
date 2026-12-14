import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Cluster F062/F158 detections (frozen cuts, RULES.md), build parent sample,
pooled-normalised matrices. Outputs in work/muse_1043deepvar/:
  exposures.csv, clusters.parquet (detections with sid), parent.csv, lcmeta.csv,
  matrices.npz (r, sig, z, t, filtcode, sid order), counts.json"""
import sys, json, warnings, glob
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

W = "work/muse_1043deepvar"
CAT = f"{W}/cache/catcompact"
BAD_PFLAG = (1 << 1) | (1 << 12)

def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return float(os.getloadavg()[0])

# exposures
metas = []
for f in sorted(glob.glob(f"{CAT}/*.meta.json")):
    metas.append(json.load(open(f)))
ex = pd.DataFrame(metas).sort_values("mjd_mid").reset_index(drop=True)
ex["col"] = np.arange(len(ex))
ex["date"] = pd.to_datetime(ex["mjd_mid"] * 86400e9 + 40587 * 86400e9, unit="ns").dt.strftime("%Y-%m-%d") if False else None
# date via MJD: use astropy-free conversion through pandas Timestamp (MJD epoch 1858-11-17)
ex["date"] = (pd.Timestamp("1858-11-17") + pd.to_timedelta(ex["mjd_mid"], unit="D")).dt.strftime("%Y-%m-%d")
ex.to_csv(f"{W}/exposures.csv", index=False)
print("exposures (exp,filt):", len(ex), ex.filt.value_counts().to_dict(), "dates", ex.date.nunique(), flush=True)
print(ex.groupby("date").size().to_string())

# load detections, apply frozen cuts, assign sid by sequential matching
ra0 = float(np.median(ex["mjd_mid"]))  # dummy to avoid lint
centers = []  # list of [x_arcsec, y_arcsec, n]
center_xy = np.empty((0, 2))
rows_all = []
counts = dict(rows_in=0, after_cuts=0)
DEC0 = 46.32; RA0 = 294.37
cosd = np.cos(np.radians(DEC0))

for r in ex.itertuples():
    f = f"{CAT}/{r.exp}_{r.filt}.parquet"
    d = pd.read_parquet(f, columns=["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err",
                                    "aper02_flux", "aper02_flux_err", "sharpness", "is_extended",
                                    "image_flags", "psf_flags", "label", "nn_distance", "det"])
    counts["rows_in"] += len(d)
    snr = d.psf_flux / d.psf_flux_err
    ok = (d.psf_flux > 0) & (snr >= 5) & d.sharpness.between(0.3, 1.3) & (~d.is_extended.fillna(False)) & ((d.image_flags.fillna(0) & 1) == 0) & ((d.psf_flags.fillna(0) & BAD_PFLAG) == 0)
    d = d[ok.values].copy(); counts["after_cuts"] += len(d)
    if len(d) == 0: continue
    x = ((d.ra_psf.values - RA0) * cosd * 3600.0); y = ((d.dec_psf.values - DEC0) * 3600.0)
    pts = np.column_stack([x, y])
    if len(center_xy):
        tree = cKDTree(center_xy)
        dist, idx = tree.query(pts, k=1)
    else:
        dist = np.full(len(d), np.inf); idx = np.full(len(d), -1)
    sid = np.where(dist <= 1.0, idx, -1)
    newmask = sid < 0
    if newmask.any():
        base = len(center_xy)
        center_xy = np.vstack([center_xy, pts[newmask]]) if len(center_xy) else pts[newmask].copy()
        sid[newmask] = base + np.arange(int(newmask.sum()))
        # rebuild tree for remaining? new points are >1" from old centres; duplicates within this exposure among themselves:
        # second pass for new-new pairs within 1 arcsec (same exposure, overlapping detectors)
        tree2 = cKDTree(center_xy)
        dd, ii = tree2.query(pts[newmask], k=1)
        # map new index -> canonical if another new point closer
        pos = np.where(newmask)[0]
        for j_local, j in enumerate(pos):
            c = ii[j_local]
            if c != sid[j] and dd[j_local] <= 1.0:
                sid[j] = c
    # update centres as running mean (recompute later as median anyway for parent)
    d["sid"] = sid.astype(np.int64); d["col"] = r.col; d["exp"] = r.exp; d["filt"] = r.filt
    d["mjd_mid"] = r.mjd_mid; d["date"] = r.date
    rows_all.append(d[["sid", "col", "exp", "filt", "det", "mjd_mid", "date", "ra_psf", "dec_psf", "x_psf", "y_psf",
                       "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "sharpness", "nn_distance"]])
    # refresh centres to medians of assigned (cheap: mean of this batch merged)
    # (centres need not be perfect: 1 arcsec radius vs ~0.05 arcsec astrometric scatter)
    if len(center_xy):
        # update with batch means
        s = pd.DataFrame({"sid": sid, "x": x, "y": y}).groupby("sid").mean()
        center_xy[s.index.values] = 0.5 * center_xy[s.index.values] + 0.5 * s.values if False else s.values if len(s) == len(center_xy) else center_xy[s.index.values]  # placeholder replaced below
    # NOTE centre update done properly next iteration via stored batch means:
    # simplest correct approach: keep centre as mean of all points seen so far using sums
    # (implemented by recomputing from rows_all every 20 exposures is too slow; instead maintain sums)
    # -> maintenance:
    if not hasattr(load1, "_sums"):
        pass
    # maintain sums dict in arrays resized as needed
    # (do it here with module-level arrays)
    # -- sums maintenance --
    # grow
    need = int(sid.max()) + 1 if len(sid) else 0
    if need > globals().get("_sumx", np.empty(0)).size:
        _g = need - globals().get("_sumx", np.empty(0)).size + 1000
        globals()["_sumx"] = np.concatenate([globals().get("_sumx", np.empty(0)), np.zeros(_g)])
        globals()["_sumy"] = np.concatenate([globals().get("_sumy", np.empty(0)), np.zeros(_g)])
        globals()["_cntn"] = np.concatenate([globals().get("_cntn", np.empty(0, dtype=int)), np.zeros(_g, dtype=int)])
    np.add.at(globals()["_sumx"], sid, x); np.add.at(globals()["_sumy"], sid, y); np.add.at(globals()["_cntn"], sid, 1)
    cnt = globals()["_cntn"][:len(center_xy)]
    center_xy = np.column_stack([globals()["_sumx"][:len(center_xy)] / np.maximum(cnt, 1),
                                 globals()["_sumy"][:len(center_xy)] / np.maximum(cnt, 1)])
    if r.col % 20 == 0: print("col", r.col, "centres", len(center_xy), "load", load1(), flush=True)

det = pd.concat(rows_all, ignore_index=True)
print("detections kept", len(det), "clusters", det.sid.nunique(), counts, flush=True)
# one row per (sid, col): keep highest psf S/N
det["snr"] = det.psf_flux / det.psf_flux_err
det = det.sort_values("snr", ascending=False).drop_duplicates(["sid", "col"], keep="first").sort_values(["sid", "col"])
dup = int(counts["after_cuts"]) # not meaningful; recompute duplicates dropped:
print("after sid+col dedupe", len(det))
det.to_parquet(f"{W}/clusters.parquet", index=False)

# parent selection P1-P3
g = det.groupby("sid")
summ = pd.DataFrame({
    "ra": g.ra_psf.median(), "dec": g.dec_psf.median(),
    "n": g.size(), "n_dates": g.date.nunique(),
    "nn_med": g.nn_distance.median(),
})
nf = det.groupby(["sid", "filt"]).size().unstack(fill_value=0)
summ["n_f062"] = nf.get("f062", 0); summ["n_f158"] = nf.get("f158", 0)
medf = det.groupby(["sid", "filt"]).psf_flux.median().unstack()
summ["med_f062"] = medf.get("f062", np.nan); summ["med_f158"] = medf.get("f158", np.nan)
summ["mag_f062"] = 31.4 - 2.5 * np.log10(summ.med_f062)
summ["mag_f158"] = 31.4 - 2.5 * np.log10(summ.med_f158)
parent = summ[(summ.n_f062 >= 8) & (summ.n_f158 >= 8) & (summ.n_dates >= 8) & (summ.med_f062 > 0) & (summ.med_f158 > 0)].copy()
print("parent", len(parent), flush=True)
parent.to_csv(f"{W}/parent.csv")

# matrices over cols (exposures), rows = parent sids sorted
sids = np.sort(parent.index.values)
sid_to_row = {s: i for i, s in enumerate(sids)}
sub = det[det.sid.isin(sids)].copy()
sub["row"] = sub.sid.map(sid_to_row)
ncol = len(ex)
F = np.full((len(sids), ncol), np.nan, dtype=np.float64)
FE = np.full_like(F, np.nan); FA = np.full_like(F, np.nan); FAE = np.full_like(F, np.nan)
F[sub.row.values, sub.col.values] = sub.psf_flux.values
FE[sub.row.values, sub.col.values] = sub.psf_flux_err.values
FA[sub.row.values, sub.col.values] = sub.aper02_flux.values
FAE[sub.row.values, sub.col.values] = sub.aper02_flux_err.values
np.savez_compressed(f"{W}/matrices_raw.npz", F=F, FE=FE, FA=FA, FAE=FAE, sids=sids,
                    t=ex.mjd_mid.values, filt=ex.filt.values, date=ex.date.values, exp=ex.exp.values)
json.dump(dict(counts={k: int(v) for k, v in counts.items()}, n_det=len(det), n_clusters=int(det.sid.nunique()),
               n_parent=int(len(parent)), ncols=int(ncol)), open(f"{W}/counts_build.json", "w"), indent=1)
print("saved matrices", F.shape, "finite frac", np.isfinite(F).mean())
