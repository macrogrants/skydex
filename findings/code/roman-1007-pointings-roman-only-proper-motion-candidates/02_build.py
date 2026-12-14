import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W = "work/muse_1007pmroman"
parts = []
for prog in (1087, 1007, 1043):
    d = pd.read_parquet("%s/det_%d.parquet" % (W, prog)); d["prog"] = np.int16(prog); parts.append(d)
    print(prog, len(d), "mjd %.2f..%.2f" % (d.mjd.min(), d.mjd.max()), "exposures", d.exp.nunique(), flush=True)
P = pd.concat(parts, ignore_index=True)
COSD = np.cos(np.radians(46.39))
P["X"] = (P.ra.values - 294.4) * COSD * 3600.0
P["Y"] = (P.dec.values - 46.39) * 3600.0
P["group"] = np.where(P.mjd.values < 61340.0, "EARLY", np.where(P.mjd.values >= 61358.0, "LATE", "MID"))
print(P.groupby(["prog", "group"]).size().to_string(), flush=True)
# --- clustering: 0.5 arcsec cells merged within 0.5 arcsec (centroids) ---
ix = np.floor(P.X.values / 0.5).astype(np.int64); iy = np.floor(P.Y.values / 0.5).astype(np.int64)
P["cell"] = (ix + 100000) * 1000000 + (iy + 100000)
cs = P.groupby("cell", sort=False).agg(cx=("X", "median"), cy=("Y", "median"), n=("X", "size")).reset_index()
pts = cs[["cx", "cy"]].values
pairs = cKDTree(pts).query_pairs(0.5, output_type="ndarray")
parent = np.arange(len(pts))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
for a, b in pairs:
    ra_, rb_ = find(int(a)), find(int(b))
    if ra_ != rb_: parent[rb_] = ra_
roots = np.array([find(i) for i in range(len(pts))])
_, inv = np.unique(roots, return_inverse=True)
cs["cl"] = inv
cellmap = dict(zip(cs.cell.values.tolist(), cs.cl.values.tolist()))
P["cluster"] = P.cell.map(cellmap).astype(np.int32)
print("cells %d clusters %d pairs %d" % (len(cs), cs.cl.nunique(), len(pairs)), flush=True)
# --- frame correction, two iterations ---
def cluster_median(df, xcol, ycol):
    g = df.groupby("cluster", sort=False).agg(mx=(xcol, "median"), my=(ycol, "median"),
                                              n=("cluster", "size"), mag=("mag", "median"))
    return g
P["Xc"] = P.X.values.copy(); P["Yc"] = P.Y.values.copy()
ref_mask = np.zeros(len(P), bool)
for it in range(2):
    g = cluster_median(P, "Xc", "Yc")
    ref_ids = set(g.loc[(g.n >= 6) & (g.mag <= 20.0)].index.values.tolist())
    isref = P.cluster.isin(ref_ids).values
    mx = P.cluster.map(g.mx).values; my = P.cluster.map(g.my).values
    rx = (P.Xc.values - mx) * 1000.0; ry = (P.Yc.values - my) * 1000.0  # mas
    tmp = pd.DataFrame(dict(exp=P.exp.values, det=P.det.values, prog=P.prog.values,
                            rx=rx, ry=ry, isref=isref))
    corr = {}
    for (e, dn), gg in tmp[tmp.isref].groupby(["exp", "det"], sort=False):
        if len(gg) >= 20:
            corr[(e, int(dn))] = (float(gg.rx.median()), float(gg.ry.median()), len(gg))
    expcorr = {}
    for e, gg in tmp[tmp.isref].groupby("exp", sort=False):
        if len(gg) >= 50:
            expcorr[e] = (float(gg.rx.median()), float(gg.ry.median()), len(gg))
    cx = np.zeros(len(P)); cy = np.zeros(len(P))
    for i, (e, dn) in enumerate(zip(P.exp.values, P.det.values)):
        c = corr.get((e, int(dn))) or expcorr.get(e)
        if c: cx[i], cy[i] = c[0], c[1]
    P["Xc"] = P.Xc.values - cx / 1000.0; P["Yc"] = P.Yc.values - cy / 1000.0
    print("iter %d ref clusters %d expdet corr %d exp corr %d median |corr| mas %.2f" %
          (it, len(ref_ids), len(corr), len(expcorr), float(np.median(np.hypot(cx, cy)))), flush=True)
ref_mask = P.cluster.isin(ref_ids).values
# corrected ra/dec
P["ra_c"] = 294.4 + P.Xc.values / (COSD * 3600.0)
P["dec_c"] = 46.39 + P.Yc.values / 3600.0
# --- exposure QC: MAD of corrected residuals for reference clusters ---
g = cluster_median(P, "Xc", "Yc")
mx = P.cluster.map(g.mx).values; my = P.cluster.map(g.my).values
rx = (P.Xc.values - mx) * 1000.0; ry = (P.Yc.values - my) * 1000.0
tmp = pd.DataFrame(dict(exp=P.exp.values, det=P.det.values, rx=rx, ry=ry, isref=ref_mask))
def mad(v):
    v = np.asarray(v); return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else np.nan
bad_exp = set(); expdet_ok = set()
for e, gg in tmp[tmp.isref].groupby("exp", sort=False):
    mx_, my_ = mad(gg.rx.values), mad(gg.ry.values)
    if not (np.isfinite(mx_) and np.isfinite(my_)) or mx_ > 40.0 or my_ > 40.0:
        bad_exp.add(e)
for (e, dn), gg in tmp[tmp.isref].groupby(["exp", "det"], sort=False):
    if len(gg) >= 20 and e not in bad_exp:
        expdet_ok.add((e, int(dn)))
P["fit_use"] = np.array([(e, int(dn)) in expdet_ok for e, dn in zip(P.exp.values, P.det.values)])
print("exposures total %d bad-MAD %d expdet kept %d fit_use dets %d/%d" %
      (P.exp.nunique(), len(bad_exp), len(expdet_ok), int(P.fit_use.sum()), len(P)), flush=True)
print(P[P.fit_use].groupby(["prog", "group"]).size().to_string(), flush=True)
P.to_parquet(W + "/detections_fit.parquet", index=False)
# cluster stats on fit-use detections
U = P[P.fit_use]
stats = U.groupby("cluster", sort=False).agg(
    ra_c=("ra_c", "median"), dec_c=("dec_c", "median"), mag_med=("mag", "median"),
    n=("cluster", "size"), n_exp=("exp", "nunique"),
    nE=("group", lambda s: int((s == "EARLY").sum())), nL=("group", lambda s: int((s == "LATE").sum())),
    nM=("group", lambda s: int((s == "MID").sum())),
    n1007=("prog", lambda s: int((s == 1007).sum()))).reset_index()
stats.to_parquet(W + "/clusters_fit.parquet", index=False)
elig = stats[(stats.nE >= 1) & (stats.nL >= 1) & (stats.n1007 >= 1) & (stats.n_exp >= 3) & (stats.n >= 4) & (stats.mag_med <= 21.0)]
print("clusters fit-use %d eligible %d" % (len(stats), len(elig)), flush=True)
with open(W + "/02_summary.txt", "w") as f:
    f.write("dets %d fit_use %d clusters %d eligible %d bad_exp %d expdet_kept %d\n" %
            (len(P), int(P.fit_use.sum()), len(stats), len(elig), len(bad_exp), len(expdet_ok)))
    f.write(P[P.fit_use].groupby(["prog", "group"]).size().to_string() + "\n")
print("BUILD DONE", flush=True)
