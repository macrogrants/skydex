"""Checks on the universal gravitational equilibrium law using sigma predicted from (L, R_e), so R_e is not on both sides.

usage: python3 same_input_checks.py --data-dir <folder written by the finding's fetch_data.py> [--out results.json]
"""
import argparse, json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from scipy.stats import pearsonr, spearmanr
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "code" / "pysr-universal-gravitational-equilibrium-law"))
from fetch_data import LOG10_K0_OVER_2PIG as K
ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", type=Path, required=True); ap.add_argument("--out", type=Path); a = ap.parse_args(); D = a.data_dir; OUT = {}
n, z, mg = (pd.read_csv(D / f) for f in ("norris14.csv", "zaritsky06.csv", "fp_manga.csv"))
for d in (n, z): d["log_L"] = d.log_Ie + np.log10(2 * np.pi) + 2 * d.log_Re
rm = lambda r: float(np.sqrt(np.mean(np.asarray(r) ** 2))); CL = {"E/S0": n.Type == 1, "dE": n.Type == 2, "dSph": n.Type == 3, "GC/UCD/cE": n.Type.isin([5, 6, 7])}
def law(p, l, r, g=.5): i = l - np.log10(2 * np.pi) - 2 * r; return 2 + (p[0] + np.log10(1 + 10 ** (p[1] - i)) + i + r - K - 4) / (2 - (p[2] if len(p) > 2 else g))
M = {"law (2p)": (law, [.5, 1.5]), "L only (2p)": (lambda p, l, r: p[0] + p[1] * l, [0, .25]), "power law in L, R_e (3p)": (lambda p, l, r: p[0] + p[1] * l + p[2] * r, [0, .4, -.4]),
     "quadratic in L, R_e (6p)": (lambda p, l, r: p[0] + p[1] * l + p[2] * r + p[3] * l ** 2 + p[4] * r ** 2 + p[5] * l * r, [0, .4, -.4, 0, 0, 0])}
A = lambda d: (d.log_L.values, d.log_Re.values, d.log_sig.values); fit = lambda f, p0, d: least_squares(lambda p: f(p, *A(d)[:2]) - A(d)[2], p0).x

print("[1] 'sigma from L and R_e' residual of the finding, compared with 2/3 of its R_e residual")
u = np.log10(3.565); I0 = np.log10(31.48)
for lab, d in (("Norris+14", n), ("Zaritsky+06 galaxies", z[~z.is_Cluster]), ("Zaritsky+06 clusters", z[z.is_Cluster])):
    rR = d.log_Re - (K + 2 * d.log_sig - d.log_Ie - (u + .5 * (d.log_sig - 2) + np.log10(1 + 10 ** (I0 - d.log_Ie)))); rs = d.log_sig - law([u, I0], *A(d)[:2]); OUT.setdefault("identity", {})[lab] = [rm(rR), rm(rs), float(np.abs(rs + rR * 2 / 3).max())]
    print(f"  {lab:22s} RMSE(R_e) {rm(rR):.4f}  RMSE(sigma) {rm(rs):.4f}  ratio {rm(rs) / rm(rR):.4f}  largest |res_sigma + (2/3) res_Re| {np.abs(rs + rR * 2 / 3).max():.1e}")

print("\n[2] fits of sigma to (L, R_e) on Norris+14, N =", len(n)); fold = np.random.default_rng(1).integers(0, 5, len(n)); CV = {}
for k, (f, p0) in M.items():
    p = fit(f, p0, n); r = A(n)[2] - f(p, *A(n)[:2]); cv, lo = np.zeros(len(n)), np.zeros(len(n))
    for i in range(5): m = fold == i; cv[m] = A(n[m])[2] - f(fit(f, p0, n[~m]), *A(n[m])[:2])
    for m in CL.values(): lo[m] = A(n[m])[2] - f(fit(f, p0, n[~m]), *A(n[m])[:2])
    q = z[z.is_Cluster]; CV[k] = cv; OUT.setdefault("sigma_space", {})[k] = dict(bic=len(n) * np.log(np.mean(r ** 2)) + (len(p0) + 1) * np.log(len(n)), cv=rm(cv), leave_class_out=rm(lo), clusters=rm(A(q)[2] - f(p, *A(q)[:2])), cv_by_class={c: rm(cv[m]) for c, m in CL.items()}, loco_by_class={c: rm(lo[m]) for c, m in CL.items()})
    o = OUT["sigma_space"][k]; print(f"  {k:26s} BIC {o['bic']:8.1f}  5-fold {o['cv']:.4f}  leave-one-class-out {o['leave_class_out']:.4f}  galaxy clusters {o['clusters']:.3f}  " + " ".join(f"{c} {v:.3f}" for c, v in o["cv_by_class"].items()))
x, y = CV["law (2p)"], CV["quadratic in L, R_e (6p)"]; i = np.random.default_rng(0).integers(0, len(x), (4000, len(x))); d = np.sqrt((x[i] ** 2).mean(1)) - np.sqrt((y[i] ** 2).mean(1)); OUT["law_minus_quadratic_cv"] = [rm(x) - rm(y), *np.percentile(d, [2.5, 97.5]).tolist()]; print("  law minus quadratic, 5-fold RMSE:", np.round(OUT["law_minus_quadratic_cv"], 4))

print("\n[3] free sigma exponent (law fixes 0.5) and I0 (law 31.5 Lsun/pc^2), fitting R_e or sigma, 200 bootstraps")
for c, m in {"all": np.ones(len(n), bool), **CL, "all but GC/UCD/cE": ~CL["GC/UCD/cE"]}.items():
    d = n[m]; B = []
    for s in range(200):
        l, r, v = A(d.sample(len(d), replace=True, random_state=s)); i = l - np.log10(2 * np.pi) - 2 * r; bd = lambda h: ([-3, -3, -3], [3, 4, h])
        q1 = least_squares(lambda p: p[0] + p[2] * (v - 2) + np.log10(1 + 10 ** (p[1] - i)) - (K + 2 * v - i - r), [.5, 1.5, .5], bounds=bd(3)).x; B.append([q1[2], least_squares(lambda p: law(p, l, r) - v, [.5, 1.5, .5], bounds=bd(1.9)).x[2], q1[1]])
    B = np.array(B); q = np.percentile(B, [50, 2.5, 97.5], axis=0); OUT.setdefault("exponent", {})[c] = q.T.tolist(); print(f"  {c:18s} N={len(d):3d}  " + "  ".join(f"{t} {q[0, j]:+.2f} [{q[1, j]:+.2f},{q[2, j]:+.2f}]" for j, t in enumerate(("exponent (fit R_e)", "exponent (fit sigma)", "log I0"))))

g = mg[np.isfinite(mg.fDM_Re) & np.isfinite(mg.log_Ie) & (mg.fDM_Re >= 0)]; f = 31.48 / (31.48 + 10 ** g.log_Ie); s = spearmanr(f, g.fDM_Re)[0]; ok = g[np.isfinite(g.logMLdyn_JAM)]; ml = u + .5 * (ok.log_sig - 2) + np.log10(1 + 31.48 / 10 ** ok.log_Ie)
OUT["manga"] = dict(N=len(g), spearman=float(s), r2=float(1 - ((g.fDM_Re - f) ** 2).mean() / g.fDM_Re.var()), medians=[float(f.median()), float(g.fDM_Re.median())], ml_r=float(pearsonr(ml, ok.logMLdyn_JAM)[0]), sigma_r=float(pearsonr(ok.log_sig, ok.logMLdyn_JAM)[0])); print("\n[4] MaNGA", {k: np.round(v, 3).tolist() for k, v in OUT["manga"].items()})
OUT["two_pi_G_Sigma0"] = {s0: .983 * (s0 / 100) ** .5 for s0 in (10, 30, 100, 200, 300)}; print("[5] 2 pi G Sigma_0 in 1e-10 m/s^2 for reference sigma_0 =", {k: round(v, 2) for k, v in OUT["two_pi_G_Sigma0"].items()})
if a.out: a.out.write_text(json.dumps(OUT, indent=1))
