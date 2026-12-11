"""Predicted positions of the candidate as seen from a ground station, with the spread of its orbit family (34_ct1_orbit.py),
for use in searches of other archives. Also the geometry at the Roman epochs (heliocentric/observer distance, phase angle) and
the absolute magnitude implied by the measured Roman photometry (H = m - 5 log10(r*Delta) - 0.15 mag/deg * phase; inferred).
usage: 37_ct1_ephemeris.py <id> <station> <tag> [<tag> ...]   -> work/transients/followup/<id><tag>_ephemeris_<station>.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
cid, stn = sys.argv[1:3]; out = "work/transients/followup"
dates = ["2025-02-20", "2025-12-15", "2026-01-17", "2026-02-01", "2026-02-20", "2026-02-27", "2026-03-15", "2026-04-15", "2026-05-19", "2026-10-24", "2026-11-12", "2026-12-08", "2026-12-15", "2027-01-15", "2027-02-15", "2027-03-15"]
tt = Time([d + "T06:00:00" for d in dates], scale="utc"); R, V = of.site_bary(stn, tt)
for tag in sys.argv[3:]:
    tag = "" if tag in ('""', "-") else tag; Fm = np.load("%s/%s%s_orbit_family.npz" % (out, cid, tag)); p = Fm["p"][Fm["dchi2"] <= 9.0]; p = np.vstack([p[::max(1, len(p) // 1500)], Fm["p_best"][None]]); t0 = float(Fm["t0"])
    eph = of.Ephem(tt.tdb.mjd.min() - 3, tt.tdb.mjd.max() + 3); r, v = of.state_from_attr(p, Fm["Rref"], Fm["Vref"]); ra, dec, rho, ma, md, _ = of.observe(eph, r, v, t0, tt.tdb.mjd, R, V); ra, dec = np.degrees(ra), np.degrees(dec)
    E = pd.DataFrame(dict(date_utc=[d + " 06:00" for d in dates], ra_best=ra[:, -1].round(5), dec_best=dec[:, -1].round(5), ra_min=ra.min(1).round(4), ra_max=ra.max(1).round(4), dec_min=dec.min(1).round(4), dec_max=dec.max(1).round(4),
                          extent_arcsec=(np.hypot(np.ptp(ra, axis=1) * np.cos(np.radians(dec[:, -1])), np.ptp(dec, axis=1)) * 3600).round(0), rateE_best=(ma[:, -1] * of.RATE).round(3), rateN_best=(md[:, -1] * of.RATE).round(3), delta_best=rho[:, -1].round(3)))
    E.to_csv("%s/%s%s_ephemeris_%s.csv" % (out, cid, tag, stn), index=False); pd.set_option("display.width", 220); print("orbit %s%s seen from %s (family = bound orbits with Dchi2<=9):" % (cid, tag, stn)); print(E.to_string(index=False))
    # geometry and absolute magnitude at the Roman epochs (best fit)
    A = pd.read_csv("%s/%s_astrometry.csv" % (out, cid))
    for e, g in A.groupby("epoch"):
        tm = g.mjd_tdb.mean(); Rr = g[["roman_bary_x_au", "roman_bary_y_au", "roman_bary_z_au"]].values.mean(0); rb, vb = of.propagate(eph, r[-1:], v[-1:], t0, [tm]); sun = get_body_barycentric("sun", Time(tm, format="mjd", scale="tdb")).xyz.to_value("au")
        rh = rb[0, 0] - sun; dl = rb[0, 0] - Rr; ph = np.degrees(np.arccos((rh @ dl) / np.linalg.norm(rh) / np.linalg.norm(dl))); el = np.degrees(np.arccos(((sun - Rr) @ dl) / np.linalg.norm(sun - Rr) / np.linalg.norm(dl)))
        print("   %s: r_helio %.2f au, Delta(Roman) %.2f au, phase angle %.2f deg, solar elongation %.1f deg; 5log10(r*Delta) = %.2f; phase term (0.15 mag/deg, assumed) %.2f" % (e, np.linalg.norm(rh), np.linalg.norm(dl), ph, el, 5 * np.log10(np.linalg.norm(rh) * np.linalg.norm(dl)), 0.15 * ph))
