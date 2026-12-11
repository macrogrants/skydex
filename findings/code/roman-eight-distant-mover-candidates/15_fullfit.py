"""Ranging with the full astrometry (two-body, light-time corrected), using Roman's own heliocentric state at every exposure
(release-wide visit index, barycentric state minus the Sun's), so that the curvature of the track over a multi-hour arc
(Roman's acceleration around the Sun divided by the distance) constrains the distance.
For every node of a grid in distance Delta (1-120 au, 160 log steps) and line-of-sight velocity (25 steps across the range that
gives a bound heliocentric orbit) the four remaining parameters (position and rate at the mid-time) are fitted by Gauss-Newton
to all detections; chi2 uses the catalogue-level position errors of the search (not rescaled).
Allowed set: bound orbits with chi2 - chi2_min <= 11.8 (99.7% for two parameters).
usage: 15_fullfit.py <label>=<sid> [...]   -> work/movers/orbits/fullfit_<label>.csv (grid), fullfit_summary.csv (appended/updated)"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib, l2lib
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel
AU = l2lib.AU; RATE = l2lib.RATE; MU = l2lib.MU; CFG = mlib.stares(); out = mlib.W + "/orbits"; os.makedirs(out, exist_ok=True)
IDX = pd.read_csv("work/transients/followup/third/roman_visit_index.csv", usecols=["exp", "filt", "eph_time", "rx", "ry", "rz", "vx", "vy", "vz"]).drop_duplicates(["exp", "filt"]).set_index(["exp", "filt"])
EPS = np.radians(23.4392911); RM = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])
PLANETS = ["mars", "jupiter", "saturn", "uranus", "neptune"]
def roman_at(exp, filt, mjd, cfg=None):
    t = Time(mjd, format="mjd", scale="utc"); rs, vs = l2lib.sun_bary(t)
    if (exp, filt) not in IDX.index:        # exposure missing from the visit index: stare state moved linearly (adequate for arcs <= 1 h)
        rb = np.array(cfg["roman_bary_km"]) + np.array(cfg["roman_vel_kms"]) * (mjd - cfg["mjd_mid"]) * 86400.0; return (rb - rs) / AU, (np.array(cfg["roman_vel_kms"]) - vs) * 86400.0 / AU, rb / AU
    r = IDX.loc[(exp, filt)]; dt = (mjd - r.eph_time) * 86400.0
    rb = np.array([r.rx, r.ry, r.rz]) + np.array([r.vx, r.vy, r.vz]) * dt; return (rb - rs) / AU, (np.array([r.vx, r.vy, r.vz]) - vs) * 86400.0 / AU, rb / AU
def states(p, D, rd, R0, V0):
    """p (N,4): ra, dec (deg), rateE, rateN (arcsec/h) at t0 -> heliocentric r, v (N,3) at emission"""
    a, d = np.radians(p[:, 0]), np.radians(p[:, 1]); n = np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]; e = np.c_[-np.sin(a), np.cos(a), np.zeros_like(a)]; nn = np.c_[-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)]
    return R0[None, :] + D[:, None] * n, V0[None, :] + rd[:, None] * n + (D * p[:, 2] / RATE)[:, None] * e + (D * p[:, 3] / RATE)[:, None] * nn
def elements_ml(r, v):
    r = r @ RM.T; v = v @ RM.T; rn = np.linalg.norm(r, axis=1); a = 1 / (2 / rn - (v * v).sum(1) / MU); h = np.cross(r, v); hn = np.linalg.norm(h, axis=1); ev = np.cross(v, h) / MU - r / rn[:, None]; e = np.linalg.norm(ev, axis=1)
    inc = np.degrees(np.arccos(np.clip(h[:, 2] / hn, -1, 1))); nv = np.c_[-h[:, 1], h[:, 0], np.zeros(len(h))]; nvn = np.linalg.norm(nv, axis=1); nv = nv / np.maximum(nvn, 1e-300)[:, None]; m = np.cross(h / hn[:, None], nv)
    u = np.arctan2((r * m).sum(1), (r * nv).sum(1)); w = np.arctan2((ev * m).sum(1), (ev * nv).sum(1)); nu = u - w
    with np.errstate(invalid="ignore"): E = 2 * np.arctan2(np.sqrt(np.clip(1 - e, 0, None)) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); M = E - e * np.sin(E)
    return a, e, inc, np.degrees(np.arctan2(nv[:, 1], nv[:, 0]) + w + M) % 360
NDG = int(os.environ.get("FULLFIT_NDELTA", 160)); NF = int(os.environ.get("FULLFIT_NRDOT", 25))       # denser grid: FULLFIT_NDELTA=400 FULLFIT_NRDOT=81
summ = []
for arg in sys.argv[1:]:
    lab, sid = arg.split("="); stare, tier = sid.rsplit("_", 2)[0], sid.rsplit("_", 2)[1]; d = pd.read_csv("%s/search/%s_%s_survivor_dets.csv" % (mlib.W, stare, tier)); d = d[d.sid == sid].sort_values("mjd").reset_index(drop=True)
    sv = pd.read_csv("%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier)); s = sv[sv.sid == sid].iloc[0]; RO = [roman_at(r.exp, r.filt, r.mjd, CFG[stare]) for r in d.itertuples()]; t = d.mjd.values; t0 = t.mean()
    k0 = int(np.argmin(np.abs(t - t0))); R0 = RO[k0][0] + RO[k0][1] * (t0 - t[k0]) + 0.5 * (-MU * RO[k0][0] / np.linalg.norm(RO[k0][0]) ** 3) * (t0 - t[k0]) ** 2 * 0; V0 = RO[k0][1]      # reference observer state (only defines the parametrisation)
    cd = np.cos(np.radians(s.dec)); A = np.c_[np.ones(len(t)), (t - t0) * 24]; w = 1 / d.sig.values ** 2; W = A * w[:, None]; cx = np.linalg.solve(A.T @ W, W.T @ ((d.ra_psf.values - s.ra) * cd * 3600)); cy = np.linalg.solve(A.T @ W, W.T @ ((d.dec_psf.values - s.dec) * 3600))
    p_lin = np.array([s.ra + cx[0] / 3600 / cd, s.dec + cy[0] / 3600, cx[1], cy[1]]); DG = np.exp(np.linspace(np.log(1.0), np.log(120.0), NDG)); lo, hi = l2lib.bound_rdot_range(p_lin[0], p_lin[1], np.full(len(DG), p_lin[2]), np.full(len(DG), p_lin[3]), DG, R0, V0)
    ok = np.isfinite(lo); F = np.linspace(0.01, 0.99, NF); D = np.repeat(DG[ok], len(F)); rd = (lo[ok][:, None] + F[None, :] * (hi - lo)[ok][:, None]).ravel(); N = len(D); p = np.tile(p_lin, (N, 1))
    def resid(p):
        r, v = states(p, D, rd, R0, V0); out_ = np.zeros((N, 2 * len(t)))
        for i in range(len(t)):
            ra, dec, _, _, _, _ = l2lib.predict(r, v, t0 - D / l2lib.CLIGHT, t[i], RO[i][0], RO[i][1]); out_[:, 2 * i] = (((ra - d.ra_psf[i] + 180) % 360) - 180) * cd * 3600 / d.sig[i]; out_[:, 2 * i + 1] = (dec - d.dec_psf[i]) * 3600 / d.sig[i]
        return out_
    steps = np.array([1e-6, 1e-6, 1e-3, 1e-3])
    for it in range(4):
        r0 = resid(p); J = np.zeros((N, r0.shape[1], 4))
        for j in range(4):
            dp = np.zeros(4); dp[j] = steps[j]; J[:, :, j] = (resid(p + dp[None, :]) - r0) / steps[j]
        JT = np.transpose(J, (0, 2, 1)); H = JT @ J; g = JT @ r0[:, :, None]; p = p - np.linalg.solve(H + 1e-12 * np.eye(4)[None], g)[:, :, 0]
    rf = resid(p); chi2 = (rf ** 2).sum(1); r, v = states(p, D, rd, R0, V0); a, e, inc, lam = elements_ml(r, v); cmin = chi2.min(); al = chi2 - cmin <= 11.8
    G = pd.DataFrame(dict(delta=D, rdot=rd, chi2=chi2, a=a, e=e, inc=inc, q=a * (1 - e), lam=lam, rateE=p[:, 2], rateN=p[:, 3])); G.to_csv("%s/fullfit_%s.csv" % (out, lab), index=False)
    rng = lambda m: "%.3g-%.3g" % (D[m].min(), D[m].max()) if m.any() else "none"; j = int(np.argmin(chi2)); lin = float((((A @ cx - (d.ra_psf.values - s.ra) * cd * 3600) ** 2 + (A @ cy - (d.dec_psf.values - s.dec) * 3600) ** 2) * w).sum())
    best_by_d = pd.Series(chi2).groupby(D).min(); res = dict(id=lab, sid=sid, n=len(t), arc_h=(t.max() - t.min()) * 24, chi2_linear=lin, chi2_min=cmin, dof=2 * len(t) - 6, best_delta=D[j], best_a=a[j], best_e=e[j], best_inc=inc[j],
               allowed_bound_au=rng(al), allowed_prograde_i40_q4_au=rng(al & (inc < 40) & (a * (1 - e) >= 4) & (e < 0.6)), allowed_retrograde_au=rng(al & (inc > 90)), allowed_mainbelt_au=rng(al & (a > 2.0) & (a < 3.5) & (e < 0.4) & (inc < 40)),
               allowed_hilda_au=rng(al & (a >= 3.7) & (a <= 4.2) & (e < 0.35) & (inc < 40)), allowed_centaur_au=rng(al & (a > 5.5) & (a < 30) & (a * (1 - e) > 5.2) & (inc < 60)), allowed_tno_au=rng(al & (a >= 30) & (a * (1 - e) > 25) & (e < 0.6) & (inc < 60)),
               dchi2_at_delta_le_10au=float(best_by_d[best_by_d.index <= 10].min() - cmin) if (best_by_d.index <= 10).any() else np.nan, dchi2_at_delta_le_20au=float(best_by_d[best_by_d.index <= 20].min() - cmin) if (best_by_d.index <= 20).any() else np.nan,
               dchi2_at_delta_le_30au=float(best_by_d[best_by_d.index <= 30].min() - cmin) if (best_by_d.index <= 30).any() else np.nan)
    tt = Time(t0, format="mjd", scale="utc"); ps, _ = get_body_barycentric_posvel("sun", tt); tro = []
    for pl in PLANETS:
        pp, pv = get_body_barycentric_posvel(pl, tt); ap, ep, ip, lp = elements_ml((pp.xyz - ps.xyz).to_value("au")[None, :], (pv.xyz - get_body_barycentric_posvel("sun", tt)[1].xyz).to_value("au/d")[None, :]); dl = ((lam - lp[0] + 180) % 360) - 180
        base = al & (np.abs(a / ap[0] - 1) <= 0.03) & (e <= 0.25) & (inc <= 40)
        for L, m in (("L4", base & (dl >= 35) & (dl <= 100)), ("L5", base & (dl <= -35) & (dl >= -100))):
            res["%s_%s_au" % (pl, L)] = rng(m)
            if m.any(): jj = np.where(m)[0][np.argmin(e[m])]; res["%s_%s_example" % (pl, L)] = "a=%.2f e=%.2f i=%.1f dlam=%+.0f dchi2=%.1f" % (a[jj], e[jj], inc[jj], dl[jj], chi2[jj] - cmin); tro.append("%s_%s" % (pl, L))
    res["trojan_consistent"] = ";".join(tro); summ.append(res)
    print(lab, {k: (round(v_, 3) if isinstance(v_, float) else v_) for k, v_ in res.items()}, flush=True)
S = pd.DataFrame(summ); f = out + "/fullfit_summary.csv"
if os.path.exists(f): old = pd.read_csv(f); S = pd.concat([old[~old.id.isin(S.id)], S], ignore_index=True)
S.to_csv(f, index=False)
