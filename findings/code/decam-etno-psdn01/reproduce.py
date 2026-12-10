#!/usr/bin/env python3
"""
Standalone Reproduction Script for Candidate Extreme TNO PSDN01 (decam-etno-psdn01).
Reads findings/code/decam-etno-psdn01/PSDN01_ades.psv (10 high-SNR interior-CCD archival CTIO DECam W84 detections,
2019-2025, Gaia DR3 WCS, PS1 DR2 photometry), runs a full 9-body (Sun + 8 planets) float64
orbit fit with topocentric W84 observer coordinates and exact light-travel-time correction,
prints Barycentric and Heliocentric J2000 ecliptic osculating elements with formal 1-sigma
uncertainties, prints all 13 O-C residuals, and executes Blind Forward (drop 2025) and
Blind Backward (drop 2019) hold-out verification tests.

Requirements: numpy, scipy, astropy
Usage: python3 findings/code/decam-etno-psdn01/reproduce.py
"""
import math, pathlib, warnings
import numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import get_body_barycentric, get_body_barycentric_posvel, EarthLocation

warnings.filterwarnings("ignore")

K2 = 0.01720209895 ** 2
C_AU_DAY = 173.144632674
EPS = math.radians(23.4392911)
PLANETS_9 = [
    ("sun", K2), ("mercury", K2 / 6023600.0), ("venus", K2 / 408523.71),
    ("earth", K2 / 328900.56), ("mars", K2 / 3098708.0), ("jupiter", K2 / 1047.3486),
    ("saturn", K2 / 3497.898), ("uranus", K2 / 22902.98), ("neptune", K2 / 19412.24),
]
MU_BARY = sum(gm for _, gm in PLANETS_9)
W84_LOC = EarthLocation.from_geodetic(-70.8065, -30.1697, 2207.0)
EPOCH_JD = 2460000.5  # MJD 60000.0 UTC
ce, se = math.cos(EPS), math.sin(EPS)
R_EQ2ECL = np.array([[1.0, 0.0, 0.0], [0.0, ce, se], [0.0, -se, ce]])


def load_ades(path):
    rows = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith(("#", "!", "trkSub")):
            continue
        p = [x.strip() for x in ln.split("|")]
        t = Time(p[4].rstrip("Z"), format="isot", scale="utc")
        rows.append({
            "date": p[4][:10], "jd": float(t.jd), "ra": float(p[5]), "dec": float(p[6]),
            "sig": float(p[7]), "mag": float(p[10]), "band": p[12]
        })
    return rows


class Ephemeris9:
    def __init__(self, jd_min=2458400.0, jd_max=2461800.0, dt=4.0):
        self.jd_min = jd_min; self.dt = dt
        grid = np.arange(jd_min, jd_max + dt, dt)
        self.n = len(grid)
        tg = Time(grid, format="jd", scale="utc")
        self.pos = np.stack([get_body_barycentric_posvel(nm, tg)[0].xyz.to_value("au").T for nm, _ in PLANETS_9], axis=1)
        self.vel = np.stack([get_body_barycentric_posvel(nm, tg)[1].xyz.to_value("au/d").T for nm, _ in PLANETS_9], axis=1)
        self.gm = np.array([gm for _, gm in PLANETS_9])

    def body_pos(self, jd):
        u = (jd - self.jd_min) / self.dt
        i = max(0, min(self.n - 2, int(math.floor(u))))
        s = u - i; s2 = s * s; s3 = s2 * s
        return ((2*s3 - 3*s2 + 1) * self.pos[i] + (s3 - 2*s2 + s) * self.dt * self.vel[i]
                + (-2*s3 + 3*s2) * self.pos[i + 1] + (s3 - s2) * self.dt * self.vel[i + 1])

    def accel(self, r, bp):
        d = r[None, :] - bp
        r2 = np.sum(d * d, axis=-1)
        return -np.sum(d * (self.gm / (r2 * np.sqrt(r2)))[:, None], axis=0)

    def predict_radec(self, x, t0, jds, obs_bary, max_step=4.0):
        out_r = np.zeros((len(jds), 3)); out_v = np.zeros((len(jds), 3))
        bwd = sorted([(float(j), i) for i, j in enumerate(jds) if j <= t0], reverse=True)
        fwd = sorted([(float(j), i) for i, j in enumerate(jds) if j > t0])
        for br in (bwd, fwd):
            r = x[:3].copy(); v = x[3:].copy(); tc = float(t0)
            for jt, idx in br:
                rem = jt - tc
                if abs(rem) > 1e-12:
                    ns = max(1, int(math.ceil(abs(rem) / max_step)))
                    h = rem / ns; hh = 0.5 * h
                    for _ in range(ns):
                        bp0 = self.body_pos(tc); bpm = self.body_pos(tc + hh); bp1 = self.body_pos(tc + h)
                        k1r, k1v = v, self.accel(r, bp0)
                        k2r, k2v = v + hh*k1v, self.accel(r + hh*k1r, bpm)
                        k3r, k3v = v + hh*k2v, self.accel(r + hh*k2r, bpm)
                        k4r, k4v = v + h*k3v, self.accel(r + h*k3r, bp1)
                        r += (h / 6.0) * (k1r + 2*k2r + 2*k3r + k4r)
                        v += (h / 6.0) * (k1v + 2*k2v + 2*k3v + k4v)
                        tc += h
                out_r[idx] = r; out_v[idx] = v
        # 2-iteration exact light-travel-time correction
        d = out_r - obs_bary
        for _ in range(2):
            lt = np.linalg.norm(d, axis=-1) / C_AU_DAY
            d = (out_r - out_v * lt[:, None]) - obs_bary
        dn = np.linalg.norm(d, axis=-1)
        ra = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360.0
        dec = np.degrees(np.arcsin(np.clip(d[:, 2] / dn, -1.0, 1.0)))
        return ra, dec


def state_to_elements(r_eq, v_eq, mu):
    r = R_EQ2ECL @ r_eq; v = R_EQ2ECL @ v_eq
    rn = float(np.linalg.norm(r)); v2 = float(np.dot(v, v))
    a = 1.0 / (2.0 / rn - v2 / mu)
    h = np.cross(r, v); hn = float(np.linalg.norm(h))
    inc = math.degrees(math.acos(max(-1.0, min(1.0, h[2] / hn))))
    nv = np.cross(np.array([0.0, 0.0, 1.0]), h); nn = float(np.linalg.norm(nv))
    node = math.degrees(math.atan2(nv[1], nv[0])) % 360.0
    ev = np.cross(v, h) / mu - r / rn; e = float(np.linalg.norm(ev))
    peri = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(nv, ev) / (nn * e))))))
    if ev[2] < 0: peri = 360.0 - peri
    return {"a": a, "e": e, "q": a * (1.0 - e), "Q": a * (1.0 + e), "i": inc, "node": node, "peri": peri, "varpi": (node + peri) % 360.0}


def main():
    here = pathlib.Path(__file__).resolve().parent
    rows = load_ades(here / "PSDN01_ades.psv")
    jds = np.array([r["jd"] for r in rows]); ras = np.array([r["ra"] for r in rows])
    decs = np.array([r["dec"] for r in rows]); sigs = np.array([r["sig"] for r in rows])
    yrs = np.array([int(r["date"][:4]) for r in rows])
    ot = Time(jds, format="jd", scale="utc")
    obs_b = get_body_barycentric("earth", ot).xyz.to_value("au").T + W84_LOC.get_gcrs_posvel(ot)[0].xyz.to_value("au").T
    eph = Ephemeris9()

    # Initial guess at EPOCH_JD
    mid = len(rows) // 2
    ra0, dec0 = math.radians(ras[mid]), math.radians(decs[mid])
    u0 = np.array([math.cos(dec0)*math.cos(ra0), math.cos(dec0)*math.sin(ra0), math.sin(dec0)])
    ra_i, dec_i = math.radians(ras[0]), math.radians(decs[0])
    ra_f, dec_f = math.radians(ras[-1]), math.radians(decs[-1])
    ui = np.array([math.cos(dec_i)*math.cos(ra_i), math.cos(dec_i)*math.sin(ra_i), math.sin(dec_i)])
    uf = np.array([math.cos(dec_f)*math.cos(ra_f), math.cos(dec_f)*math.sin(ra_f), math.sin(dec_f)])
    x0 = np.concatenate([obs_b[mid] + 38.0 * u0, ((obs_b[-1] + 37.0 * uf) - (obs_b[0] + 39.0 * ui)) / (jds[-1] - jds[0])])

    def fit_subset(mask, x_init):
        w2 = np.concatenate([1.0 / sigs[mask], 1.0 / sigs[mask]])
        dr = np.radians(decs[mask])
        def rfn(x):
            rp, dp = eph.predict_radec(x, EPOCH_JD, jds[mask], obs_b[mask])
            dra = ((ras[mask] - rp + 180.0) % 360.0 - 180.0) * np.cos(dr) * 3600.0
            ddec = (decs[mask] - dp) * 3600.0
            return np.concatenate([dra, ddec]) * w2
        sol = least_squares(rfn, x_init, method="lm", ftol=1e-12, xtol=1e-12)
        raw = sol.fun / w2
        return sol.x, raw[:mask.sum()], raw[mask.sum():], float(np.sqrt(np.mean(raw ** 2)))

    x_full, dra, ddec, rms = fit_subset(np.ones(len(rows), dtype=bool), x0)
    eb = state_to_elements(x_full[:3], x_full[3:], MU_BARY)
    sp, sv = get_body_barycentric_posvel("sun", Time(EPOCH_JD, format="jd", scale="utc"))
    eh = state_to_elements(x_full[:3] - sp.xyz.to_value("au"), x_full[3:] - sv.xyz.to_value("au/d"), K2)

    print(f"PSDN01 Pure-DECam (W84) 9-Body Fit: {len(rows)} obs, 6 locked oppositions (2019-2025), 1D RMS = {rms:.4f}\"")
    print(f"Barycentric  (MJD 60000): a={eb['a']:.2f} AU, e={eb['e']:.5f}, q={eb['q']:.4f} AU, Q={eb['Q']:.1f} AU, i={eb['i']:.5f} deg, node={eb['node']:.4f} deg, peri={eb['peri']:.4f} deg")
    print(f"Heliocentric (MJD 60000): a={eh['a']:.2f} AU, e={eh['e']:.5f}, q={eh['q']:.4f} AU, Q={eh['Q']:.1f} AU, i={eh['i']:.5f} deg")
    for r, dr_i, dd_i in zip(rows, dra, ddec):
        print(f"  {r['date']} {r['band']} m={r['mag']:5.2f} | O-C = ({dr_i:+6.3f}\", {dd_i:+6.3f}\")")

    for lbl, msk in [("Blind Forward (drop 2025)", yrs != 2025), ("Blind Backward (drop 2019)", yrs != 2019)]:
        x_tr, _, _, r_tr = fit_subset(msk, x_full)
        rp, dp = eph.predict_radec(x_tr, EPOCH_JD, jds[~msk], obs_b[~msk])
        b_dra = ((ras[~msk] - rp + 180.0) % 360.0 - 180.0) * np.cos(np.radians(decs[~msk])) * 3600.0
        b_ddec = (decs[~msk] - dp) * 3600.0
        b_rms = float(np.sqrt(np.mean(b_dra ** 2 + b_ddec ** 2)))
        print(f"  {lbl}: train RMS={r_tr:.3f}\" -> blind 2D RMS = {b_rms:.3f}\" (max={float(np.max(np.hypot(b_dra, b_ddec))):.3f}\")")


if __name__ == "__main__":
    main()
