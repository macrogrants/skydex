import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W = "work/muse_1007pmroman"
P = pd.read_parquet(W + "/detections_fit.parquet")
U = P[P.fit_use].copy()
st = pd.read_parquet(W + "/clusters_fit.parquet")
elig = st[(st.nE >= 1) & (st.nL >= 1) & (st.n1007 >= 1) & (st.n_exp >= 3) & (st.n >= 4) & (st.mag_med <= 21.0)].copy()
print("eligible pre-iso", len(elig), flush=True)
COSD = np.cos(np.radians(46.39))
exy = np.c_[elig.ra_c.values * COSD * 3600, elig.dec_c.values * 3600]
dd, _ = cKDTree(exy).query(exy, k=2, workers=1)
elig["nn_as"] = dd[:, 1]
elig["iso"] = elig.nn_as.values >= 2.0
U = U[U.cluster.isin(set(elig.cluster.values))]
U["xm"] = U.Xc.values * 1000.0; U["ym"] = U.Yc.values * 1000.0
magmap = dict(zip(elig.cluster.values, elig.mag_med.values))
# sigma model: residuals about own-group mean, groups n>=2, 0.5-mag bins
edges = np.arange(14.0, 22.6, 0.5)
res_e = {i: [] for i in range(len(edges) - 1)}; res_n = {i: [] for i in range(len(edges) - 1)}
all_e = []; all_n = []
def binof(m):
    return int(np.clip(np.searchsorted(edges, m) - 1, 0, len(edges) - 2))
for cl, gg in U.groupby("cluster", sort=False):
    b = binof(magmap.get(cl, 20.0))
    for _, h in gg.groupby("group", sort=False):
        if len(h) >= 2:
            rx = h.xm.values - h.xm.values.mean(); ry = h.ym.values - h.ym.values.mean()
            res_e[b].extend(rx.tolist()); res_n[b].extend(ry.tolist()); all_e.extend(rx.tolist()); all_n.extend(ry.tolist())
def mad(v):
    v = np.asarray(v, float); return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else np.nan
gE, gN = mad(all_e), mad(all_n)
sig_rows = []
sigE = np.full(len(edges) - 1, gE); sigN = np.full(len(edges) - 1, gN)
for i in range(len(edges) - 1):
    if len(res_e[i]) >= 200: sigE[i] = mad(res_e[i])
    if len(res_n[i]) >= 200: sigN[i] = mad(res_n[i])
    sig_rows.append(dict(bin_lo=edges[i], bin_hi=edges[i + 1], n_e=len(res_e[i]), n_n=len(res_n[i]),
                         sigE=float(np.clip(sigE[i], 2.0, 60.0)), sigN=float(np.clip(sigN[i], 2.0, 60.0))))
sigE = np.clip(sigE, 2.0, 60.0); sigN = np.clip(sigN, 2.0, 60.0)
pd.DataFrame(sig_rows).to_csv(W + "/sigma_model.csv", index=False)
print("global sigma mas E %.2f N %.2f" % (gE, gN), flush=True)
# within-1007 diagnostic: residuals about per-cluster 1007 mean (all 1007 dets)
r1007 = []
U7 = U[U.prog == 1007]
for cl, gg in U7.groupby("cluster", sort=False):
    if len(gg) >= 2:
        r1007.extend((gg.xm.values - gg.xm.values.mean()).tolist()); r1007.extend((gg.ym.values - gg.ym.values.mean()).tolist())
diag1007 = mad(r1007) if r1007 else np.nan
print("within-1007 repeat scatter (diagnostic, pooled axes) %.2f mas n=%d" % (diag1007, len(r1007)), flush=True)
# per-cluster fit
rows = []
gmap = {int(r.cluster): r for r in elig.itertuples()}
for cl, gg in U.groupby("cluster", sort=False):
    if cl not in gmap: continue
    info = gmap[cl]; b = binof(info.mag_med)
    out = dict(cluster=int(cl), ra_c=info.ra_c, dec_c=info.dec_c, mag_med=info.mag_med,
               nn_as=info.nn_as, iso=bool(info.iso), n=int(len(gg)), n_exp=int(info.n_exp), n1007=int(info.n1007))
    means = {}
    gmax = 0.0
    for lab in ("EARLY", "LATE", "MID"):
        h = gg[gg.group == lab]
        out["n" + lab[0]] = int(len(h))
        if len(h):
            means[lab] = (float(h.xm.mean()), float(h.ym.mean()), float(h.mjd.mean()), float(h.mag.median()))
            if len(h) >= 2:
                gmax = max(gmax, mad(h.xm.values), mad(h.ym.values))
        else:
            means[lab] = None
    out["group_mad_max"] = float(gmax)
    if means["EARLY"] is None or means["LATE"] is None:
        rows.append(out); continue
    dt = (means["LATE"][2] - means["EARLY"][2]) / 365.25
    pmE = (means["LATE"][0] - means["EARLY"][0]) / dt; pmN = (means["LATE"][1] - means["EARLY"][1]) / dt
    sE = np.sqrt(sigE[b] ** 2 / out["nE"] + sigE[b] ** 2 / out["nL"]) / dt
    sN = np.sqrt(sigN[b] ** 2 / out["nE"] + sigN[b] ** 2 / out["nL"]) / dt
    out.update(dt_yr=dt, pmE=pmE, pmN=pmN, s_pmE=float(sE), s_pmN=float(sN),
               S=float(np.hypot(pmE / sE, pmN / sN)), mu=float(np.hypot(pmE, pmN)),
               tE=means["EARLY"][2], tL=means["LATE"][2],
               dmag=float(abs(means["LATE"][3] - means["EARLY"][3])))
    if means["MID"] is not None:
        dtm = (means["MID"][2] - means["EARLY"][2]) / 365.25
        px = means["EARLY"][0] + pmE * dtm; py = means["EARLY"][1] + pmN * dtm
        zx = (means["MID"][0] - px) / np.sqrt(sigE[b] ** 2 / out["nM"] + sigE[b] ** 2 / out["nE"] + (dtm * sE) ** 2)
        zy = (means["MID"][1] - py) / np.sqrt(sigN[b] ** 2 / out["nM"] + sigN[b] ** 2 / out["nE"] + (dtm * sN) ** 2)
        out["mid_zmax"] = float(max(abs(zx), abs(zy))); out["nMID"] = out["nM"]
    else:
        out["mid_zmax"] = np.nan; out["nMID"] = 0
    rows.append(out)
F = pd.DataFrame(rows)
def gate(df, require_headline=False):
    m = (df.S >= 6.0) & (df.mu >= 250.0) & (df.group_mad_max <= 60.0)
    if require_headline:
        m = m & (df.iso) & (df.nE >= 2) & (df.nL >= 2)
    return df[m.fillna(False)]
pas = gate(F, False); head = gate(F, True)
F.to_csv(W + "/pm_all.csv", index=False); pas.to_csv(W + "/passers.csv", index=False); head.to_csv(W + "/headline_passers.csv", index=False)
summ = []
summ.append("eligible fitted %d passers(S/mu/gmad) %d headline(+iso,n>=2) %d" % (len(F), len(pas), len(head)))
summ.append("global sigma E %.3f N %.3f mas; within-1007 pooled %.3f mas" % (gE, gN, diag1007))
summ.append("dt_yr median %.4f range %.4f..%.4f" % (F.dt_yr.median(), F.dt_yr.min(), F.dt_yr.max()))
summ.append("headline mu range " + str((float(head.mu.min()), float(head.mu.max())) if len(head) else None))
summ.append(str(pd.DataFrame(sig_rows).to_string(index=False)))
open(W + "/03_summary.txt", "w").write("\n".join(summ) + "\n")
print("\n".join(summ), flush=True)
print("PMFIT DONE", flush=True)
