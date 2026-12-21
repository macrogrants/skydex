"""Asteroseismic radius law: transfer of the 5-parameter power law the finding left blank, and where the stellar grids lose.

usage: python3 transfer_checks.py --code-dir <copy of the finding's code folder with the data/ written by build_datasets.py> [--out results.json]
"""
import argparse, json, sys, warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LinearRegression
warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser(); ap.add_argument("--code-dir", type=Path, default=Path(__file__).resolve().parents[4] / "code" / "pysr-asteroseismic-scale-height-law"); ap.add_argument("--out", type=Path); a = ap.parse_args()
sys.path.insert(0, str(a.code_dir.resolve())); import physics_baselines as B, reproduce as Q
D = Q.load_all_datasets(); k, g3 = D["kepler"], D["apokasc3"]; OUT = {}; rng = np.random.default_rng(0)
rm = lambda r: float(np.sqrt(np.mean(np.asarray(r) ** 2))); mad = lambda r: float(1.4826 * np.median(np.abs(r - np.median(r)))); X = lambda d: B.build_features(d)[["x_n", "x_nu", "x_T", "x_Fe"]].values
def boot(x, y, n=4000): i = rng.integers(0, len(x), (n, len(x))); return [rm(x) - rm(y), *np.percentile(np.sqrt((x[i] ** 2).mean(1)) - np.sqrt((y[i] ** 2).mean(1)), [2.5, 97.5]).tolist()]
def models(t): y = t.y_sbcr.values; l = LinearRegression().fit(X(t), y); p1, p2 = Q.fit_scaleheight_1p(t, y), Q.fit_scaleheight_2p(t, y); return {"power law (5p)": lambda d: l.predict(X(d)), "law 1p": lambda d: Q.predict_scaleheight_1p(d, p1), "law 2p": lambda d: Q.predict_scaleheight_2p(d, p2)}
m = models(k); print("[1] constants fitted on Kepler, then frozen: RMSE (dex)")
for n, key, c in (("K2+GALAH", "k2", "y_sbcr"), ("TESS SCVZ", "tess", "y_sbcr"), ("eclipsing binaries", "eb", "y_eb"), ("M4", "m4", "y_m4")):
    d = D[key]; y = d[c].values; R = {"KB95": y, "Mosser+13": y - Q.baseline_mosser13(d) if hasattr(Q, "baseline_mosser13") else y - B.baseline_mosser13(d), "Guggenberger+16": y - B.baseline_guggenberger16(d), **{q: y - f(d) for q, f in m.items()}}
    o = OUT.setdefault("frozen", {})[n] = {"N": len(d), **{q: rm(r) for q, r in R.items()}, "2p - power law": boot(R["law 2p"], R["power law (5p)"]), "1p - power law": boot(R["law 1p"], R["power law (5p)"])}
    print(f"  {n:18s} N={len(d):3d} " + " ".join(f"{q} {o[q]:.4f}" for q in R) + "  | 2p-power " + "{:+.4f} [{:+.4f},{:+.4f}]".format(*o["2p - power law"]) + "  1p-power " + "{:+.4f} [{:+.4f},{:+.4f}]".format(*o["1p - power law"]))
d = g3[g3.fDNuMo.notna() & g3.fNumaxMo.notna() & g3.fDNuSH.notna()].reset_index(drop=True); y = d.y_sbcr.values
G = {"KB95": 0 * y, "Sharma+16 grid": -2 * np.log10(d.fDNuSH.values), "GARSTEC grid": -2 * np.log10(d.fDNuMo.values), "APOKASC-3 full": -2 * np.log10(d.fDNuMo.values) + np.log10(d.fNumaxMo.values) + np.log10(3090 / 3076) - 2 * np.log10(135.1 / 135.146), **{q: f(d) for q, f in m.items()}}
print(f"\n[2] APOKASC-3 giants, N={len(d)}: RMSE, robust scatter (1.4826 MAD), fraction with |residual|>0.05 dex"); nu = d.numax.values
for q, v in G.items(): r = y - v; h = nu >= 15; OUT.setdefault("apokasc3", {})[q] = o = dict(rmse=rm(r), mad=mad(r), outlier_fraction=float(np.mean(np.abs(r) > .05)), rmse_numax_ge15=rm(r[h]), mad_numax_ge15=mad(r[h]), rmse_numax_lt15=rm(r[~h]), rmse_RC=rm(r[(d.EvolSt == "RC").values]), rmse_RGB=rm(r[(d.EvolSt == "RGB").values])); print(f"  {q:16s} " + "  ".join(f"{s} {z:.4f}" for s, z in o.items()))
def bm(x, y, n=1500): i = rng.integers(0, len(x), (n, len(x))); f = lambda v: 1.4826 * np.median(np.abs(v - np.median(v, 1, keepdims=True)), 1); return [mad(x) - mad(y), *np.percentile(f(x[i]) - f(y[i]), [2.5, 97.5]).tolist()]
A = y - G["law 2p"]; C = y - G["APOKASC-3 full"]; OUT["law2_minus_apokasc3"] = dict(rmse=boot(A, C), rmse_numax_ge15=boot(A[nu >= 15], C[nu >= 15]), mad=bm(A, C), mad_numax_ge15=bm(A[nu >= 15], C[nu >= 15])); print("  law 2p minus APOKASC-3 full:", {q: np.round(v, 5).tolist() for q, v in OUT["law2_minus_apokasc3"].items()})
t, l = d[nu >= 15], d[nu < 15]; OUT["luminous"] = {q: rm(l.y_sbcr.values - f(l)) for q, f in models(t).items()}; print(f"\n[3] trained at nu_max>=15, tested on N={len(l)} below 15 microHz:", {q: round(v, 4) for q, v in OUT["luminous"].items()})
if a.out: a.out.write_text(json.dumps(OUT, indent=1))
