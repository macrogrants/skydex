"""Orbit family consistent with the single-night detection of a moving candidate, propagated to the other epochs of the field.
Rules O and C of work/transients/followup/CT1_recovery_tolerances.txt.
Grid: topocentric distance Delta 2-100 au (1 per cent log steps) x line-of-sight velocity (41 values across the bound range)
x 12-08 rate (5x5 grid over +-3 sigma). Heliocentric two-body propagation with light-time, observer = Roman.
Outputs (work/transients/followup/): family_<id>.npz (all samples: Delta, rdot, rate sample, a, e, i, q, and for every epoch
predicted ra, dec, rates, Delta, covered flag), family_<id>_by_distance.csv (per Delta bin and epoch: predicted position range,
rate range, covered fraction), family_<id>.txt (log).
usage: 28_ct1_family.py <field> <id> <epoch_of_detection> [--obs ra dec mjd rateE rateN sigE sigN]
   default: position and rate are fitted from the candidate's catalogue rows (<field>/dossier_<id>_rows.csv);
   --obs: use the given values instead (for control objects).  Rates in arcsec/h, E = RA*cos(Dec)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l2lib, tlib
from fields import FIELDS
from astropy.time import Time
field, cid, ep0 = sys.argv[1:4]; cfg = FIELDS[field]; out = "work/transients/followup"; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
ex = pd.read_csv("work/transients/%s/exposures_labeled.csv" % field, dtype={"prog": str}); fp = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"]); pix = dict(zip(ex.exp, ex.pixset))
if "--obs" in sys.argv:
    o = [float(v) for v in sys.argv[sys.argv.index("--obs") + 1:sys.argv.index("--obs") + 8]]; ra0, dec0 = o[0], o[1]; t0 = Time(o[2], format="mjd", scale="utc"); mu0 = np.array(o[3:5]); sig = np.array(o[5:7])
    ee0 = ex[ex.epoch == ep0].sort_values("mjd_mid"); e_mid = ee0.iloc[len(ee0) // 2]; R0, V0 = l2lib.roman_helio(e_mid.prog, e_mid.exp, e_mid.filt, t0)
else:
    d = pd.read_csv("work/transients/%s/dossier_%s_rows.csv" % (field, cid)); s = d[(d.sep < 0.6) & (d.epoch == ep0)].sort_values("mjd")
    # observed position and rate at the mean detection time (weighted linear fit, 8 mas floor), as in 20_moving_object.py
    th = (s.mjd.values - s.mjd.mean()) * 24; fit = {}
    for nm, v, e in (("E", s.ra_psf.values * np.cos(np.radians(s.dec_psf.mean())) * 3600, np.hypot(s.ra_psf_err.values, 0.008)), ("N", s.dec_psf.values * 3600, np.hypot(s.dec_psf_err.values, 0.008))):
        w = 1 / e ** 2; A = np.c_[np.ones_like(th), th]; C = np.linalg.inv((A.T * w) @ A); p = C @ (A.T * w) @ v; fit[nm] = (p[0], p[1], C[1, 1] ** 0.5)
    ra0 = fit["E"][0] / 3600 / np.cos(np.radians(s.dec_psf.mean())); dec0 = fit["N"][0] / 3600; mu0 = np.array([fit["E"][1], fit["N"][1]]); sig = np.array([fit["E"][2], fit["N"][2]])
    t0 = Time(s.mjd.mean(), format="mjd", scale="utc"); e_mid = s.iloc[len(s) // 2]; R0, V0 = l2lib.roman_helio(ex.set_index("exp").prog[e_mid.exp], e_mid.exp, e_mid.filt, t0)
P("%s: RA %.6f Dec %.6f at MJD %.5f (%s); rate E %.3f+-%.3f N %.3f+-%.3f arcsec/h" % (cid, ra0, dec0, t0.mjd, t0.isot, mu0[0], sig[0], mu0[1], sig[1]))
# ---- grid
delta = np.exp(np.arange(np.log(2.0), np.log(100.0) + 1e-9, 0.01)); k = np.linspace(-3, 3, 5); NR = 41
D, KE, KN, FR = np.meshgrid(delta, k, k, (np.arange(NR) + 0.5) / NR, indexing="ij"); D, KE, KN, FR = D.ravel(), KE.ravel(), KN.ravel(), FR.ravel()
mE = mu0[0] + KE * sig[0]; mN = mu0[1] + KN * sig[1]
lo, hi = l2lib.bound_rdot_range(ra0, dec0, mE, mN, D, R0, V0); ok = np.isfinite(lo)
P("grid: %d distances x 25 rate samples x %d line-of-sight velocities = %d samples; %d (%.1f%%) have a bound solution range" % (len(delta), NR, len(D), ok.sum(), 100 * ok.mean()))
D, KE, KN, FR, mE, mN, lo, hi = [a[ok] for a in (D, KE, KN, FR, mE, mN, lo, hi)]; rdot = lo + FR * (hi - lo)
r, v = l2lib.state_from_obs(ra0, dec0, mE, mN, D, rdot, R0, V0); a, e, inc, q = l2lib.elements(r, v); temit = t0.mjd - D / l2lib.CLIGHT
res = dict(delta=D, rdot=rdot, kE=KE, kN=KN, mE=mE, mN=mN, a=a, e=e, inc=inc, q=q)
rows = []
for ep in [x for x in cfg["epochs"] if x != ep0]:
    ee = ex[ex.epoch == ep].sort_values("mjd_mid"); t1 = Time(ee.mjd_mid.mean(), format="mjd", scale="utc"); m = ee.iloc[len(ee) // 2]; R1, V1 = l2lib.roman_helio(m.prog, m.exp, m.filt, t1)
    ra, dec, rE, rN, d1, rd1 = l2lib.predict(r, v, temit, t1.mjd, R1, V1)
    x, y = tlib.tan_project(ra, dec, cfg["ra0"], cfg["dec0"]); n = {}
    for f in cfg["filters"]: n[f] = tlib.coverage(x, y, list(ee[ee.filt == f].exp), f, fp, pix, margin=1.5)[0]
    ntot = sum(n.values()); cov = (ntot >= 3) & (n["f062"] >= 1) & (n["f158"] >= 1)
    res.update({"ra_" + ep: ra, "dec_" + ep: dec, "rE_" + ep: rE, "rN_" + ep: rN, "delta_" + ep: d1, "cov_" + ep: cov, "nexp_" + ep: ntot, "tref_" + ep: np.full(len(ra), t1.mjd)})
    P("epoch %s (reference time %s, %.2f d before): predicted positions RA %.3f..%.3f Dec %.3f..%.3f; covered (rule C): %.1f%% of all bound samples" % (ep, t1.isot, t0.mjd - t1.mjd, ra.min(), ra.max(), dec.min(), dec.max(), 100 * cov.mean()))
    sepd = 3600 * np.hypot((ra - ra0) * np.cos(np.radians(dec0)), dec - dec0)
    for lo_, hi_ in ((2, 3), (3, 4), (4, 5), (5, 7), (7, 10), (10, 15), (15, 20), (20, 25), (25, 30), (30, 40), (40, 50), (50, 70), (70, 100)):
        b = (D >= lo_) & (D < hi_)
        if not b.any(): continue
        nom = b & (KE == 0) & (KN == 0)
        rows.append(dict(epoch=ep, delta_lo=lo_, delta_hi=hi_, n_samples=int(b.sum()), covered_frac=round(float(cov[b].mean()), 3), covered_frac_nominal_rate=round(float(cov[nom].mean()), 3) if nom.any() else np.nan,
                         offset_from_1208_arcsec="%d..%d" % (sepd[b].min(), sepd[b].max()), ra_range="%.3f..%.3f" % (ra[b].min(), ra[b].max()), dec_range="%.3f..%.3f" % (dec[b].min(), dec[b].max()),
                         rateE_range="%.2f..%.2f" % (rE[b].min(), rE[b].max()), rateN_range="%.2f..%.2f" % (rN[b].min(), rN[b].max()),
                         e_range="%.2f..%.2f" % (e[b].min(), e[b].max()), incl_range="%.0f..%.0f" % (inc[b].min(), inc[b].max())))
t = pd.DataFrame(rows); t.to_csv("%s/family_%s_by_distance.csv" % (out, cid), index=False); pd.set_option("display.width", 260); P(t.to_string(index=False))
np.savez_compressed("%s/family_%s.npz" % (out, cid), ra0=ra0, dec0=dec0, t0=t0.mjd, mu0=mu0, sig=sig, R0=R0, V0=V0, **res)
open("%s/family_%s.txt" % (out, cid), "w").write("\n".join(L) + "\n")
