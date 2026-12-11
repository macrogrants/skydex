# Proper-motion fit for one candidate from NEOWISE-R single exposures (per-visit medians; same exposure filters as
# 12_astrometry.py of the earlier pass) and from catalogue positions listed in a config file, compared with the
# primary's Gaia DR3 motion. Straight-line fit per axis, errors scaled by sqrt(chi2/dof) when > 1.
# usage: 12b_fit_epochs.py <neowise.csv> <astrometry_config.json>
import sys, csv, json, math, numpy as np
neo = list(csv.DictReader(open(sys.argv[1]))); cfg = json.load(open(sys.argv[2]))
ra0, dec0 = cfg["ra0"], cfg["dec0"]; pra, pde = cfg["primary"]["pmra"], cfg["primary"]["pmdec"]; cd = math.cos(math.radians(dec0))
yr = lambda m: 2000 + (m - 51544.5) / 365.25; off = lambda ra, dec: ((ra - ra0) * cd * 3600, (dec - dec0) * 3600)
N = []
for r in neo:
    try:
        ok = float(r["qual_frame"]) > 0 and float(r["qi_fact"]) >= 1 and float(r["saa_sep"]) > 0 and str(r["moon_masked"]).zfill(2)[:2] == "00" and str(r["cc_flags"]).zfill(4)[:2] == "00" and float(r["w1snr"]) >= 5 and float(r["sigra"]) < 0.5
    except Exception: continue
    if ok: N.append((float(r["mjd"]),) + off(float(r["ra"]), float(r["dec"])))
N.sort(); vis = []; cur = []
for q in N:
    if cur and q[0] - cur[-1][0] > 30: vis.append(cur); cur = []
    cur.append(q)
if cur: vis.append(cur)
V = []
for v in vis:
    if len(v) < 5: continue
    a = np.array(v); sx = 1.253 * np.std(a[:, 1]) / math.sqrt(len(a)); sy = 1.253 * np.std(a[:, 2]) / math.sqrt(len(a))
    V.append((yr(np.mean(a[:, 0])), np.median(a[:, 1]), np.median(a[:, 2]), max(sx, 0.03), max(sy, 0.03), "NEOWISE visit n=%d" % len(a)))
E = [(e["year"],) + off(e["ra"], e["dec"]) + (e["err"], e["err"], e["label"]) for e in cfg["epochs"]]
def fit(P):
    t = np.array([p[0] for p in P]); tm = np.average(t, weights=[1 / p[3] ** 2 for p in P]); out = []
    for k in (1, 2):
        y = np.array([p[k] for p in P]); s = np.array([p[k + 2] for p in P]); A = np.vstack([np.ones_like(t), t - tm]).T / s[:, None]
        c, *_ = np.linalg.lstsq(A, y / s, rcond=None); cov = np.linalg.inv(A.T @ A); chi2 = float(np.sum((A @ c - y / s) ** 2)); dof = len(t) - 2
        sc = math.sqrt(max(chi2 / dof, 1)) if dof > 0 else 1; out += [c[1] * 1000, math.sqrt(cov[1, 1]) * sc * 1000, chi2, dof]
    return out, t.max() - t.min()
res = {}
for lab, P in (("NEOWISE visits only", V), ("catalogue epochs only (no WISE)", E), ("all", V + E)):
    if len(P) < 2: print(lab, "too few points"); continue
    (pmx, ex, cx, dx, pmy, ey, cy, dy), span = fit(P)
    res[lab] = dict(n=len(P), span_yr=round(span, 1), pmra=round(pmx, 1), pmra_err=round(ex, 1), pmdec=round(pmy, 1), pmdec_err=round(ey, 1))
    print(f"{lab}: n={len(P)} span={span:.1f} yr  pmra={pmx:+.1f}+-{ex:.1f}  pmdec={pmy:+.1f}+-{ey:.1f}  chi2 {cx:.1f}/{dx}, {cy:.1f}/{dy}  | vs primary: {(pmx-pra)/ex:+.1f} sig, {(pmy-pde)/ey:+.1f} sig")
for p in V + E: print("  %.2f %+.3f %+.3f +-%.3f %s" % (p[0], p[1], p[2], p[3], p[5]))
json.dump(dict(fits=res, points=[dict(year=round(p[0], 3), dx=round(p[1], 3), dy=round(p[2], 3), err=round(p[3], 3), label=p[5]) for p in V + E]), open("astrometry.json", "w"), indent=1)
