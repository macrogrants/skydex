"""Term-by-term ablation, sign-flip and drift checks on the quasar X-ray/UV law.

usage: python3 ablation_checks.py --code-dir <copy of the finding's code folder with the data/ it built> [--out results.json]
Input order: fetch_inputs.sh, then the finding's fetch_catalogs.py, build_and_benchmark.py
"""
import argparse, json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser(); ap.add_argument("--code-dir", type=Path, required=True); ap.add_argument("--out", type=Path); a = ap.parse_args()
sys.path.insert(0, str(a.code_dir.resolve())); import reproduce as Q
from sklearn.model_selection import StratifiedKFold
tr, cl, cb, ef, t20, *_ = Q.load_all_datasets(); req = ["y_ratio", "z_clean", "logLUV_c", "x_L", "v_CIV", "w_CIV", "w_CIII", "beta_wind"]
S = {"XMM": tr, "ChL20": cl, "ChB21": cb, "eFEDS": ef, "T20": t20}; S = {k: d.dropna(subset=req).reset_index(drop=True) for k, d in S.items()}
X = {k: Q.prep_arrays(d) for k, d in S.items()}; Y = {k: d.y_ratio.values.astype(float) for k, d in S.items()}; HO = ["ChL20", "ChB21", "eFEDS", "T20"]; rng = np.random.default_rng(5); OUT = {"N": {k: len(d) for k, d in S.items()}}
rm = lambda r: float(np.sqrt(np.mean(r ** 2))); E = lambda X: X["w4"] - .5 * X["w3"]; T = np.tanh
q = {k: np.percentile(X["XMM"][k], [2, 98]) for k in ("w4", "w3", "v", "bw", "xL")}; c = lambda X, k: np.clip(X[k], *q[k])
M = {  # name: (function, start, k)
 "law M7": (Q.fn_M7, [-3.34, .7, 31.14, -.39]),
 "constant slope + tanh": (lambda p, X: p[0] + p[1] * X["xL"] + T(E(X) + p[2]), [-3.3, -.4, -.39]),
 "constant slope + linear FWHM + tanh": (lambda p, X: p[0] + p[1] * X["xL"] + p[3] * X["v"] + T(E(X) + p[2]), [-3.3, -.4, -.39, 0.]),
 "constant slope + linear EW ratio": (lambda p, X: p[0] + p[1] * X["xL"] + p[2] * E(X), [-3.3, -.4, .3]),
 "FWHM-dependent slope + linear EW ratio": (lambda p, X: p[0] - p[1] * (X["L"] - p[2]) / X["V"] + p[3] * E(X), [-3.34, .7, 31.14, .3]),
 "FWHM-dependent slope only": (lambda p, X: p[0] - p[1] * (X["L"] - p[2]) / X["V"], [-3.9, .7, 31.]),
 "5-feature OLS": (Q.fn_ols5, Q.MODELS["Fair_OLS_5feat"][1]),
 "5-feature OLS, inputs clipped to XMM 2-98%": (lambda p, X: p[0] + p[1] * c(X, "xL") + p[2] * c(X, "w4") + p[3] * c(X, "bw") + p[4] * c(X, "v") + p[5] * c(X, "w3"), Q.MODELS["Fair_OLS_5feat"][1]),
 "OLS L, EW(CIV), EW(CIII]) clipped": (lambda p, X: p[0] + p[1] * X["xL"] + p[2] * c(X, "w4") + p[3] * c(X, "w3"), [-3.5, -.4, .3, -.2]),
 "Lusso+20 linear": (Q.fn_lusso20, [-3.82, -.43])}
PF = {n: Q.fit_model(f, p, X["XMM"], Y["XMM"]) for n, (f, p) in M.items()}; sk = StratifiedKFold(5, shuffle=True, random_state=42); zb = pd.qcut(S["XMM"].z_clean, 10, labels=False, duplicates="drop"); sub = lambda X, i: {k: v[i] for k, v in X.items()}
print("[1] ablation, trained on XMM only"); R = {}; OUT["ablation"] = {}
for n, (f, p) in M.items():
    o = np.zeros(len(Y["XMM"]))
    for t, v in sk.split(o, zb): o[v] = f(Q.fit_model(f, p, sub(X["XMM"], t), Y["XMM"][t]), sub(X["XMM"], v))
    R[n] = {"XMM": Y["XMM"] - o, **{h: Y[h] - f(PF[n], X[h]) for h in HO}}; po = np.concatenate([R[n][h] for h in HO])
    bic = len(o) * np.log(np.mean((Y["XMM"] - f(PF[n], X["XMM"])) ** 2)) + (len(p) + 1) * np.log(len(o)); OUT["ablation"][n] = dict(k=len(p), bic=float(bic), oof=rm(R[n]["XMM"]), pooled=rm(po), pooled_offset_free=rm(np.concatenate([R[n][h] - R[n][h].mean() for h in HO])), **{h: rm(R[n][h]) for h in HO})
for n, d in OUT["ablation"].items(): d["dbic"] = d["bic"] - OUT["ablation"]["law M7"]["bic"]; print(f"  {n:44s} k={d['k']} dBIC {d['dbic']:+7.1f} OOF {d['oof']:.4f} | " + " ".join(f"{h} {d[h]:.4f}" for h in HO) + f" | pooled {d['pooled']:.4f} offset-free {d['pooled_offset_free']:.4f}")
def bd(a1, a2, n=4000): i = rng.integers(0, len(a1), (n, len(a1))); d = np.sqrt((a1[i] ** 2).mean(1)) - np.sqrt((a2[i] ** 2).mean(1)); return [rm(a1) - rm(a2), *map(float, np.percentile(d, [2.5, 97.5]))]
print("  law minus ablation, pooled holdouts [95%]"); OUT["paired"] = {}
for n in list(M)[1:]: d = bd(*(np.concatenate([R[m][h] for h in HO]) for m in ("law M7", n))); OUT["paired"][n] = d; print(f"    vs {n:44s} {d[0]:+.4f} [{d[1]:+.4f},{d[2]:+.4f}]")
d = bd(*(np.concatenate([R[m][h] - R[m][h].mean() for h in HO]) for m in ("law M7", "constant slope + tanh"))); OUT["paired_offset_free"] = d; print(f"  same, one constant removed per holdout, vs constant slope + tanh: {d[0]:+.4f} [{d[1]:+.4f},{d[2]:+.4f}]")

print("\n[2] sign flip: y = a + b L + g v + d (L-31.14) v + e tanh-term, free fit in each dataset (v = log FWHM/c)"); OUT["flip"] = {}
for k in S:
    x = X[k]; u = x["L"] - 31.14; A = np.c_[np.ones(len(u)), u, x["v"] - x["v"].mean(), u * (x["v"] - x["v"].mean()), T(E(x) - .3885)]; w = np.array([np.linalg.lstsq(A[i], Y[k][i], rcond=None)[0] for i in rng.integers(0, len(u), (3000, len(u)))])
    lo, hi = np.percentile(x["L"], [16, 84]) - 31.14; g = lambda at: [float(v) for v in np.percentile(w[:, 2] + w[:, 3] * at, [50, 2.5, 97.5])]; r = dict(L16=lo + 31.14, L84=hi + 31.14, frac_above=float(np.mean(u > 0)), slope_lo=g(lo), slope_hi=g(hi), interaction=[float(v) for v in np.percentile(w[:, 3], [50, 2.5, 97.5])], P_flip=float(np.mean((w[:, 2] + w[:, 3] * lo > 0) & (w[:, 2] + w[:, 3] * hi < 0)))); OUT["flip"][k] = r
    print(f"  {k:6s} N={len(u):4d} L16-84 {r['L16']:.2f}-{r['L84']:.2f} above L*: {r['frac_above']:.2f} | dy/dlogFWHM low L {r['slope_lo'][0]:+.2f} [{r['slope_lo'][1]:+.2f},{r['slope_lo'][2]:+.2f}] high L {r['slope_hi'][0]:+.2f} [{r['slope_hi'][1]:+.2f},{r['slope_hi'][2]:+.2f}] | interaction {r['interaction'][0]:+.2f} [{r['interaction'][1]:+.2f},{r['interaction'][2]:+.2f}] P(flip) {r['P_flip']:.2f}")

w = {k: ((OUT["flip"][k]["interaction"][2] - OUT["flip"][k]["interaction"][1]) / 3.92) ** -2 for k in HO}; mu = sum(w[k] * OUT["flip"][k]["interaction"][0] for k in HO) / sum(w.values()); OUT["flip"]["four holdouts combined"] = [mu, sum(w.values()) ** -.5]; print(f"  four holdouts combined (inverse variance): interaction {mu:+.2f} +/- {sum(w.values()) ** -.5:.2f}")
print("\n[3] drift: train XMM 1.5<=z<2.1, mean residual (dex) at z>=2.1 minus z<2.1 in each sample [95%]"); OUT["drift"] = {}
m = S["XMM"].z_clean.between(1.5, 2.1, inclusive="left").values
for n in ("Lusso+20 linear", "5-feature OLS", "constant slope + tanh", "law M7"):
    f, p = M[n]; pf = Q.fit_model(f, p, sub(X["XMM"], m), Y["XMM"][m]); OUT["drift"][n] = {}
    for k in S:
        r = Y[k] - f(pf, X[k]); z = S[k].z_clean.values; h, l = r[z >= 2.1], r[(z >= 1.5) & (z < 2.1)]; b = h[rng.integers(0, len(h), (4000, len(h)))].mean(1) - l[rng.integers(0, len(l), (4000, len(l)))].mean(1); OUT["drift"][n][k] = [len(h), len(l), float(h.mean()), float(h.std() / len(h) ** .5), float(h.mean() - l.mean()), *map(float, np.percentile(b, [2.5, 97.5]))]
    print(f"  {n:26s} " + " | ".join(f"{k} n={v[0]}/{v[1]} hi {v[2]:+.3f}±{v[3]:.3f} hi-lo {v[4]:+.3f} [{v[5]:+.3f},{v[6]:+.3f}]" for k, v in OUT["drift"][n].items()))
if a.out: a.out.write_text(json.dumps(OUT, indent=1))
