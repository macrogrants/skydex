"""Independent check of the CT1 orbit ranging, written separately from orbfit.py / 34_ct1_orbit.py and sharing no code with them.
Model: point masses Sun, Jupiter, Saturn, Uranus, Neptune (astropy built-in ephemeris), light-time, observer = Roman barycentric
position from the file metadata (columns of skydex/ct1/astrometry.csv). For each trial distance rho and radial velocity rho-dot at
the reference time (the object's own barycentric line-of-sight velocity, as a fraction of escape speed), the four remaining parameters (RA, Dec and their rates) are fitted by least squares to the 12 positions.
usage: 39_ct1_independent_fit.py   -> work/transients/followup/CT1_independent_fit.txt"""
import numpy as np, pandas as pd
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
K2 = 0.01720209895 ** 2; C = 173.1446327  # au/d
GM = {"sun": 1.0, "jupiter": 1 / 1047.3486, "saturn": 1 / 3497.898, "uranus": 1 / 22902.98, "neptune": 1 / 19412.24}
A = pd.read_csv("skydex/ct1/astrometry.csv"); t = A.mjd_tdb.values; Robs = A[["roman_bary_x_au", "roman_bary_y_au", "roman_bary_z_au"]].values
ra_o, dec_o = np.radians(A.ra_deg.values), np.radians(A.dec_deg.values)
sra, sdec = np.hypot(A.ra_err_arcsec.values, 0.015), np.hypot(A.dec_err_arcsec.values, 0.015)
e3 = (A.date == "2026-12-08").values; t0 = t[e3].mean()
R0 = np.array([np.polyval(np.polyfit(t[e3] - t0, Robs[e3, k], 2), 0) for k in range(3)])            # Roman position and velocity at t0
V0 = np.array([np.polyfit(t[e3] - t0, Robs[e3, k], 2)[1] for k in range(3)])
tg = np.arange(t.min() - 4, t.max() + 4, 0.5); T = Time(tg, format="mjd", scale="tdb")
SP = {b: CubicSpline(tg, get_body_barycentric(b, T).xyz.to_value("au").T) for b in GM}
def acc(tt, y):
    a = np.zeros(3)
    for b in GM: d = SP[b](tt) - y[:3]; a += K2 * GM[b] * d / np.linalg.norm(d) ** 3
    return np.r_[y[3:], a]
def model(p, rho, rhod):
    a, d, ma, md = p; u = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    ea = np.array([-np.sin(a), np.cos(a), 0.0]); ed = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    r = R0 + rho * u; v = V0 + (rhod - V0 @ u) * u + rho * (ma * np.cos(d) * ea + md * ed)   # rhod = barycentric line-of-sight velocity of the object
    te = t - rho / C                                                    # first-order light-time; refined once below
    for _ in range(2):
        s = solve_ivp(acc, (t0, te.min() - 0.01), np.r_[r, v], t_eval=np.sort(te)[::-1], rtol=1e-11, atol=1e-13, method="DOP853")
        pos = s.y[:3].T[np.argsort(np.argsort(-te))]; d_ = pos - Robs; dist = np.linalg.norm(d_, axis=1); te = t - dist / C
    return np.arctan2(d_[:, 1], d_[:, 0]), np.arcsin(d_[:, 2] / dist), r, v
def resid(p, rho, rhod):
    a, d, _, _ = model(p, rho, rhod)
    return np.r_[(a - ra_o) * np.cos(dec_o) * 206264.806 / sra, (d - dec_o) * 206264.806 / sdec]
p0 = np.array([ra_o[e3].mean(), dec_o[e3].mean(), *(np.radians(np.array([-0.698, -0.752]) / 3600) * 24 / np.array([np.cos(dec_o.mean()), 1]))])   # RA rate as a coordinate rate
rows = []
for rho in np.arange(26, 50.01, 1.0):
    vesc = np.sqrt(2 * K2 / rho)
    for f in np.linspace(-0.95, 0.95, 11):
        # t0 is the epoch of emission-corrected state only to first order; the model handles light-time explicitly
        s = least_squares(resid, p0, args=(rho, f * vesc), x_scale=[1e-7, 1e-7, 1e-7, 1e-7], xtol=1e-14, ftol=1e-12)
        _, _, r, v = model(s.x, rho, f * vesc); sun = SP["sun"](t0); rh = r - sun; vh = v - SP["sun"](t0, 1)
        E = 0.5 * vh @ vh - K2 / np.linalg.norm(rh); h = np.cross(rh, vh)
        eps = np.radians(23.4392911); hz = -np.sin(eps) * h[1] + np.cos(eps) * h[2]
        rows.append(dict(rho=rho, rhodot_frac_vesc=f, chi2=2 * s.cost, bound=E < 0, a=-K2 / (2 * E) if E < 0 else np.inf, r_helio=np.linalg.norm(rh), inc=np.degrees(np.arccos(hz / np.linalg.norm(h)))))
D = pd.DataFrame(rows); b = D[D.bound]; m = b.chi2.min(); ok = b[b.chi2 <= m + 9]; best = b.loc[b.chi2.idxmin()]
L = ["independent ranging of CT1 (12 positions, 24 values; Sun + 4 giant planets; grid rho 26-50 au step 1, object line-of-sight velocity -0.95..0.95 of escape speed in 11 steps)",
     "chi2 minimum over bound grid orbits: %.2f at rho %.0f au (r_helio %.1f au, inclination %.1f deg)" % (m, best.rho, best.r_helio, best.inc),
     "bound grid orbits with Dchi2 <= 9: rho %.0f..%.0f au; r_helio %.1f..%.1f au; inclination %.1f..%.1f deg; semi-major axis %.1f au upward; fraction with a > 30.07 au %.2f"
     % (ok.rho.min(), ok.rho.max(), ok.r_helio.min(), ok.r_helio.max(), ok.inc.min(), ok.inc.max(), ok.a.min(), (ok.a > 30.07).mean()),
     "chi2 minimum per rho (bound): " + "  ".join("%d:%.1f" % (r_, g.chi2.min()) for r_, g in b.groupby("rho"))]
open("work/transients/followup/CT1_independent_fit.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
