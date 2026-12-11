#!/usr/bin/env python3
"""
100% Offline Reproducibility Verifier — Euclid DR1 COSMOS 18 Novel TNOs (v1.0.0)
================================================================================
Requires ONLY Python standard library + numpy + scipy (NO network, NO astropy!).

Loads:
  - data/euclid_cosmos_18_epochs.csv          (382 clean VIS detections across 18 objects)
  - data/euclid_cosmos_18_catalog.csv         (published v1.0.0 reference table)
  - data/euclid_680_ephemeris_mjd60636_60643.csv (hourly JPL Horizons Euclid -680 SSB vectors)
  - data/planets_ephem_mjd60634_60645.npz     (Sun + J/S/U/N barycentric ephemerides)

Independently reproduces for all 18 objects:
  1. Exact 5-body N-body barycentric fit (DOP853, CubicSpline planets, 2-step light-time,
     exact Euclid -680 SSB vectors),
  2. Straight-line vs L2-parallax curvature significance (sigma),
  3. Bound radial-velocity sweep (v_r in [-0.90, +0.90] * v_r_max) -> a_min, q_max, e_min, i,
  4. Consistency assertions against data/euclid_cosmos_18_catalog.csv (|dr| < 0.05 AU, |dRMS| < 0.5 mas),
  5. Writes data/reproduced_verification_summary.json and exits 0 on PASS.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

GM_SUN = 2.959122082855911e-4
GM_INNER_CORR = 1.7687e-9
PLANET_GMS = {
    "sun": GM_SUN + GM_INNER_CORR,
    "jupiter": 2.825345842083778e-7,
    "saturn": 8.459715185680659e-8,
    "uranus": 1.292024916781969e-8,
    "neptune": 1.524358900784276e-8,
}
GM_BARY_TOTAL = sum(PLANET_GMS.values())
C_AU_DAY = 173.14463267424034
KM_S_TO_AU_DAY = 86400.0 / 149597870.7
ARCSEC_PER_RAD = 206264.80624709636
EPS = math.radians(23.43929111111111)
R_EQ2ECL = np.array(
    [[1.0, 0.0, 0.0], [0.0, math.cos(EPS), math.sin(EPS)], [0.0, -math.sin(EPS), math.cos(EPS)]],
    dtype=np.float64,
)


class OfflineFiveBody:
    def __init__(self, npz_path: Path):
        dat = np.load(npz_path)
        grid = dat["mjd_utc"].astype(np.float64)
        self._items = [(PLANET_GMS[b], CubicSpline(grid, dat[b].astype(np.float64), axis=0)) for b in PLANET_GMS]

    def accel(self, t: float, r: np.ndarray) -> np.ndarray:
        ax = ay = az = 0.0
        rx, ry, rz = r[0], r[1], r[2]
        for gm, spl in self._items:
            pb = spl(t)
            dx, dy, dz = rx - pb[0], ry - pb[1], rz - pb[2]
            d2 = dx * dx + dy * dy + dz * dz
            inv_d3 = gm / (d2 * math.sqrt(d2))
            ax -= dx * inv_d3
            ay -= dy * inv_d3
            az -= dz * inv_d3
        return np.array([ax, ay, az], dtype=np.float64)

    def propagate(self, r0: np.ndarray, v0: np.ndarray, t0: float, eval_mjds: np.ndarray) -> np.ndarray:
        eval_mjds = np.asarray(eval_mjds, dtype=np.float64)
        y0 = np.concatenate([r0, v0]).astype(np.float64)
        out_r = np.zeros((len(eval_mjds), 3), dtype=np.float64)

        def rhs(t: float, y: np.ndarray) -> np.ndarray:
            a = self.accel(t, y[:3])
            return np.array([y[3], y[4], y[5], a[0], a[1], a[2]], dtype=np.float64)

        fwd = np.where(eval_mjds >= t0)[0]
        bwd = np.where(eval_mjds < t0)[0]
        if len(fwd):
            tf = eval_mjds[fwd]
            uniq_t, inv = np.unique(tf, return_inverse=True)
            if uniq_t[-1] > t0:
                sol = solve_ivp(rhs, (t0, uniq_t[-1]), y0, method="DOP853", t_eval=uniq_t, rtol=1e-12, atol=1e-14)
                out_r[fwd] = sol.y[:3].T[inv]
            else:
                out_r[fwd] = r0
        if len(bwd):
            tb = eval_mjds[bwd]
            uniq_t, inv = np.unique(tb, return_inverse=True)
            sol = solve_ivp(rhs, (t0, uniq_t[0]), y0, method="DOP853", t_eval=uniq_t[::-1], rtol=1e-12, atol=1e-14)
            out_r[bwd] = sol.y[:3].T[::-1][inv]
        return out_r


def state_to_elements(r: np.ndarray, v: np.ndarray) -> Dict[str, float]:
    re = R_EQ2ECL @ r
    ve = R_EQ2ECL @ v
    rn = float(np.linalg.norm(re))
    vn2 = float(np.dot(ve, ve))
    h = np.cross(re, ve)
    hn = float(np.linalg.norm(h))
    e_vec = np.cross(ve, h) / GM_BARY_TOTAL - re / rn
    e = float(np.linalg.norm(e_vec))
    energy = 0.5 * vn2 - GM_BARY_TOTAL / rn
    a = -GM_BARY_TOTAL / (2.0 * energy) if abs(energy) > 1e-16 else 1e9
    q = float(a * (1.0 - e)) if a > 0 else float(hn * hn / (GM_BARY_TOTAL * (1.0 + e)))
    inc = math.degrees(math.acos(float(np.clip(h[2] / max(hn, 1e-15), -1.0, 1.0))))
    return dict(a=a, e=e, q=q, inc=inc, r_now=rn)


def fit_object(
    mjds: np.ndarray, ra_deg: np.ndarray, dec_deg: np.ndarray, euclid_xyz: np.ndarray,
    ephem: OfflineFiveBody, r_init_au: float,
) -> Dict[str, float]:
    t0 = float(np.median(mjds))
    i_mid = int(np.argmin(np.abs(mjds - t0)))
    ra0_nom, dec0_nom = float(ra_deg[i_mid]), float(dec_deg[i_mid])
    cosd0 = math.cos(math.radians(dec0_nom))
    R0 = euclid_xyz[i_mid]

    ra_r, dec_r = math.radians(ra0_nom), math.radians(dec0_nom)
    u0 = np.array([math.cos(dec_r) * math.cos(ra_r), math.cos(dec_r) * math.sin(ra_r), math.sin(dec_r)])
    e_ra = np.array([-math.sin(ra_r), math.cos(ra_r), 0.0])
    e_dec = np.array([-math.sin(dec_r) * math.cos(ra_r), -math.sin(dec_r) * math.sin(ra_r), math.cos(dec_r)])

    rr = np.radians(ra_deg)
    dd = np.radians(dec_deg)
    e_hat = np.column_stack([-np.sin(rr), np.cos(rr), np.zeros_like(rr)])
    n_hat = np.column_stack([-np.sin(dd) * np.cos(rr), -np.sin(dd) * np.sin(rr), np.cos(dd)])

    dt_d = mjds - t0
    p_ra_lin = np.polyfit(dt_d, ra_deg, 1)
    p_dec_lin = np.polyfit(dt_d, dec_deg, 1)
    dra_lin = (ra_deg - np.polyval(p_ra_lin, dt_d)) * cosd0 * 3600.0
    ddec_lin = (dec_deg - np.polyval(p_dec_lin, dt_d)) * 3600.0
    ss_lin = float(np.sum(dra_lin ** 2 + ddec_lin ** 2))
    rms_lin_mas = float(np.sqrt(np.mean(dra_lin ** 2 + ddec_lin ** 2))) * 1000.0

    R_vel = (euclid_xyz[-1] - euclid_xyz[0]) / max(float(mjds[-1] - mjds[0]), 1e-4)
    v_tan_init = R_vel + r_init_au * (math.radians(float(p_ra_lin[0]) * cosd0) * e_ra + math.radians(float(p_dec_lin[0])) * e_dec)

    def state_from_p5(p5: np.ndarray, vr_aud: float = 0.0) -> Tuple[np.ndarray, np.ndarray]:
        u_dir = u0 + (p5[0] / ARCSEC_PER_RAD) * e_ra + (p5[1] / ARCSEC_PER_RAD) * e_dec
        u_dir /= np.linalg.norm(u_dir)
        r_vec = R0 + float(p5[2]) * u_dir
        r_hat = r_vec / np.linalg.norm(r_vec)
        v_raw = p5[3] * e_ra + p5[4] * e_dec
        v_vec = v_raw - float(np.dot(v_raw, r_hat)) * r_hat + vr_aud * r_hat
        return r_vec, v_vec

    def residuals_p5(p5: np.ndarray) -> np.ndarray:
        r_vec, v_vec = state_from_p5(p5, 0.0)
        r_p = ephem.propagate(r_vec, v_vec, t0, mjds)
        for _ in range(2):
            rho = np.linalg.norm(r_p - euclid_xyz, axis=1)
            r_p = ephem.propagate(r_vec, v_vec, t0, mjds - rho / C_AU_DAY)
        vec = r_p - euclid_xyz
        vec_u = vec / np.maximum(np.linalg.norm(vec, axis=1)[:, None], 1e-12)
        return np.concatenate([
            np.sum(vec_u * e_hat, axis=1) * ARCSEC_PER_RAD,
            np.sum(vec_u * n_hat, axis=1) * ARCSEC_PER_RAD,
        ])

    p0 = np.array([0.0, 0.0, float(r_init_au), float(np.dot(v_tan_init, e_ra)), float(np.dot(v_tan_init, e_dec))])
    scales = np.array([0.1, 0.1, max(r_init_au, 20.0), 1e-3, 1e-3])
    sol = least_squares(lambda u_s: residuals_p5(u_s * scales), p0 / scales, method="lm", xtol=1e-11, ftol=1e-11, max_nfev=200)
    p_fit = sol.x * scales
    resid = residuals_p5(p_fit)
    n_obs = len(mjds)
    rms_mas = float(np.sqrt(np.mean(resid[:n_obs] ** 2 + resid[n_obs:] ** 2))) * 1000.0
    ss_nb = float(np.sum(resid ** 2))
    sig_1d = max(math.sqrt(ss_nb / max(2 * n_obs - 5, 1)), 0.015)
    par_sigma = math.sqrt(max((ss_lin - ss_nb) / (sig_1d ** 2), 0.0))

    r_fit, v_fit = state_from_p5(p_fit, 0.0)
    el0 = state_to_elements(r_fit, v_fit)
    vr_max = math.sqrt(max(2.0 * GM_BARY_TOTAL / el0["r_now"] - float(np.dot(v_fit, v_fit)), 0.0))
    a_b, q_b, e_b = [], [], []
    for frac in np.linspace(-0.90, 0.90, 19):
        rc, vc = state_from_p5(p_fit, float(frac * vr_max))
        ec = state_to_elements(rc, vc)
        if ec["a"] > 0 and ec["e"] < 1.0:
            a_b.append(ec["a"])
            q_b.append(ec["q"])
            e_b.append(ec["e"])

    return dict(
        r_hel_au=round(el0["r_now"], 2),
        rms_nbody_mas=round(rms_mas, 1),
        rms_linear_mas=round(rms_lin_mas, 1),
        parallax_sigma=round(par_sigma, 1),
        inc_deg=round(el0["inc"], 2),
        a_min_au=round(min(a_b), 1),
        q_max_au=round(max(q_b), 1),
        e_min=round(min(e_b), 3),
    )


def main() -> int:
    ephem = OfflineFiveBody(DATA_DIR / "planets_ephem_mjd60634_60645.npz")
    with open(DATA_DIR / "euclid_680_ephemeris_mjd60636_60643.csv", encoding="utf-8") as f:
        erows = list(csv.DictReader(f))
    euc_spl = CubicSpline(
        np.array([float(r["mjd_utc"]) for r in erows]),
        np.array([[float(r["ssb_x_au"]), float(r["ssb_y_au"]), float(r["ssb_z_au"])] for r in erows]),
        axis=0,
    )

    with open(DATA_DIR / "euclid_cosmos_18_catalog.csv", encoding="utf-8") as f:
        cat_rows = list(csv.DictReader(f))
    with open(DATA_DIR / "euclid_cosmos_18_epochs.csv", encoding="utf-8") as f:
        ep_rows = list(csv.DictReader(f))

    by_id: Dict[str, List[Dict[str, str]]] = {}
    for row in ep_rows:
        by_id.setdefault(row["id"], []).append(row)

    print(f"Offline verification of {len(cat_rows)} Euclid DR1 COSMOS TNOs ({len(ep_rows)} VIS epochs)...")
    summary = []
    max_dr, max_drms = 0.0, 0.0
    all_pass = True

    for crow in cat_rows:
        oid = crow["id"]
        sub = sorted(by_id[oid], key=lambda x: float(x["mjd_utc"]))
        mjds = np.array([float(r["mjd_utc"]) for r in sub])
        ra = np.array([float(r["ra_deg"]) for r in sub])
        dec = np.array([float(r["dec_deg"]) for r in sub])
        exyz = euc_spl(mjds)

        rep = fit_object(mjds, ra, dec, exyz, ephem, float(crow["r_hel_au"]))
        dr = abs(rep["r_hel_au"] - float(crow["r_hel_au"]))
        drms = abs(rep["rms_nbody_mas"] - float(crow["rms_nbody_mas"]))
        max_dr = max(max_dr, dr)
        max_drms = max(max_drms, drms)
        ok = (dr < 0.05) and (drms < 0.5) and (rep["parallax_sigma"] >= 45.0)
        all_pass &= ok
        print(
            f"  {oid:16s} ({crow['trkSub']}, n={len(sub):2d}): r={rep['r_hel_au']:5.2f} AU (ref {float(crow['r_hel_au']):5.2f}) "
            f"| RMS={rep['rms_nbody_mas']:5.1f} mas (lin {rep['rms_linear_mas']:6.1f}, par={rep['parallax_sigma']:5.1f}σ) "
            f"| a_min={rep['a_min_au']:4.1f}, q_max={rep['q_max_au']:4.1f}, e_min={rep['e_min']:.3f} -> {'PASS' if ok else 'FAIL'}"
        )
        summary.append(dict(id=oid, trkSub=crow["trkSub"], n_vis=len(sub), **rep, passed=ok))

    out = dict(
        n_objects=len(summary),
        n_epochs_total=len(ep_rows),
        all_passed=all_pass,
        max_dr_au=round(max_dr, 4),
        max_drms_mas=round(max_drms, 2),
        objects=summary,
    )
    (DATA_DIR / "reproduced_verification_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nALL 18 OBJECTS REPRODUCED OFFLINE: PASS={all_pass} (max |dr|={max_dr:.4f} AU, max |dRMS|={max_drms:.2f} mas)")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
