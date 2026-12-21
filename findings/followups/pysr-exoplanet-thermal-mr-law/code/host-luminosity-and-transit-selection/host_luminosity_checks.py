"""What the orbital-period term of the exoplanet mass-radius law measures, and how much of it transit selection can produce.

usage: python3 host_luminosity_checks.py --data-csv <nasa_ps_dynamical.csv written by the finding's reproduce_exo_law.py> [--out results.json]
"""
import argparse, json, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from sklearn.model_selection import GroupKFold
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "code" / "pysr-exoplanet-thermal-mr-law"))
T = np.tanh; rm = lambda r: float(np.sqrt(np.mean(np.asarray(r) ** 2)))
fit = lambda f, p0, d: least_squares(lambda p: f(p, d) - d["logR"], p0, max_nfev=3000).x
arr = lambda d: {k: d[k].values for k in ("m", "p", "s", "lL", "lrs", "logR")}
F = {"law, inner term log P (2p)": (lambda p, d: T(p[0] * (d["m"] ** 3 + d["p"])) + p[1] * d["s"], [.187, .052]),
     "inner S and L* (5p)": (lambda p, d: T(p[0] * d["m"] ** 3 + p[2] * d["s"] + p[3] * d["lL"] + p[4]) + p[1] * d["s"], [.187, .052, -.1, .1, .3]),
     "inner S only (4p)": (lambda p, d: T(p[0] * d["m"] ** 3 + p[2] * d["s"] + p[3]) + p[1] * d["s"], [.187, .052, -.1, .3]),
     "inner L* only (4p)": (lambda p, d: T(p[0] * d["m"] ** 3 + p[2] * d["lL"] + p[3]) + p[1] * d["s"], [.187, .052, .1, .3]),
     "inner constant only (3p)": (lambda p, d: T(p[0] * d["m"] ** 3 + p[2]) + p[1] * d["s"], [.187, .052, .2]),
     "generic sigmoid in M plus S (5p)": (lambda p, d: p[3] + p[4] * T(p[0] * (d["m"] - p[2])) + p[1] * d["s"], [1., .05, 1.3, .6, .5]),
     "law with all constants free (5p)": (lambda p, d: p[4] * T(p[0] * ((d["m"] - p[2]) ** 3 + d["p"] - p[3])) + p[1] * d["s"], [.187, .052, 0, 0, 1.])}
law, dec, sonly = (F[k][0] for k in ("law, inner term log P (2p)", "inner S and L* (5p)", "inner S only (4p)"))
depth = lambda lr, lrs: 2 * (lr - lrs) + np.log10((1 / 109.076) ** 2) + 6

def mock(job):                                                                # truth has NO stellar term; stars, masses, periods are the real ones
    thr, k, d, ps, sg = job; g = np.random.default_rng(k); mu = sonly(ps, d); y = mu + sg * g.standard_normal(len(mu)); bad = np.zeros(len(mu), bool)
    for _ in range(60 if thr else 0):
        bad = depth(y, d["lrs"]) < np.log10(thr)
        if not bad.any(): break
        y[bad] = mu[bad] + sg[bad] * g.standard_normal(bad.sum())
    e = {q: v[~bad] for q, v in d.items()}; e["logR"] = y[~bad]
    return thr, fit(dec, [*ps[:3], 0., ps[3]], e)[3], rm(e["logR"] - law(fit(law, [.187, .052], e), e)) - rm(e["logR"] - sonly(fit(sonly, ps, e), e))

if __name__ == "__main__":
    import reproduce_exo_law as E
    ap = argparse.ArgumentParser(); ap.add_argument("--data-csv", type=Path, required=True); ap.add_argument("--out", type=Path); ap.add_argument("--jobs", type=int, default=6); a = ap.parse_args(); OUT = {}
    c = E.load_clean(a.data_csv)[0]; c["lrs"] = np.log10(c.st_rad); c["lL"] = 2 * c.lrs + 4 * np.log10(c.st_teff / 5778); c["lms"] = np.log10(c.st_mass); tr, te = c[c.disc_year < 2022], c[c.disc_year >= 2022]
    A = np.c_[np.ones(len(c)), c.lL, c.s, c.lms]; b = np.linalg.lstsq(A, c.p, rcond=None)[0]; OUT["kepler3"] = dict(coef_L_S_M=b[1:].tolist(), r2=float(1 - np.var(c.p - A @ b) / np.var(c.p))); print("[1] log P = a log L* + b log S + c log M*:", OUT["kepler3"])
    print(f"\n[2] host-grouped 5-fold on N={len(tr)} (before 2022) and frozen test on N={len(te)} (2022 on)"); d, e = arr(tr), arr(te); R = {}
    for k, (f, p0) in F.items():
        o = np.zeros(len(tr))
        for i, j in GroupKFold(5).split(tr, groups=tr.hostname): o[j] = d["logR"][j] - f(fit(f, p0, {q: v[i] for q, v in d.items()}), {q: v[j] for q, v in d.items()})
        p = fit(f, p0, d); R[k] = e["logR"] - f(p, e); OUT.setdefault("models", {})[k] = dict(cv=rm(o), bic_cv=len(o) * np.log(np.mean(o ** 2)) + len(p0) * np.log(len(o)), test=rm(R[k]), params=p.tolist()); print(f"  {k:34s} CV {rm(o):.4f}  BIC {OUT['models'][k]['bic_cv']:8.1f}  test {rm(R[k]):.4f}  {np.round(p, 3)}")
    g = np.random.default_rng(0); grp = dict(tuple(tr.groupby("hostname"))); h = np.array(list(grp)); f, p0 = F["law with all constants free (5p)"]; q = OUT["models"]["law with all constants free (5p)"]["params"]
    B = np.array([fit(f, q, arr(pd.concat([grp[x] for x in g.choice(h, len(h))]))) for _ in range(150)]); ci = np.percentile(B, [2.5, 97.5], axis=0); OUT["free_constants"] = {n: [q[i], *ci[:, i].tolist()] for n, i in (("ceiling (law: 1)", 4), ("mass zero point (law: 0)", 2), ("period zero point (law: 0)", 3))}; print("  freed constants, 95% host bootstrap:", {k: np.round(v, 2).tolist() for k, v in OUT["free_constants"].items()})
    D = arr(c); ps = fit(sonly, F["inner S only (4p)"][1], D); r = D["logR"] - sonly(ps, D); lo = D["m"] < 1.5; sg = np.where(lo, r[lo].std(), r[~lo].std()); real = fit(dec, F["inner S and L* (5p)"][1], D); OUT["real"] = dict(L_coef=float(real[3]), drmse=rm(D["logR"] - law(fit(law, [.187, .052], D), D)) - rm(r), depth_ppm_5_16=np.percentile(10 ** depth(D["logR"], D["lrs"])[lo], [5, 16]).tolist())
    print("\n[3] transit-depth mock with no stellar term in the truth. Real data:", OUT["real"])
    with Pool(a.jobs) as pool: m = pd.DataFrame(pool.map(mock, [(t, k, D, ps, sg) for t in (0, 100, 200, 300, 500, 800) for k in range(40)], chunksize=4), columns=["ppm", "L_coef", "drmse"])
    s = m.groupby("ppm").agg(["mean", "std"]); print(s.round(4).to_string()); OUT["mock"] = {int(t): [float(v) for v in x] for t, x in zip(s.index, s.values)}
    if a.out: a.out.write_text(json.dumps(OUT, indent=1))
