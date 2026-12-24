"""Phase-correct single-epoch UHS J/H/K to mean light using each star's WISE sinusoid at its best period (census_periods2).
y = -2.5log flux. X_obs - <W1> = c + a_X * [w1 model at (t_X, phase lag)]; amplitude ratio and lag are fitted on the
population (robust), and shuffling the dates between stars is the null. Output results/uhs_phase.csv"""
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]; R = B / "results"; T0 = 57800.; JIT = .12; rng = np.random.default_rng(3)
f = B / "cache/deblend/wise_merged.csv.gz"
if not f.exists():   # rebuild the merged unTimely+NEOWISE series exactly as census_periods2.py does
    src = (B / "scripts/census_periods2.py").read_text(encoding="utf-8"); g = {"__file__": str(B / "scripts/census_periods2.py")}; exec(src[:src.index("Pg = {}")], g); g["W"].to_csv(f, index=False)
W = pd.read_csv(f); E = pd.read_csv(R / "uhs_colors.csv").set_index("cid"); U = pd.read_csv(B / "cache/deblend/uhs.csv", skipinitialspace=True)
import sys
V3 = "v3" in sys.argv   # v3: use census_periods3 (periods that already include JHK, so the shuffled-phase null is no longer independent)
if V3: q = pd.read_csv(R / "census_periods3.csv").set_index("cid"); E["P_all"], E["sec_all"] = q.P3, q.sec3
ep = pd.read_csv(B / "cache/deblend/uhs_epochs.csv").set_index("frameSetID")
from scipy.spatial import cKDTree
xyz = lambda a, d: np.c_[np.cos(np.radians(d)) * np.cos(np.radians(a)), np.cos(np.radians(d)) * np.sin(np.radians(a)), np.sin(np.radians(d))]
# frame set of the counterpart: nearest source to census position with the stored K (or H/J) magnitude
u = U.mask(U < -1e6); T = cKDTree(xyz(u.ra, u.dec)); fs = {}
for c, r in E[E.usep.notna()].iterrows():
    i = np.array(T.query_ball_point(xyz(r.ra, r.dec)[0], 2.05 / 206265.)); m = u.iloc[i]; mm = m.kAperMag3.fillna(m.hAperMag3 - .15).fillna(m.jAperMag3 - .8); fs[c] = m.frameSetID[mm.idxmin()]
E["fs"] = pd.Series(fs); E = E.join(ep.rename(columns={b: "t" + b for b in "JHK"}), on="fs")
A = {}
for c, x in W[W.band == "w1"].groupby("cid"):
    p = E.P_all.get(c)
    if not np.isfinite(p) or len(x) < 8: continue
    a = 2 * np.pi * (x.mjd.to_numpy() - T0) / p; M = np.c_[np.ones(len(a)), np.cos(a), np.sin(a)]; w = 1 / np.hypot(x.e, JIT); s, *_ = np.linalg.lstsq(M * w.to_numpy()[:, None], x.y.to_numpy() * w.to_numpy(), rcond=None); A[c] = (*s, np.std(x.y - M @ s))
E = E.join(pd.DataFrame(A, index=["y0", "ac", "as_", "res"]).T); E["W1m"] = 22.5 - 1.0857 * E.y0
F = E[(E.kind == "halo") & (E.mw_star.astype(str).str.lower() != "true") & (E.scan_r2 < .5) & E.ac.notna()]
from numpy.linalg import lstsq
mad = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
def design(d, t):
    a = 2 * np.pi * (t - T0) / d.P_all; c, s = np.cos(a), np.sin(a); return -1.0857 * (d.ac * c + d.as_ * s), -1.0857 * (d.as_ * c - d.ac * s)   # in phase, quadrature (mag)
def fit(d, b, t, W1W2=True):
    i, q = design(d, t); y = d[b] - d.W1m; M = np.c_[np.ones(len(d)), i, q, d.w1 - d.w2]; k = np.ones(len(d), bool)
    for _ in range(6): p = lstsq(M[k], y[k], rcond=None)[0]; r = y - M @ p; k = (abs(r - np.median(r)) < 3 * mad(r)).to_numpy()
    return p, mad(r)
print("band n | amplitude ratio, lag(deg) | residual scatter with phase term, null (dates shuffled) mean+-sd")
co = {}
for lab, g in (("secure", F[F.sec_all >= 9]), ("insecure", F[F.sec_all < 9])):
    for b in "JHK":
        d = g[g[b].notna() & g["t" + b].notna() & (g.pStar.notna())]; p, sc = fit(d, b, d["t" + b]); nul = []
        for _ in range(200):
            j = rng.permutation(len(d)); e = d.copy(); 
            ph = rng.uniform(0, 1, len(d)) * d.P_all; pn, sn = fit(e, b, e["t" + b] + ph); nul.append((np.hypot(pn[1], pn[2]), sn))
        nul = np.array(nul); print(f"{lab:9s}{b} {len(d):4d} | ratio {np.hypot(p[1], p[2]):.2f} lag {np.degrees(np.arctan2(p[2], p[1])):+.0f} | {sc:.3f} vs null {nul[:,1].mean():.3f}+-{nul[:,1].std():.3f}; null ratio {nul[:,0].mean():.2f}, max {nul[:,0].max():.2f}")
        if lab == "secure": co[b] = p
for b in "JHK":
    i, q = design(E, E["t" + b]); E[b + "m"] = E[b] - co[b][1] * i - co[b][2] * q
E.to_csv(R / ("uhs_phase3.csv" if V3 else "uhs_phase.csv"))
