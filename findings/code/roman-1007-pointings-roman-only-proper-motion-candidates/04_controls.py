import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
W = "work/muse_1007pmroman"
F = pd.read_csv(W + "/pm_all.csv")
P = pd.read_parquet(W + "/detections_fit.parquet")
U = P[(P.fit_use) & (P.cluster.isin(set(F.cluster.values))) & (P.group.isin(["EARLY", "LATE"]))].copy()
U["xm"] = U.Xc.values * 1000.0; U["ym"] = U.Yc.values * 1000.0
sig = pd.read_csv(W + "/sigma_model.csv")
edges = np.arange(14.0, 22.6, 0.5)
def binof(m): return int(np.clip(np.searchsorted(edges, m) - 1, 0, len(edges) - 2))
def mad(v):
    v = np.asarray(v, float); return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else 0.0
def fit_pm(x, y, lab, dt, sEbinE, sEbinN):
    # lab: 0 EARLY, 1 LATE
    xe, ye, xl, yl = x[lab == 0], y[lab == 0], x[lab == 1], y[lab == 1]
    if len(xe) == 0 or len(xl) == 0: return None
    pmE = (xl.mean() - xe.mean()) / dt; pmN = (yl.mean() - ye.mean()) / dt
    sE = np.sqrt(sEbinE ** 2 / len(xe) + sEbinE ** 2 / len(xl)) / dt
    sN = np.sqrt(sEbinN ** 2 / len(xe) + sEbinN ** 2 / len(xl)) / dt
    g = 0.0
    for xx, yy in ((xe, ye), (xl, yl)):
        g = max(g, mad(xx), mad(yy))
    S = float(np.hypot(pmE / sE, pmN / sN)); mu = float(np.hypot(pmE, pmN))
    return S, mu, g
def passes(Smu_g, iso, nE, nL):
    if Smu_g is None: return False
    S, mu, g = Smu_g
    return bool(iso and nE >= 2 and nL >= 2 and S >= 6.0 and mu >= 250.0 and g <= 60.0)
data = {}
for cl, gg in U.groupby("cluster", sort=False):
    g2 = gg.sort_values("mjd", kind="stable")
    data[int(cl)] = (g2.xm.values.copy(), g2.ym.values.copy(),
                     (g2.group.values == "LATE").astype(int),
                     g2.mjd.values.copy())
fmap = {int(r.cluster): r for r in F.itertuples()}
print("clusters with E/L dets %d" % len(data), flush=True)
# ---- epoch shuffles ----
counts = []
for perm in range(20):
    rng = np.random.default_rng(20261213 + perm)
    c = 0
    for cl in sorted(data.keys()):
        r = fmap[cl]
        if not (r.iso and r.nE >= 2 and r.nL >= 2): continue
        x, y, lab, _t = data[cl]
        lab2 = rng.permutation(lab)
        b = binof(r.mag_med)
        c += passes(fit_pm(x, y, lab2, r.dt_yr, sig.sigE.values[b], sig.sigN.values[b]), True, int((lab2 == 0).sum()), int((lab2 == 1).sum()))
    counts.append(c); print("shuffle %d headline passers %d" % (perm, c), flush=True)
real_head = int(((F.S >= 6) & (F.mu >= 250) & (F.group_mad_max <= 60) & (F.iso) & (F.nE >= 2) & (F.nL >= 2)).sum())
print("real headline %d shuffle mean %.1f range %s" % (real_head, np.mean(counts), (min(counts), max(counts))), flush=True)
# ---- injections ----
parents = F[(F.S < 2) & (F.iso) & (F.nE >= 2) & (F.nL >= 2)].cluster.values.astype(int)
print("static parents %d" % len(parents), flush=True)
inj_rows = []
rng = np.random.default_rng(20261213)
for mu_inj in (150.0, 300.0, 600.0, 1200.0, 2400.0):
    npass = 0
    for trial in range(300):
        cl = int(parents[rng.integers(len(parents))]); r = fmap[cl]
        x, y, lab, tt = data[cl]
        ang = rng.uniform(0, 2 * np.pi)
        dt_yr_t = (tt - r.tE) / 365.25
        xi = x + mu_inj * np.cos(ang) * dt_yr_t; yi = y + mu_inj * np.sin(ang) * dt_yr_t
        b = binof(r.mag_med)
        ok = passes(fit_pm(xi, yi, lab, r.dt_yr, sig.sigE.values[b], sig.sigN.values[b]), True, int(r.nE), int(r.nL))
        npass += int(ok)
        inj_rows.append(dict(mu_inj=mu_inj, parent=cl, passed=bool(ok)))
    print("inj mu %g pass %d/300" % (mu_inj, npass), flush=True)
pd.DataFrame(inj_rows).to_csv(W + "/injections.csv", index=False)
with open(W + "/04_summary.txt", "w") as f:
    f.write("real headline %d\nshuffle20 %s mean %.2f\n" % (real_head, counts, float(np.mean(counts))))
    ii = pd.DataFrame(inj_rows)
    for m_, gg in ii.groupby("mu_inj"):
        f.write("inj %g %d/%d\n" % (m_, int(gg.passed.sum()), len(gg)))
print("CONTROLS DONE", flush=True)
