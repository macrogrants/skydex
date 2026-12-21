"""C5 supernova dust law: gain left after the published bias corrections, residual mass step, color range and knee width.

usage: python3 bias_and_step_checks.py --data-dir <folder of catalogs downloaded by the finding's reproduce_snia_dust_law.py> [--out results.json]
"""
import argparse, json, sys, warnings
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "code" / "pysr-snia-two-component-dust-law"))
import reproduce_snia_dust_law as M
ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", type=Path, required=True); ap.add_argument("--out", type=Path); a = ap.parse_args(); OUT = {}
D = M.load_datasets({k: str(a.data_dir / k) for k in M.URLS}); des, pp, ztf, ztf3 = (D[k] for k in ("des_pure", "pp_nondes", "ztf_vl", "ztf_s3_vl"))
E = lambda c: .5 * (c + np.sqrt(c ** 2 + M.S_DUST ** 2))
F = {"Tripp (3p)": (M.f_B0, [-19.2, .14, 3.]), "mass step (4p)": (M.f_B1, [-19.2, .14, 3., -.05]), "BS21 (5p)": (M.f_B4, [-19.2, .14, 3.1, 3., -.05]),
     "curvature + step (5p)": (lambda t, x, c, m, d=1.: t[0] - t[1] * x + t[2] * c + t[3] * E(c) + t[4] * (m > 0), [-19.2, .14, 1.9, 1.4, -.05]),
     "C5 (5p)": (M.f_C5, [-19.2, .14, 1.9, 1.4, .9]), "C5 + step (6p)": (lambda t, x, c, m, d=1.: M.f_C5(t[:5], x, c, m) + t[5] * (m > 0), [-19.2, .14, 1.9, 1.4, .9, 0.])}
def run(lab, d):
    d = d[np.isfinite(d.y_raw)]; r = {k: M.fit_mle(d, f, p) for k, (f, p) in F.items()}; b = r["Tripp (3p)"]["bic"]; o = {k: float(v["bic"] - b) for k, v in r.items()}; o["N"] = len(d); o["step added to C5 (mag)"] = float(r["C5 + step (6p)"]["theta"][5]); OUT.setdefault("dbic_vs_tripp", {})[lab] = o
    print(f"  {lab:30s} N={len(d):4d}  " + "  ".join(f"{k} {o[k]:+.1f}" for k in list(F)[1:]) + f"  step on top of C5 {o['step added to C5 (mag)']:+.3f}")
def sub(d, col): d = d.copy(); d["y_raw"] = d.y_raw - d[col]; return d
print("[1] BIC relative to Tripp, before and after subtracting the released bias corrections")
for lab, d in (("DES raw", des), ("DES bias-corrected", sub(des, "biasCor_mu")), ("Pantheon+ raw", pp), ("Pantheon+ bias-corrected", sub(pp, "biasCor_m_b")), ("ZTF SALT2 all colors", ztf), ("ZTF SALT2 c<=0.3", ztf[ztf.c <= .3]), ("ZTF SALT3 all colors", ztf3), ("ZTF SALT3 c<=0.3", ztf3[ztf3.c <= .3]), ("DES z<0.35", des[des.zHD <= .35]), ("DES 0.35-0.55", des[des.zHD.between(.35, .55, inclusive="right")]), ("DES z>0.55", des[des.zHD > .55])): run(lab, d)
print("\n[2] sign check: regression coefficient of (released distance - m_B) on the released bias correction, and residual rms"); OUT["sign"] = {}
for lab, d, t, b in (("DES MU", des, "MU", "biasCor_mu"), ("Pantheon+ m_b_corr", pp, "m_b_corr", "biasCor_m_b")):
    d = d[np.isfinite(d[t])]; X = np.c_[np.ones(len(d)), d.x1, d.c, d.m > 0, d[b]].astype(float); y = (d[t] - d.mB).values; w = np.linalg.lstsq(X, y, rcond=None)[0]; OUT["sign"][lab] = [float(w[4]), float(np.std(y - X @ w))]; print(" ", lab, np.round(OUT["sign"][lab], 4))
print("\n[3] adding the two C5 dust terms to the released, already corrected distances"); OUT["on_released"] = {}
for lab, d, t in (("DES MU", des, "MU"), ("Pantheon+ m_b_corr", pp, "m_b_corr")):
    e = np.sqrt(M.get_vm(d)); y = (d[t] - d.mu_fid).values; y = y - np.average(y, weights=1 / e ** 2); C = [np.ones(len(y)), E(d.c.values), np.tanh(d.m.values) * E(d.c.values)]
    def bic(cols): f = lambda p: .5 * np.sum((y - sum(q * x for q, x in zip(p, cols))) ** 2 / (e ** 2 + np.exp(2 * p[-1])) + np.log(e ** 2 + np.exp(2 * p[-1]))); r = minimize(f, [0.] * len(cols) + [np.log(.1)], method="BFGS"); return 2 * r.fun + len(r.x) * np.log(len(y)), r.x
    b0, b1 = bic(C[:1]), bic(C); OUT["on_released"][lab] = [float(b1[0] - b0[0]), *b1[1][1:3].tolist()]; print(f"  {lab:20s} dBIC {b1[0] - b0[0]:+.1f}  dust terms {np.round(b1[1][1:3], 3)}")
print("\n[4] knee width s (the law fixes 0.06): C5 BIC relative to s=0.06"); OUT["knee"] = {}
for lab, d in (("DES", des), ("Pantheon+", pp), ("ZTF", ztf)):
    o = {}
    for s in (.005, .02, .04, .06, .1, .15, .25, .4): M.S_DUST = s; o[s] = float(M.fit_mle(d[np.isfinite(d.y_raw)], *F["C5 (5p)"])["bic"])
    M.S_DUST = .06; OUT["knee"][lab] = {k: v - o[.06] for k, v in o.items()}; print(f"  {lab:10s}", {k: round(v, 1) for k, v in OUT["knee"][lab].items()})
if a.out: a.out.write_text(json.dumps(OUT, indent=1))
