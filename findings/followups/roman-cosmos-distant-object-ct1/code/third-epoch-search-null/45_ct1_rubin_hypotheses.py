"""Follow-through on single on-track Rubin detections (43_ct1_rubin_alerts.py): treat each as a hypothesis, fit the orbit
(Roman positions + optional base alert + this detection; N-body, bound orbits), predict the X05 position at every visit time of the
window at which alert objects exist, and look for any alert object at the prediction (any band, any flux). Also lists, per visit of
the detection night, how many alert objects of that visit lie near the prediction (a weak indication of whether the visit covered it).
usage: 45_ct1_rubin_hypotheses.py <id> <output tag of 43> [--base-alert STN,MJD,RA,DEC,SIGMA]
-> work/transients/followup/<id>_third_rubin<tag>_hypotheses.csv / .txt"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of
from astropy.time import Time
from scipy.optimize import least_squares
cid, otag = sys.argv[1:3]; out = "work/transients/followup"; PRE = "%s/%s_third_rubin%s" % (out, cid, otag); L = []; STN = "X05"
base = [a.split(",") for a in sys.argv[sys.argv.index("--base-alert") + 1:sys.argv.index("--base-alert") + 2]] if "--base-alert" in sys.argv else []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
S = pd.read_csv(PRE + "_singles.csv", dtype={"oid": str}); S = S[S.ti == 0].reset_index(drop=True); O = pd.read_csv(PRE + "_objects.csv", dtype={"oid": str})
A = pd.read_csv("%s/%s_astrometry.csv" % (out, cid)); F = np.load("%s/%s%s_orbit_family.npz" % (out, cid, "_withX05" if base else "")); pb = F["p_best"]; t0 = float(F["t0"]); Rref = F["Rref"]; Vref = F["Vref"]
eph = of.Ephem(min(O.firstmjd.min(), A.mjd_tdb.min()) - 5, max(O.firstmjd.max(), A.mjd_tdb.max()) + 5)
B0 = [(float(b[1]), float(b[2]), float(b[3]), float(b[4])) for b in base]
def fit(extra):
    tu = Time([e[0] for e in extra], format="mjd", scale="utc"); Rx, _ = of.site_bary(STN, tu); tb_ = np.r_[A.mjd_tdb.values, tu.tdb.mjd]; RR = np.r_[A[["roman_bary_x_au", "roman_bary_y_au", "roman_bary_z_au"]].values, Rx]
    ora = np.radians(np.r_[A.ra.values, [e[1] for e in extra]]); ode = np.radians(np.r_[A.dec.values, [e[2] for e in extra]]); sg = np.r_[A.sig_ra.values, [e[3] for e in extra], A.sig_dec.values, [e[3] for e in extra]]; cd = np.cos(ode)
    def lohi(p4, rho):
        n_, e_, nn_ = [b[0] for b in of.basis(np.array([p4[0]]), np.array([p4[1]]))]; w = Vref + rho * (p4[2] * e_ + p4[3] * nn_); rr = np.linalg.norm(Rref + rho * n_); b = w @ n_; disc = b * b - (w @ w - 2 * of.GMTOT / rr); return -b - np.sqrt(max(disc, 0)), -b + np.sqrt(max(disc, 0))
    lo, hi = lohi(pb[:4], pb[4]); f0 = float(np.clip((pb[5] - lo) / (hi - lo), 0.002, 0.998)); sc = np.array([1e-7, 1e-7, 1e-9, 1e-9, 0.002, 0.02])
    def topar(q):
        p4 = pb[:4] + q[:4] * sc[:4]; rho = pb[4] * np.exp(q[4] * sc[4]); lo, hi = lohi(p4, rho); return np.r_[p4, rho, lo + (f0 + q[5] * sc[5]) * (hi - lo)]
    def res(q):
        r, v = of.state_from_attr(topar(q)[None], Rref, Vref); ra, dec, _ = of.observe(eph, r, v, t0, tb_, RR); return np.r_[((ra[:, 0] - ora + np.pi) % (2 * np.pi) - np.pi) * cd, dec[:, 0] - ode] * of.ASEC / sg
    s_ = least_squares(res, np.zeros(6), bounds=(np.r_[[-np.inf] * 5, (0.001 - f0) / sc[5]], np.r_[[np.inf] * 5, (0.999 - f0) / sc[5]]), diff_step=1e-2, max_nfev=150)
    J = s_.jac; cov = np.linalg.pinv(J.T @ J); return topar(s_.x), float(2 * s_.cost), s_, cov, topar
O["tau"] = np.round(O.firstmjd, 4); taus = np.array(sorted(O.tau.unique())); tt = Time(taus, format="mjd", scale="utc"); Rv, _ = of.site_bary(STN, tt); rows = []
for h in S.itertuples():
    p, chi, s_, cov, topar = fit(B0 + [(h.mjd, h.ra, h.dec, h.sig)]); r, v = of.state_from_attr(p[None], Rref, Vref); el = of.elements_helio(eph, r, v, t0); ra, dec, rho = of.observe(eph, r, v, t0, tt.tdb.mjd, Rv); ra = np.degrees(ra[:, 0]); dec = np.degrees(dec[:, 0])
    # 1-sigma positional uncertainty of the prediction at each visit time (linear propagation of the fit covariance, 40 draws)
    rng = np.random.default_rng(1); dq = rng.multivariate_normal(np.zeros(6), cov, 40); pp = np.array([topar(s_.x + d) for d in dq]); r2, v2 = of.state_from_attr(pp, Rref, Vref); ra2, de2, _ = of.observe(eph, r2, v2, t0, tt.tdb.mjd, Rv)
    unc = np.hypot(np.degrees(ra2).std(1) * np.cos(np.radians(dec)), np.degrees(de2).std(1)) * 3600
    P("hypothesis: alert %s (MJD %.5f, %s, %.0f nJy) is the candidate -> fit chi2 %.2f; a %.1f au, e %.3f, q %.1f au, i %.2f deg; prediction uncertainty over the window %.2f .. %.2f arcsec (1 sigma)" % (h.oid, h.mjd, h.band, h.psfFlux, chi, el["a"][0], el["e"][0], el["q"][0], el["inc"][0], unc.min(), unc.max()))
    nm = 0
    for k, t in enumerate(taus):
        g = O[O.tau == t]; d = np.hypot((g.meanra.values - ra[k]) * np.cos(np.radians(dec[k])), g.meandec.values - dec[k]) * 3600; tol = max(2.0, 4 * unc[k])
        for j in np.where(d <= tol)[0]:
            if g.oid.values[j] == h.oid: continue
            nm += 1; rows.append(dict(hypothesis=h.oid, kind="alert object at the prediction", mjd=t, night=int(g.night.values[j]), oid=g.oid.values[j], sep_arcsec=round(float(d[j]), 2), tol_arcsec=round(float(tol), 2), n_det=int(g.n_det.values[j])))
        rows.append(dict(hypothesis=h.oid, kind="visit", mjd=t, night=int(g.night.values[0]), n_objects_visit=len(g), n_within_120=int((d <= 120).sum()), n_within_300=int((d <= 300).sum()), nearest_arcsec=round(float(d.min()), 1), pred_ra=ra[k], pred_dec=dec[k], pred_unc=round(float(unc[k]), 2)))
    Vd = pd.DataFrame([r_ for r_ in rows if r_["hypothesis"] == h.oid and r_["kind"] == "visit"]); nn = Vd.groupby("night").agg(visits=("mjd", "size"), visits_with_object_within_120=("n_within_120", lambda v_: int((v_ > 0).sum())), visits_with_object_within_300=("n_within_300", lambda v_: int((v_ > 0).sum()))).reset_index()
    P("   other alert objects within max(2 arcsec, 4 sigma) of the prediction at their own time, any night, any band: %d" % nm)
    P("   visit times with alert objects in the queried cone: %d on %d nights; visits having an alert object within 120 arcsec of the prediction: %d (on %d nights); within 300 arcsec: %d (on %d nights)" % (len(Vd), Vd.night.nunique(), (Vd.n_within_120 > 0).sum(), (nn.visits_with_object_within_120 > 0).sum(), (Vd.n_within_300 > 0).sum(), (nn.visits_with_object_within_300 > 0).sum()))
    same = Vd[Vd.night == h.night]; P("   detection night %d: %d visit times; alert objects of each visit within 300 arcsec of the prediction: %s" % (h.night, len(same), " ".join("%.4f:%d" % (a, b) for a, b in zip(same.mjd, same.n_within_300))))
pd.DataFrame(rows).to_csv(PRE + "_hypotheses.csv", index=False); open(PRE + "_hypotheses.txt", "w").write("\n".join(L) + "\n")
