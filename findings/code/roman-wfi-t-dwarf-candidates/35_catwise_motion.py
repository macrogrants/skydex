"""Proper motion of the brightest candidates from CatWISE2020 (2010-2020) to Roman (2026).
For every kept candidate brighter than F129 = 22.6 (fainter T dwarfs are below the CatWISE limit) and for the known T7:
  * CatWISE2020 sources within 420 arcsec (IRSA TAP). The stationary-fit position (ra, dec) is taken at the mean epoch of
    the WISE observations of that source (column meanobsmjd); CatWISE's own motion fit is listed for comparison only.
  * local frame and noise: the other CatWISE sources in the cone are matched (1.5 arcsec) to isolated Roman master objects
    (no second master object within 3 arcsec); their Roman-minus-CatWISE offsets give the frame offset (median) and the
    per-axis scatter (MAD) as a function of nothing: one number per candidate for neighbours with W2 S/N within a factor
    of two of the candidate's. Most of these neighbours are distant stars and galaxies, so the scatter is the noise.
  * the candidate's CatWISE source is the nearest within 4 arcsec. Motion = (offset - frame) / (Roman epoch - mean WISE
    epoch); error per axis = neighbour scatter / time; S = |offset - frame| / scatter (two axes in quadrature).
usage: 35_catwise_motion.py <tag>      Output: work/ucd/pm/catwise_motion.csv, catwise_motion.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
from scipy.spatial import cKDTree
tag = sys.argv[1]
C = pd.read_csv(W + "/final/candidates_%s.csv" % tag); C = C[C.m_f129 < 22.6].reset_index(drop=True)
rows = []; out = []
for _, c in C.iterrows():
    rec = dict(name=c["name"], field=c.field, m_f129=c.m_f129, type_best=c.type_best)
    try:
        d = tap_sync(IRSA, "SELECT source_name, ra, dec, sigra, sigdec, meanobsmjd, pmra, pmdec, sigpmra, sigpmdec, w1mpro_pm, w2mpro_pm, w1snr_pm, w2snr_pm, cc_flags, ab_flags FROM catwise_2020 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"
                     % (c.ra, c.dec, 420 / 3600.0), ctx="catwise_motion", timeout=180, tries=2)
    except Exception as ex:
        rec["status"] = "NOT CHECKED: " + repr(ex)[:80]; rows.append(rec); continue
    s = sep_arcsec(d.ra.values, d.dec.values, c.ra, c.dec); k = int(np.argmin(s)) if len(d) else -1
    if k < 0 or s[k] > 4.0:
        rec["status"] = "no CatWISE source within 4 arcsec"; rec["n_cone"] = len(d)
        if k >= 0: rec["nearest_catwise"] = "%s at %.1f arcsec, W1=%.2f W2=%.2f" % (d.source_name.values[k], s[k], d.w1mpro_pm.values[k], d.w2mpro_pm.values[k])
        rows.append(rec); print(rec, flush=True); continue
    me = d.iloc[k]; oth = d.drop(d.index[k]).reset_index(drop=True)
    M = pd.read_parquet(W + "/%s/master.parquet" % c.field, columns=["ra", "dec", "nexp", "n", "nn", "f_f129", "e_f129", "mjd"])
    M = M[(np.abs(M.dec - c.dec) < 0.13) & (np.abs(M.ra - c.ra) < 0.13 / np.cos(np.radians(c.dec))) & (M.n == M.nexp) & (M.f_f129 / M.e_f129 > 20) & (M.nn > 3.0)]
    mx, my = tan_project(M.ra.values, M.dec.values, c.ra, c.dec); ox, oy = tan_project(oth.ra.values, oth.dec.values, c.ra, c.dec)
    dd, ii = cKDTree(np.c_[mx, my]).query(np.c_[ox, oy]); ok = (dd < 1.5) & (oth.w2snr_pm.values > 0.5 * me.w2snr_pm) & (oth.w2snr_pm.values < 2.0 * me.w2snr_pm)
    if ok.sum() < 5: ok = (dd < 1.5) & (oth.w2snr_pm.values > 0.33 * me.w2snr_pm)
    dx = (mx[ii[ok]] - ox[ok]) * 1e3; dy = (my[ii[ok]] - oy[ok]) * 1e3
    fx, fy = (float(np.median(dx)), float(np.median(dy))) if ok.sum() >= 5 else (0.0, 0.0)
    sx, sy = (mad_sigma(dx), mad_sigma(dy)) if ok.sum() >= 5 else (np.nan, np.nan)
    cx, cy = tan_project(me.ra, me.dec, c.ra, c.dec); ex = -float(cx) * 1e3 - fx; ey = -float(cy) * 1e3 - fy          # Roman minus CatWISE, mas, frame-corrected
    dt = (c.mjd - me.meanobsmjd) / 365.25
    rec.update(status="measured", catwise=me.source_name, sep_arcsec=round(float(s[k]), 2), w1=me.w1mpro_pm, w2=me.w2mpro_pm, w1_w2=round(me.w1mpro_pm - me.w2mpro_pm, 2), w1snr=me.w1snr_pm, w2snr=me.w2snr_pm, cc_flags=me.cc_flags, ab_flags=me.ab_flags,
               dt_yr=round(dt, 2), n_neigh=int(ok.sum()), frame_x_mas=round(fx, 0), frame_y_mas=round(fy, 0), sig_x_mas=round(sx, 0), sig_y_mas=round(sy, 0),
               off_x_mas=round(ex, 0), off_y_mas=round(ey, 0), pmra=round(ex / dt, 1), pmdec=round(ey / dt, 1), pm=round(np.hypot(ex, ey) / dt, 1), pm_err_ra=round(sx / dt, 1), pm_err_dec=round(sy / dt, 1),
               S=round(float(np.hypot(ex / sx, ey / sy)), 1) if sx > 0 and sy > 0 else np.nan,
               frac_neigh_larger=round(float((np.hypot((dx - fx) / sx, (dy - fy) / sy) >= np.hypot(ex / sx, ey / sy)).mean()), 3) if ok.sum() >= 5 else np.nan,
               catwise_pmra=round(1e3 * me.pmra, 0), catwise_pmdec=round(1e3 * me.pmdec, 0), catwise_sigpmra=round(1e3 * me.sigpmra, 0), catwise_sigpmdec=round(1e3 * me.sigpmdec, 0),
               f129_minus_w2=round(c.m_f129 - me.w2mpro_pm, 2))
    rows.append(rec); print(rec, flush=True)
R = pd.DataFrame(rows); R.to_csv(W + "/pm/catwise_motion.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
open(W + "/pm/catwise_motion.txt", "w").write(R.T.to_string() + "\n"); print(R.T.to_string())

# ---- CatWISE sources within 4 arcsec of the fainter candidates (from the novelty table): the candidate or a neighbour? ----
# The CatWISE position is read from the source name (precision 0.15 arcsec). For each such source: its separation from the
# candidate, the colour F129 - W2 the candidate would have if the source were the candidate, and the nearest other object of
# the Roman master catalogue to the CatWISE position with its F158 magnitude. Verdict:
# "candidate itself" if F129 - W2 would be below 5.0 (the known T7 has 4.15; the fainter candidates would need 6 to 9, the
# colour of a Y dwarf, against their T-type Roman colours), the separation is below 2.5 arcsec (motion over 11 years
# allowed) and no Roman object brighter than the candidate lies within 1.5 arcsec of the CatWISE position; otherwise
# "neighbour" if another Roman object lies closer to the CatWISE position than the candidate does; otherwise "unclear".
from astropy.coordinates import SkyCoord
import astropy.units as u
A = pd.read_csv(W + "/final/candidates_%s.csv" % tag); rows = []
for _, c in A.iterrows():
    v = str(c.get("known_catwise2020_4as", "none"))
    if v in ("none", "nan") or v.startswith("NOT"): continue
    for item in v.split("; "):
        nm = item.split()[0]; w = dict(re_.split("=") for re_ in item.split()[1:3]); sc = SkyCoord("%s %s %s %s%s %s %s" % (nm[1:3], nm[3:5], nm[5:10], nm[10], nm[11:13], nm[13:15], nm[15:]), unit=(u.hourangle, u.deg))
        M = pd.read_parquet(W + "/%s/master.parquet" % c.field, columns=["ra", "dec", "f_f129", "f_f158"]); M = M[(np.abs(M.dec - sc.dec.deg) < 0.003)]
        s = sep_arcsec(M.ra.values, M.dec.values, sc.ra.deg, sc.dec.deg); sc_c = sep_arcsec(M.ra.values, M.dec.values, c.ra, c.dec); oth = (sc_c > 0.5) & (s < 4.0)
        scand = float(sep_arcsec(c.ra, c.dec, sc.ra.deg, sc.dec.deg)); k = np.where(oth)[0]; k = k[np.argsort(s[k])] if len(k) else k
        mo = abmag(np.maximum(M.f_f158.values[k], 1e-3)) if len(k) else np.array([]); m158 = c.get("m_f158", np.nan)
        col_ = c.m_f129 - float(w["W2"]); brighter_near = bool(((mo < m158) & (s[k] < 1.5)).any()) if len(k) else False
        itself = col_ < 5.0 and scand < 2.5 and not brighter_near; neigh = (not itself) and len(k) > 0 and s[k[0]] < scand
        rows.append(dict(name=c["name"], field=c.field, m_f129=c.m_f129, m_f158=m158, catwise=nm, sep_candidate_arcsec=round(scand, 2), w1=float(w["W1"]), w2=float(w["W2"]), f129_minus_w2_if_same=round(c.m_f129 - float(w["W2"]), 2),
                         n_other_roman_within_4as=len(k), nearest_other_sep_arcsec=round(float(s[k[0]]), 2) if len(k) else np.nan, nearest_other_m_f158=round(float(mo[0]), 2) if len(k) else np.nan,
                         brightest_other_m_f158=round(float(mo.min()), 2) if len(k) else np.nan, verdict="candidate itself" if itself else ("neighbour" if neigh else "unclear")))
N = pd.DataFrame(rows); N.to_csv(W + "/pm/catwise_neighbours.csv", index=False); print(N.to_string(index=False))
