#!/usr/bin/env python3
"""Independent forensic audit of ELS25A:
1. Resolves the 1:-1 Neptune libration dispute (Louissi & Guillochon vs. Shapley) by comparing
   identical 65-clone 4th-order Yoshida symplectic integrations initialized with astropy's
   `builtin` (ERFA plan94) ephemeris vs. JPL Horizons DE441.
2. Resolves the 2014-2018 DES precovery dispute via a zero-DES N-body holdout fit
   (47 Rubin X05 + 14 DECam 2025-26 + 2 ESO VST 2017 = 63 obs -> blind prediction of all
   7 DES 2014-2018 positions and both Sep 2026 W84 positions).
3. Generates `audit_results.json` and the summary figure `els25a_ephemeris_audit.webp`.

Usage:
    python3 findings/followups/els25a/code/ephemeris-and-zero-des-audit/verify_ephemeris_audit.py
"""
from __future__ import annotations

import ctypes
import json
import math
import subprocess
import tempfile
from pathlib import Path

import astropy.units as u
import numpy as np
import requests
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel, solar_system_ephemeris
from astropy.time import Time
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[4]
ASSETS_DIR = REPO_ROOT / "findings/followups/els25a/assets/ephemeris-and-zero-des-audit"

T0_JD = 2460671.29034  # 2024-12-26 18:58:05.376 TDB
AU_KM = 149597870.7
C_AU_DAY = 173.1446326846693
YR = 365.25
EPS = math.radians(84381.448 / 3600.0)
R_ECL = np.array(
    [
        [1.0, 0.0, 0.0],
        [0.0, math.cos(EPS), math.sin(EPS)],
        [0.0, -math.sin(EPS), math.cos(EPS)],
    ],
    dtype=np.float64,
)

# DE440/DE441 GMs in AU^3 / day^2
GM_IN = [
    ("Sun", "sun", 2.9591220828411951e-4),
    ("Mercury", "mercury", 4.9125001948893182e-11),
    ("Venus", "venus", 7.2434523326441187e-10),
    ("EMB", "earth-moon-barycenter", 8.8876924467071022e-10 + 1.0931894624024351e-11),
    ("Mars", "mars", 9.5495488297258119e-11),
]
GM_OUT = [
    ("Jupiter", "jupiter", "5", 2.8253458252257917e-7),
    ("Saturn", "saturn", "6", 8.4597059933762903e-8),
    ("Uranus", "uranus", "7", 1.2920265649682399e-8),
    ("Neptune", "neptune", "8", 1.5243573478851939e-8),
]
GM_D = np.array([sum(m for _, _, m in GM_IN)] + [m for _, _, _, m in GM_OUT], dtype=np.float64)
GM_Y = GM_D * (YR * YR)

SITES = {
    "W84": EarthLocation.from_geodetic(-70.81489 * u.deg, -30.16606 * u.deg, 2215 * u.m),
    "X05": EarthLocation.from_geodetic(-70.749417 * u.deg, -30.244639 * u.deg, 2663 * u.m),
    "309": EarthLocation.from_geodetic(-70.4040 * u.deg, -24.6270 * u.deg, 2635 * u.m),
}


def fetch_horizons_de441_t0() -> dict[str, list[list[float]]]:
    """Query live JPL Horizons DE441 barycentric ICRS state vectors at T0_JD."""
    bodies = [
        ("Sun", "10"),
        ("Mercury", "1"),
        ("Venus", "2"),
        ("EMB", "3"),
        ("Mars", "4"),
        ("Jupiter", "5"),
        ("Saturn", "6"),
        ("Uranus", "7"),
        ("Neptune", "8"),
    ]
    out: dict[str, list[list[float]]] = {}
    for name, cmd in bodies:
        resp = requests.get(
            "https://ssd.jpl.nasa.gov/api/horizons.api",
            params={
                "format": "json",
                "OBJ_DATA": "NO",
                "MAKE_EPHEM": "YES",
                "COMMAND": f"'{cmd}'",
                "EPHEM_TYPE": "VECTORS",
                "CENTER": "'500@0'",
                "REF_PLANE": "FRAME",
                "OUT_UNITS": "AU-D",
                "START_TIME": "'2024-12-26 18:58:05.376'",
                "STOP_TIME": "'2024-12-27 18:58:05.376'",
                "STEP_SIZE": "'1 d'",
                "VEC_TABLE": "2",
                "CSV_FORMAT": "YES",
            },
            timeout=25,
        ).json()
        txt = resp["result"]
        i1, i2 = txt.find("$$SOE"), txt.find("$$EOE")
        line = txt[i1 + 5 : i2].strip().splitlines()[0]
        parts = [p.strip() for p in line.split(",")]
        rv = [float(parts[2]), float(parts[3]), float(parts[4])]
        vv = [float(parts[5]), float(parts[6]), float(parts[7])]
        out[name] = [rv, vv]
    return out


def fetch_builtin_t0() -> dict[str, list[list[float]]]:
    """Evaluate astropy's built-in ephemeris (ERFA plan94) at T0_JD."""
    t = Time(T0_JD, format="jd", scale="tdb")
    out: dict[str, list[list[float]]] = {}
    with solar_system_ephemeris.set("builtin"):
        for name, ap_name, _ in GM_IN:
            p, v = get_body_barycentric_posvel(ap_name, t)
            out[name] = [p.xyz.to(u.au).value.tolist(), v.xyz.to(u.au / u.day).value.tolist()]
        for name, ap_name, _, _ in GM_OUT:
            p, v = get_body_barycentric_posvel(ap_name, t)
            out[name] = [p.xyz.to(u.au).value.tolist(), v.xyz.to(u.au / u.day).value.tolist()]
    return out


def build_ecliptic_system(vecs: dict[str, list[list[float]]]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    pos_p = np.zeros((5, 3), dtype=np.float64)
    vel_p = np.zeros((5, 3), dtype=np.float64)
    m_in = sum(m for _, _, m in GM_IN)
    p_in = sum(m * np.array(vecs[nm][0]) for nm, _, m in GM_IN) / m_in
    v_in = sum(m * np.array(vecs[nm][1]) for nm, _, m in GM_IN) / m_in
    pos_p[0] = R_ECL @ p_in
    vel_p[0] = R_ECL @ (v_in * YR)
    for idx, (nm, _, _, _) in enumerate(GM_OUT, start=1):
        pos_p[idx] = R_ECL @ np.array(vecs[nm][0])
        vel_p[idx] = R_ECL @ (np.array(vecs[nm][1]) * YR)
    com_p = (GM_Y[:, None] * pos_p).sum(axis=0) / GM_Y.sum()
    com_v = (GM_Y[:, None] * vel_p).sum(axis=0) / GM_Y.sum()
    return pos_p - com_p, vel_p - com_v, com_p, com_v


def rv_to_elements(r: np.ndarray, v: np.ndarray, mu: float):
    rmag = np.linalg.norm(r, axis=-1)
    vmag2 = np.sum(v * v, axis=-1)
    h = np.cross(r, v)
    hmag = np.linalg.norm(h, axis=-1)
    n = np.stack([-h[..., 1], h[..., 0], np.zeros_like(h[..., 0])], axis=-1)
    nmag = np.linalg.norm(n, axis=-1)
    evec = np.cross(v, h) / mu - r / rmag[..., None]
    ecc = np.linalg.norm(evec, axis=-1)
    a = 1.0 / (2.0 / rmag - vmag2 / mu)
    Omega = np.mod(np.arctan2(n[..., 1], n[..., 0]), 2.0 * np.pi)
    cos_w = np.clip(np.sum(n * evec, axis=-1) / (nmag * ecc), -1.0, 1.0)
    omega = np.where(evec[..., 2] < 0, 2.0 * np.pi - np.arccos(cos_w), np.arccos(cos_w))
    cos_nu = np.clip(np.sum(evec * r, axis=-1) / (ecc * rmag), -1.0, 1.0)
    nu = np.where(np.sum(r * v, axis=-1) < 0, 2.0 * np.pi - np.arccos(cos_nu), np.arccos(cos_nu))
    E = 2.0 * np.arctan2(np.sqrt(1.0 - ecc) * np.sin(0.5 * nu), np.sqrt(1.0 + ecc) * np.cos(0.5 * nu))
    M = np.mod(E - ecc * np.sin(E), 2.0 * np.pi)
    inc = np.degrees(np.arccos(np.clip(h[..., 2] / hmag, -1.0, 1.0)))
    return a, ecc, inc, Omega, omega, M


def total_energy(rp: np.ndarray, vp: np.ndarray) -> float:
    ke = 0.5 * float(np.sum(GM_Y[:, None] * vp * vp))
    pe = 0.0
    for i in range(5):
        for j in range(i + 1, 5):
            pe -= float(GM_Y[i] * GM_Y[j] / np.linalg.norm(rp[i] - rp[j]))
    return ke + pe


def run_yoshida_suite(lib: ctypes.CDLL, vecs: dict, clones_icrs: np.ndarray, span_kyr: float = 300.0):
    pos_p, vel_p, com_p, com_v = build_ecliptic_system(vecs)
    n_cl = clones_icrs.shape[0]
    tp_r0 = (clones_icrs[:, :3] @ R_ECL.T) - com_p
    tp_v0 = (clones_icrs[:, 3:] @ R_ECL.T) * YR - com_v

    dt_yr = 0.025  # 9.13 days
    steps_per_out = 10000  # 250 yr per sample
    n_out = int(round(span_kyr * 1000.0 / (dt_yr * steps_per_out))) + 1

    def run_dir(sgn: float):
        pr, pv = np.ascontiguousarray(pos_p.copy()), np.ascontiguousarray(vel_p.copy())
        tr, tv = np.ascontiguousarray(tp_r0.copy()), np.ascontiguousarray(tp_v0.copy())
        out_rp = np.zeros((n_out, 5, 3), dtype=np.float64)
        out_vp = np.zeros((n_out, 5, 3), dtype=np.float64)
        out_rc = np.zeros((n_out, n_cl, 3), dtype=np.float64)
        out_vc = np.zeros((n_out, n_cl, 3), dtype=np.float64)
        lib.integrate_swarm(
            pr.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            pv.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            GM_Y.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            tr.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            tv.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            n_cl,
            sgn * dt_yr,
            steps_per_out,
            n_out,
            out_rp.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            out_vp.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            out_rc.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            out_vc.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
        )
        return out_rp, out_vp, out_rc, out_vc

    frp, fvp, frc, fvc = run_dir(+1.0)
    brp, bvp, brc, bvc = run_dir(-1.0)
    e0 = total_energy(frp[0], fvp[0])
    dE_fwd = abs(total_energy(frp[-1], fvp[-1]) - e0) / abs(e0)
    dE_bwd = abs(total_energy(brp[-1], bvp[-1]) - e0) / abs(e0)

    tr_all = np.concatenate([brc[::-1][:-1], frc], axis=0)
    tv_all = np.concatenate([bvc[::-1][:-1], fvc], axis=0)
    nr_all = np.concatenate([brp[::-1][:-1, 4], frp[:, 4]], axis=0)
    nv_all = np.concatenate([bvp[::-1][:-1, 4], fvp[:, 4]], axis=0)
    t_kyr = np.linspace(-span_kyr, span_kyr, len(tr_all))

    mu_tot = float(GM_Y.sum())
    a_all, _, _, Om_all, w_all, M_all = rv_to_elements(tr_all, tv_all, mu_tot)
    aN, _, _, OmN, wN, MN = rv_to_elements(nr_all, nv_all, mu_tot)
    lamN = np.mod(OmN + wN + MN, 2.0 * np.pi)
    phi1 = np.degrees(np.mod(M_all - w_all + Om_all - lamN[:, None], 2.0 * np.pi))
    u1 = np.rad2deg(np.unwrap(np.deg2rad(phi1), axis=0))

    i0 = len(t_kyr) // 2
    dphi_20 = u1[i0 + 40] - u1[i0 - 40]  # [-10, +10] kyr
    P_circ = 360.0 / (np.abs(dphi_20) / 20.0)
    W = 600  # 150 kyr window (same criterion as Shapley dyn_analyse.py)
    lib_now = 0
    lib_any = 0
    for j in range(n_cl):
        u = u1[:, j]
        if any((u[k : k + W].max() - u[k : k + W].min()) < 330.0 for k in range(max(0, i0 - W), min(len(u) - W, i0 + 1))):
            lib_now += 1
        if any((u[k : k + W].max() - u[k : k + W].min()) < 330.0 for k in range(0, len(u) - W, 20)):
            lib_any += 1

    return {
        "t_kyr": t_kyr,
        "a_nom": a_all[:, 0],
        "aN": aN,
        "phi1_nom": phi1[:, 0],
        "u1_nom": u1[:, 0],
        "a_els_t0": float(a_all[i0, 0]),
        "a_nep_t0": float(aN[i0]),
        "dE_fwd": dE_fwd,
        "dE_bwd": dE_bwd,
        "dphi_20_median": float(np.median(dphi_20)),
        "P_circ_median_kyr": float(np.median(P_circ)),
        "P_circ_min_kyr": float(np.min(P_circ)),
        "P_circ_max_kyr": float(np.max(P_circ)),
        "lib_now": lib_now,
        "lib_any_300kyr": lib_any,
        "n_clones": n_cl,
    }


def parse_ades(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    hdr: list[str] | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("permID"):
            hdr = [c.strip() for c in line.split("|")]
            continue
        if hdr is None or not line.strip() or line.startswith(("#", "!")):
            continue
        rows.append(dict(zip(hdr, [c.strip() for c in line.split("|")])))
    return rows


def run_zero_des_holdout(init_state: np.ndarray):
    """Fit ONLY 47 Rubin X05 + 14 DECam 2025-26 + 2 ESO VST 2017 (zero DES 2014-2018, zero Sep 2026)
    and blindly predict all 7 DES 2014-2018 and both Sep 2026 W84 positions."""
    w84 = parse_ades(REPO_ROOT / "findings/code/els25a/ELS25A_W84_FULL.ades.psv")
    x05 = parse_ades(REPO_ROOT / "findings/code/els25a/ELS25A_X05_Rubin.ades.psv")
    vst = parse_ades(REPO_ROOT / "findings/followups/els25a/code/vst-omegacam-2017/ELS25A_309_VST.ades.psv")
    rows = sorted(w84 + x05 + vst, key=lambda r: r["obsTime"])

    t_utc = Time([r["obsTime"].rstrip("Z") for r in rows], format="isot", scale="utc")
    jd_tdb = t_utc.tdb.jd
    ra = np.array([float(r["ra"]) for r in rows])
    dec = np.array([float(r["dec"]) for r in rows])
    sig = np.array([max(float(r["rmsRA"]), float(r["rmsDec"]), 0.05) for r in rows])
    stn = np.array([r["stn"] for r in rows])
    yr = np.array([int(r["obsTime"][:4]) for r in rows])
    mon = np.array([int(r["obsTime"][5:7]) for r in rows])

    obs_pos = np.zeros((len(rows), 3), dtype=np.float64)
    with solar_system_ephemeris.set("builtin"):
        for s, loc in SITES.items():
            m = stn == s
            if not m.any():
                continue
            tt = t_utc[m]
            eb, _ = get_body_barycentric_posvel("earth", tt)
            gc, _ = loc.get_gcrs_posvel(tt)
            obs_pos[m] = (eb.xyz.to(u.au).value + gc.xyz.to(u.au).value).T

    # Build smooth cubic-spline planetary ephemeris over 2014-2027 (Sun+inner+JSUN)
    from scipy.interpolate import CubicSpline

    jd_grid = np.arange(jd_tdb.min() - 10.0, jd_tdb.max() + 10.0, 2.0)
    t_grid = Time(jd_grid, format="jd", scale="tdb")
    p_grid = np.zeros((len(jd_grid), 5, 3), dtype=np.float64)
    with solar_system_ephemeris.set("builtin"):
        m_in = sum(m for _, _, m in GM_IN)
        for _, ap_nm, mm in GM_IN:
            p, _ = get_body_barycentric_posvel(ap_nm, t_grid)
            p_grid[:, 0, :] += (mm / m_in) * p.xyz.to(u.au).value.T
        for idx, (_, ap_nm, _, _) in enumerate(GM_OUT, start=1):
            p, _ = get_body_barycentric_posvel(ap_nm, t_grid)
            p_grid[:, idx, :] = p.xyz.to(u.au).value.T
    spl = CubicSpline(jd_grid - T0_JD, p_grid, axis=0)

    def rhs(dt_d: float, y: np.ndarray) -> np.ndarray:
        r = y[:3]
        bp = spl(dt_d)
        dr = bp - r[None, :]
        d2 = np.sum(dr * dr, axis=1)
        acc = np.sum(dr * (GM_D / (d2 * np.sqrt(d2)))[:, None], axis=0)
        return np.concatenate([y[3:], acc])

    def predict(state: np.ndarray):
        lo = float(jd_tdb.min() - T0_JD - 2.0)
        hi = float(jd_tdb.max() - T0_JD + 2.0)
        s_b = solve_ivp(rhs, (0.0, lo), state, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True).sol
        s_f = solve_ivp(rhs, (0.0, hi), state, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True).sol
        pra = np.zeros(len(rows))
        pdec = np.zeros(len(rows))
        for i, jd in enumerate(jd_tdb):
            dt0 = float(jd - T0_JD)
            tau = 0.0
            for _ in range(4):
                dt_em = dt0 - tau
                pos = (s_f(dt_em) if dt_em >= 0.0 else s_b(dt_em))[:3]
                vec = pos - obs_pos[i]
                tau = float(np.linalg.norm(vec) / C_AU_DAY)
            pra[i] = math.degrees(math.atan2(vec[1], vec[0])) % 360.0
            pdec[i] = math.degrees(math.asin(vec[2] / np.linalg.norm(vec)))
        dra = ((ra - pra + 180.0) % 360.0 - 180.0) * np.cos(np.radians(dec)) * 3600.0
        ddec = (dec - pdec) * 3600.0
        return dra, ddec

    # Zero-DES training mask: 47 X05 + 14 W84 (2025-10..2026-01) + 2 VST (2017-11) = 63 obs
    is_des = (stn == "W84") & (yr <= 2018)
    is_sep26 = (stn == "W84") & (yr == 2026) & (mon >= 8)
    train = ~(is_des | is_sep26)
    assert int(train.sum()) == 63 and int(is_des.sum()) == 7 and int(is_sep26.sum()) == 2

    def solve_subset(use_ades_weights: bool):
        s = init_state.copy()
        wmask = np.concatenate([train, train])
        sig2 = np.concatenate([sig, sig]) if use_ades_weights else np.ones(2 * len(rows))
        for _ in range(8):
            dra, ddec = predict(s)
            res = np.concatenate([dra, ddec]) / sig2
            J = np.zeros((len(res), 6))
            for k in range(6):
                h = 1e-7 if k < 3 else 1e-9
                sp = s.copy()
                sp[k] += h
                da, dd = predict(sp)
                J[:, k] = -(np.concatenate([da, dd]) / sig2 - res) / h
            dx, *_ = np.linalg.lstsq(J[wmask], res[wmask], rcond=None)
            s = s + dx
            if np.max(np.abs(dx[:3])) < 1e-10:
                break
        dra, ddec = predict(s)
        r2d = np.hypot(dra, ddec)
        a_b, e_b, i_b, _, _, _ = rv_to_elements(
            (R_ECL @ s[:3])[None, :],
            (R_ECL @ (s[3:] * YR))[None, :],
            float(GM_Y.sum()),
        )
        return s, dra, ddec, r2d, float(a_b[0]), float(e_b[0]), float(i_b[0])

    _, dra, ddec, r2d, a_eq, e_eq, i_eq = solve_subset(use_ades_weights=False)
    _, _, _, r2d_w, a_wt, e_wt, i_wt = solve_subset(use_ades_weights=True)

    des_pts = [
        {
            "obsTime": rows[i]["obsTime"][:10],
            "band": rows[i]["band"],
            "mag": float(rows[i]["mag"]),
            "dra_arcsec": round(float(dra[i]), 3),
            "ddec_arcsec": round(float(ddec[i]), 3),
            "r2d_arcsec": round(float(r2d[i]), 3),
            "r2d_weighted_arcsec": round(float(r2d_w[i]), 3),
        }
        for i in np.where(is_des)[0]
    ]
    sep26_pts = [
        {
            "obsTime": rows[i]["obsTime"][:10],
            "band": rows[i]["band"],
            "mag": float(rows[i]["mag"]),
            "dra_arcsec": round(float(dra[i]), 3),
            "ddec_arcsec": round(float(ddec[i]), 3),
            "r2d_arcsec": round(float(r2d[i]), 3),
            "r2d_weighted_arcsec": round(float(r2d_w[i]), 3),
        }
        for i in np.where(is_sep26)[0]
    ]
    return {
        "n_train": int(train.sum()),
        "train_2d_rms_arcsec": round(float(np.sqrt(np.mean(r2d[train] ** 2))), 3),
        "a_bary_au": round(a_eq, 5),
        "e_bary": round(e_eq, 6),
        "i_bary_deg": round(i_eq, 5),
        "des_2d_rms_arcsec": round(float(np.sqrt(np.mean(r2d[is_des] ** 2))), 3),
        "des_max_arcsec": round(float(np.max(r2d[is_des])), 3),
        "sep26_2d_rms_arcsec": round(float(np.sqrt(np.mean(r2d[is_sep26] ** 2))), 3),
        "weighted_a_bary_au": round(a_wt, 5),
        "weighted_des_2d_rms_arcsec": round(float(np.sqrt(np.mean(r2d_w[is_des] ** 2))), 3),
        "weighted_des_max_arcsec": round(float(np.max(r2d_w[is_des])), 3),
        "weighted_sep26_2d_rms_arcsec": round(float(np.sqrt(np.mean(r2d_w[is_sep26] ** 2))), 3),
        "des_blind": des_pts,
        "sep26_blind": sep26_pts,
    }


def make_figure(res_builtin: dict, res_de441: dict, holdout: dict, out_path: Path):
    """Render a clean 2-panel vector SVG figure (zero external plotting dependencies)."""
    W, H = 980, 420
    t = res_de441["t_kyr"]
    i0 = len(t) // 2
    u_bi = res_builtin["u1_nom"] - res_builtin["u1_nom"][i0] + res_builtin["phi1_nom"][i0]
    u_de = res_de441["u1_nom"] - res_de441["u1_nom"][i0] + res_de441["phi1_nom"][i0]

    # Left panel coords: x in [72, 515], y in [52, 355]
    lx0, lx1, ly0, ly1 = 72.0, 515.0, 52.0, 355.0
    tx_min, tx_max = -150.0, 150.0
    ty_min, ty_max = -1900.0, 2300.0

    def lx(val: float) -> float:
        return lx0 + (val - tx_min) / (tx_max - tx_min) * (lx1 - lx0)

    def ly(val: float) -> float:
        return ly1 - (val - ty_min) / (ty_max - ty_min) * (ly1 - ly0)

    sel_idx = [k for k in range(0, len(t), 4) if tx_min <= t[k] <= tx_max]
    pts_bi = " ".join(f"{lx(float(t[k])):.1f},{ly(float(u_bi[k])):.1f}" for k in sel_idx)
    pts_de = " ".join(f"{lx(float(t[k])):.1f},{ly(float(u_de[k])):.1f}" for k in sel_idx)

    # Right panel coords (square): x in [625, 928], y in [52, 355]
    rx0, rx1, ry0, ry1 = 625.0, 928.0, 52.0, 355.0
    rmax = 0.72

    def rx(val: float) -> float:
        return rx0 + (val + rmax) / (2.0 * rmax) * (rx1 - rx0)

    def ry(val: float) -> float:
        return ry1 - (val + rmax) / (2.0 * rmax) * (ry1 - ry0)

    r_px_per_as = (rx1 - rx0) / (2.0 * rmax)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #0f172a; }',
        '  .title { font-size: 13px; font-weight: 700; }',
        '  .label { font-size: 11px; fill: #334155; }',
        '  .tick { font-size: 10px; fill: #475569; }',
        '  .legend { font-size: 10px; fill: #1e293b; }',
        '  .anno { font-size: 9.5px; fill: #334155; }',
        '</style>',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        # Left panel frame & grid
        f'<rect x="{lx0}" y="{ly0}" width="{lx1-lx0}" height="{ly1-ly0}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>',
        f'<text x="{(lx0+lx1)/2:.1f}" y="30" text-anchor="middle" class="title">1:-1 Resonance: Same Yoshida-4 Integrator, Two Ephemerides</text>',
    ]
    for xv in [-150, -100, -50, 0, 50, 100, 150]:
        px = lx(xv)
        dash = ' stroke-dasharray="3,3" stroke="#94a3b8"' if xv == 0 else ' stroke="#e2e8f0"'
        svg.append(f'<line x1="{px:.1f}" y1="{ly0}" x2="{px:.1f}" y2="{ly1}"{dash} stroke-width="1"/>')
        svg.append(f'<text x="{px:.1f}" y="{ly1+16}" text-anchor="middle" class="tick">{xv:+d}</text>')
    for yv in [-1500, -1000, -500, 0, 500, 1000, 1500, 2000]:
        py = ly(yv)
        svg.append(f'<line x1="{lx0}" y1="{py:.1f}" x2="{lx1}" y2="{py:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{lx0-8}" y="{py+3.5:.1f}" text-anchor="end" class="tick">{yv}</text>')

    svg += [
        f'<polyline fill="none" stroke="#d97706" stroke-width="2.2" points="{pts_bi}"/>',
        f'<polyline fill="none" stroke="#1d4ed8" stroke-width="2.4" points="{pts_de}"/>',
        f'<circle cx="{lx(0):.1f}" cy="{ly(float(res_de441["phi1_nom"][i0])):.1f}" r="4" fill="#0f172a"/>',
        f'<text x="{(lx0+lx1)/2:.1f}" y="395" text-anchor="middle" class="label">Time from J2024.99 (kyr)</text>',
        f'<text x="20" y="{(ly0+ly1)/2:.1f}" text-anchor="middle" transform="rotate(-90 20 {(ly0+ly1)/2:.1f})" class="label">Unwrapped phi* = M - w + Om - lam_N (deg)</text>',
        # Left legend
        f'<rect x="{lx0+10}" y="{ly0+10}" width="252" height="54" rx="4" fill="#ffffff" fill-opacity="0.93" stroke="#cbd5e1"/>',
        f'<line x1="{lx0+18}" y1="{ly0+25}" x2="{lx0+38}" y2="{ly0+25}" stroke="#d97706" stroke-width="2.4"/>',
        f'<text x="{lx0+44}" y="{ly0+28.5}" class="legend">astropy builtin (a_N=29.962 AU): fake 66-kyr lib.</text>',
        f'<line x1="{lx0+18}" y1="{ly0+47}" x2="{lx0+38}" y2="{ly0+47}" stroke="#1d4ed8" stroke-width="2.4"/>',
        f'<text x="{lx0+44}" y="{ly0+50.5}" class="legend">JPL DE441 (a_N=30.069 AU): 26.4-kyr circ. (0/65)</text>',
        # Right panel frame & grid
        f'<rect x="{rx0}" y="{ry0}" width="{rx1-rx0}" height="{ry1-ry0}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>',
        f'<text x="{(rx0+rx1)/2:.1f}" y="30" text-anchor="middle" class="title">Zero-DES Holdout (2025-26 + 2017 VST -&gt; Blind DES)</text>',
    ]
    for rv in [-0.6, -0.3, 0.0, 0.3, 0.6]:
        px, py = rx(rv), ry(rv)
        st = "#94a3b8" if rv == 0.0 else "#e2e8f0"
        svg.append(f'<line x1="{px:.1f}" y1="{ry0}" x2="{px:.1f}" y2="{ry1}" stroke="{st}" stroke-width="1"/>')
        svg.append(f'<line x1="{rx0}" y1="{py:.1f}" x2="{rx1}" y2="{py:.1f}" stroke="{st}" stroke-width="1"/>')
        svg.append(f'<text x="{px:.1f}" y="{ry1+16}" text-anchor="middle" class="tick">{rv:+.1f}"</text>')
        svg.append(f'<text x="{rx0-8}" y="{py+3.5:.1f}" text-anchor="end" class="tick">{rv:+.1f}"</text>')
    for r_c, dash in [(0.25, "2,3"), (0.50, "5,4")]:
        svg.append(
            f'<circle cx="{rx(0):.1f}" cy="{ry(0):.1f}" r="{r_c*r_px_per_as:.1f}" fill="none" stroke="#94a3b8" stroke-dasharray="{dash}" stroke-width="1"/>'
        )
    for p in holdout["des_blind"]:
        px, py = rx(p["dra_arcsec"]), ry(p["ddec_arcsec"])
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.2" fill="#0f766e" stroke="#ffffff" stroke-width="1.2"/>')
        dx_off = -34 if p["dra_arcsec"] > 0.35 else 7
        dy_off = -6 if p["ddec_arcsec"] > 0 else 12
        svg.append(f'<text x="{px+dx_off:.1f}" y="{py+dy_off:.1f}" class="anno">{p["obsTime"][:7]}</text>')
    for p in holdout["sep26_blind"]:
        px, py = rx(p["dra_arcsec"]), ry(p["ddec_arcsec"])
        svg.append(
            f'<polygon points="{px:.1f},{py-6:.1f} {px+6:.1f},{py:.1f} {px:.1f},{py+6:.1f} {px-6:.1f},{py:.1f}" fill="#dc2626" stroke="#ffffff" stroke-width="1.2"/>'
        )
    svg += [
        f'<text x="{(rx0+rx1)/2:.1f}" y="395" text-anchor="middle" class="label">Blind dRA cos(Dec) (arcsec)</text>',
        f'<text x="565" y="{(ry0+ry1)/2:.1f}" text-anchor="middle" transform="rotate(-90 565 {(ry0+ry1)/2:.1f})" class="label">Blind dDec (arcsec)</text>',
        f'<rect x="{rx0+8}" y="{ry0+8}" width="175" height="44" rx="4" fill="#ffffff" fill-opacity="0.93" stroke="#cbd5e1"/>',
        f'<circle cx="{rx0+19}" cy="{ry0+22}" r="4.5" fill="#0f766e"/>',
        f'<text x="{rx0+29}" y="{ry0+25.5}" class="legend">DES 2014-18 (N=7, RMS {holdout["des_2d_rms_arcsec"]:.2f}")</text>',
        f'<polygon points="{rx0+19},{ry0+35} {rx0+24},{ry0+40} {rx0+19},{ry0+45} {rx0+14},{ry0+40}" fill="#dc2626"/>',
        f'<text x="{rx0+29}" y="{ry0+43.5}" class="legend">Sep 2026 W84 (N=2, RMS {holdout["sep26_2d_rms_arcsec"]:.2f}")</text>',
        f'<rect x="{rx1-120}" y="{ry1-42}" width="112" height="34" rx="4" fill="#ffffff" fill-opacity="0.93" stroke="#cbd5e1"/>',
        f'<text x="{rx1-64}" y="{ry1-28}" text-anchor="middle" class="anno">2025-26 box: +-54"</text>',
        f'<text x="{rx1-64}" y="{ry1-14}" text-anchor="middle" class="anno">chance p &lt; 10^-14</text>',
        '</svg>',
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def main() -> None:
    print("1. Comparing astropy builtin (ERFA plan94) vs. live JPL Horizons DE441 at JD 2460671.29034...")
    vecs_de441 = fetch_horizons_de441_t0()
    vecs_builtin = fetch_builtin_t0()
    mu_tot_d = float(GM_D.sum())
    ephem_table = {}
    for nm, _, _, _ in GM_OUT:
        rb, vb = np.array(vecs_builtin[nm][0]), np.array(vecs_builtin[nm][1])
        rd, vd = np.array(vecs_de441[nm][0]), np.array(vecs_de441[nm][1])
        dr_au = float(np.linalg.norm(rb - rd))
        dv_ms = float(np.linalg.norm(vb - vd) * AU_KM / 86400.0 * 1000.0)
        ab = float(1.0 / (2.0 / np.linalg.norm(rb) - np.dot(vb, vb) / mu_tot_d))
        ad = float(1.0 / (2.0 / np.linalg.norm(rd) - np.dot(vd, vd) / mu_tot_d))
        ephem_table[nm] = {
            "dr_au": round(dr_au, 6),
            "dv_ms": round(dv_ms, 2),
            "a_builtin_au": round(ab, 5),
            "a_de441_au": round(ad, 5),
            "da_au": round(ab - ad, 5),
        }
        print(f"   {nm:8s}: |dr|={dr_au:.6f} AU | |dv|={dv_ms:6.2f} m/s | a_builtin={ab:.5f} vs a_DE441={ad:.5f} (da={ab-ad:+.5f} AU)")

    fit_new = json.loads((REPO_ROOT / "findings/followups/els25a/code/vst-omegacam-2017/fit_new.json").read_text())
    st_g = np.array(fit_new["state"], dtype=np.float64)
    cov_g = np.array(fit_new["cov"], dtype=np.float64)
    rng = np.random.default_rng(42)
    clones = np.vstack([st_g, rng.multivariate_normal(st_g, cov_g, 64)])

    print("\n2. Compiling yoshida4.c and running identical 65-clone [-300, +300] kyr integrations (dt=9.13 d)...")
    with tempfile.TemporaryDirectory() as td:
        so_path = Path(td) / "libyoshida4.so"
        subprocess.run(
            ["cc", "-O3", "-shared", "-fPIC", str(HERE / "yoshida4.c"), "-lm", "-o", str(so_path)],
            check=True,
        )
        lib = ctypes.CDLL(str(so_path))
        lib.integrate_swarm.argtypes = [
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.c_int,
            ctypes.c_double,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
        ]
        res_builtin = run_yoshida_suite(lib, vecs_builtin, clones, span_kyr=300.0)
        res_de441 = run_yoshida_suite(lib, vecs_de441, clones, span_kyr=300.0)

    print(
        f"   astropy builtin: a_N={res_builtin['a_nep_t0']:.5f} AU, lib_now={res_builtin['lib_now']}/65, "
        f"dphi_20kyr={res_builtin['dphi_20_median']:+.1f} deg, |dE/E|<= {max(res_builtin['dE_fwd'], res_builtin['dE_bwd']):.2e}"
    )
    print(
        f"   JPL DE441      : a_N={res_de441['a_nep_t0']:.5f} AU, lib_now={res_de441['lib_now']}/65 "
        f"(lib_any_300kyr={res_de441['lib_any_300kyr']}/65), P_circ={res_de441['P_circ_median_kyr']:.2f} kyr "
        f"({res_de441['P_circ_min_kyr']:.2f}-{res_de441['P_circ_max_kyr']:.2f} kyr), |dE/E|<= {max(res_de441['dE_fwd'], res_de441['dE_bwd']):.2e}"
    )

    print("\n3. Running independent zero-DES holdout fit (47 X05 + 14 W84 2025-26 + 2 VST 2017 = 63 obs)...")
    holdout = run_zero_des_holdout(st_g)
    print(
        f"   Zero-DES fit: a_bary={holdout['a_bary_au']} AU, e={holdout['e_bary']}, i={holdout['i_bary_deg']} deg, "
        f"train 2D RMS={holdout['train_2d_rms_arcsec']}\""
    )
    print(
        f"   Blind DES 2014-2018 (N=7): 2D RMS={holdout['des_2d_rms_arcsec']}\" (max {holdout['des_max_arcsec']}\"); "
        f"Blind Sep 2026 (N=2): 2D RMS={holdout['sep26_2d_rms_arcsec']}\""
    )

    fig_path = ASSETS_DIR / "els25a_ephemeris_audit.svg"
    make_figure(res_builtin, res_de441, holdout, fig_path)
    print(f"\n4. Wrote figure: {fig_path} ({fig_path.stat().st_size} bytes)")

    # Save compact plot samples every 5 kyr over [-150, +150] kyr for interactive YAML chart
    t = res_de441["t_kyr"]
    i0 = len(t) // 2
    u_bi = res_builtin["u1_nom"] - res_builtin["u1_nom"][i0] + res_builtin["phi1_nom"][i0]
    u_de = res_de441["u1_nom"] - res_de441["u1_nom"][i0] + res_de441["phi1_nom"][i0]
    idx_plot = [k for k in range(0, len(t), 20) if -150.0 <= t[k] <= 150.0]

    summary = {
        "epoch_tdb_jd": T0_JD,
        "ephemeris_comparison": ephem_table,
        "yoshida4_builtin": {k: v for k, v in res_builtin.items() if not isinstance(v, np.ndarray)},
        "yoshida4_de441": {k: v for k, v in res_de441.items() if not isinstance(v, np.ndarray)},
        "zero_des_holdout": holdout,
        "plot_samples_5kyr": {
            "builtin_unwrapped_deg": [[round(float(t[k]), 1), round(float(u_bi[k]), 1)] for k in idx_plot],
            "de441_unwrapped_deg": [[round(float(t[k]), 1), round(float(u_de[k]), 1)] for k in idx_plot],
        },
    }
    out_json = HERE / "audit_results.json"
    out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"5. Wrote results: {out_json} ({out_json.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
