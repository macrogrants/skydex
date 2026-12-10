# Independent astrometry of a candidate from epoch-resolved public data:
#   Pan-STARRS1 DR2 detections (MAST), NEOWISE-R single exposures (IRSA neowiser_p1bs_psd), 2MASS PSC position.
# Fits position + proper motion (+ parallax where the sampling allows) by weighted least squares and compares with
# the primary's Gaia motion and parallax. usage: 12_astrometry.py <ps1det.csv> <neowise.csv> <config.json> <out.json>
import sys, json, csv, math, numpy as np
ps1 = list(csv.DictReader(open(sys.argv[1]))); neo = list(csv.DictReader(open(sys.argv[2]))); cfg = json.load(open(sys.argv[3]))
ra0, dec0 = cfg["ra0"], cfg["dec0"]; cd = math.cos(math.radians(dec0))
def yr(mjd): return 2000.0 + (mjd - 51544.5) / 365.25
def pfac(mjd):
    """parallax factors (RA*cos(dec), Dec) for a source at ra0, dec0; low-precision solar position"""
    n = mjd - 51544.5; L = math.radians((280.460 + 0.9856474 * n) % 360); g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g); eps = math.radians(23.439 - 4e-7 * n)
    R = 1.00014 - 0.01671 * math.cos(g) - 0.00014 * math.cos(2 * g)
    X, Y, Z = -R * math.cos(lam), -R * math.sin(lam) * math.cos(eps), -R * math.sin(lam) * math.sin(eps)   # Earth, barycentric approx (AU)
    a, d = math.radians(ra0), math.radians(dec0)
    return (X * math.sin(a) - Y * math.cos(a)), (X * math.cos(a) * math.sin(d) + Y * math.sin(a) * math.sin(d) - Z * math.cos(d))
def fit(pts, with_plx, tref):
    """pts: (mjd, dx_arcsec, dy_arcsec, sx, sy). returns dict"""
    A = []; b = []; w = []
    for mjd, x, y, sx, sy in pts:
        t = yr(mjd) - tref; pa, pd = pfac(mjd)
        A.append([1, 0, t, 0] + ([pa] if with_plx else [])); b.append(x); w.append(1 / sx)
        A.append([0, 1, 0, t] + ([pd] if with_plx else [])); b.append(y); w.append(1 / sy)
    A = np.array(A); b = np.array(b); w = np.array(w)
    Aw = A * w[:, None]; bw = b * w
    p, res, rk, sv = np.linalg.lstsq(Aw, bw, rcond=None); cov = np.linalg.inv(Aw.T @ Aw)
    chi2 = float(np.sum((Aw @ p - bw) ** 2)); dof = len(b) - len(p); s = math.sqrt(max(chi2 / dof, 1.0)) if dof > 0 else 1.0
    e = np.sqrt(np.diag(cov)) * s
    out = dict(n_points=len(pts), pmra=round(p[2] * 1000, 1), pmra_err=round(e[2] * 1000, 1), pmdec=round(p[3] * 1000, 1), pmdec_err=round(e[3] * 1000, 1),
               chi2=round(chi2, 1), dof=dof, span_yr=round(yr(max(q[0] for q in pts)) - yr(min(q[0] for q in pts)), 2), errors_scaled_by=round(s, 2))
    if with_plx: out.update(parallax=round(p[4] * 1000, 1), parallax_err=round(e[4] * 1000, 1))
    return out
off = lambda ra, dec: ((ra - ra0) * cd * 3600, (dec - dec0) * 3600)
res = dict(config=cfg)
# --- Pan-STARRS1 detections
P = []
for r in ps1:
    try:
        ra, dec, t = float(r["ra"]), float(r["dec"]), float(r["obsTime"]); er, ed = float(r["raErr"]), float(r["decErr"])
    except Exception: continue
    if er <= 0 or er > 0.5 or float(r["psfQfPerfect"]) < 0.85: continue
    x, y = off(ra, dec); P.append((t, x, y, math.hypot(er, 0.02), math.hypot(ed, 0.02)))
res["ps1_only"] = fit(P, False, 2012.0); res["ps1_only_with_parallax"] = fit(P, True, 2012.0)
# --- NEOWISE single exposures, averaged per visit (visits are ~6 months apart)
N = []
for r in neo:
    try:
        ra, dec, t = float(r["ra"]), float(r["dec"]), float(r["mjd"]); sr, sd = float(r["sigra"]), float(r["sigdec"])
        ok = float(r["qual_frame"]) > 0 and float(r["qi_fact"]) >= 1 and float(r["saa_sep"]) > 0 and r["moon_masked"][:2] == "00" and r["cc_flags"][:2] == "00" and float(r["w1snr"]) >= 5
    except Exception: continue
    if ok and sr < 0.5: N.append((t,) + off(ra, dec) + (sr, sd))
N.sort(); visits = []; cur = []
for q in N:
    if cur and q[0] - cur[-1][0] > 30: visits.append(cur); cur = []
    cur.append(q)
if cur: visits.append(cur)
V = []
for v in visits:
    if len(v) < 5: continue
    a = np.array(v); mx, my = np.median(a[:, 1]), np.median(a[:, 2])
    k = (np.abs(a[:, 1] - mx) < 1.0) & (np.abs(a[:, 2] - my) < 1.0); a = a[k]
    V.append((float(a[:, 0].mean()), float(a[:, 1].mean()), float(a[:, 2].mean()), float(a[:, 1].std(ddof=1) / math.sqrt(len(a))), float(a[:, 2].std(ddof=1) / math.sqrt(len(a)))))
res["neowise_visits"] = [dict(mjd=round(v[0], 2), dra=round(v[1], 3), ddec=round(v[2], 3), e_dra=round(v[3], 3), e_ddec=round(v[4], 3)) for v in V]
NA = dict(n_points=0, note="too few NEOWISE visits")
res["neowise_only"] = fit(V, False, 2019.0) if len(V) >= 3 else NA; res["neowise_only_with_parallax"] = fit(V, True, 2019.0) if len(V) >= 6 else NA
# split-half on NEOWISE visits
h = len(V) // 2
res["neowise_first_half"] = fit(V[:h], False, 2019.0) if h >= 3 else NA; res["neowise_second_half"] = fit(V[h:], False, 2019.0) if len(V) - h >= 3 and h >= 3 else NA
# --- 2MASS to PS1 mean (WISE-free, 13-yr baseline)
tm = cfg["twomass"]; x, y = off(tm["ra"], tm["dec"]); T = [(tm["mjd"], x, y, tm["err"], tm["err"])]
res["twomass_plus_ps1"] = fit(T + P, False, 2012.0)
res["twomass_plus_ps1_plus_neowise"] = fit(T + P + V, True, 2012.0)
res["primary_gaia"] = cfg["primary"]
json.dump(res, open(sys.argv[4], "w"), indent=1)
for k in ("ps1_only", "neowise_only", "neowise_only_with_parallax", "neowise_first_half", "neowise_second_half", "twomass_plus_ps1", "twomass_plus_ps1_plus_neowise"):
    print(k, res[k])
print("primary", cfg["primary"])
