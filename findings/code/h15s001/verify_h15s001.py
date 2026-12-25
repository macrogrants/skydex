"""Fit the published positions in positions.csv. Run without arguments to verify the attached tables."""
from __future__ import annotations

import argparse
import csv
import json
import math
import warnings
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, SkyCoord, get_body_barycentric, solar_system_ephemeris
from astropy.time import Time
from astropy.utils import iers
from astropy.utils.exceptions import AstropyWarning
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_triangular
from scipy.stats import chi2 as chi2_dist

HERE = Path(__file__).resolve().parent
iers.conf.auto_download = False
iers.conf.auto_max_age = None
iers.conf.iers_degraded_accuracy = "ignore"
warnings.filterwarnings("ignore", message="Tried to get polar motions", category=AstropyWarning)

LOC_T09 = EarthLocation.from_geodetic(-155.4767 * u.deg, 19.8256 * u.deg, 4139.0 * u.m)  # Subaru T09
LOC_W84 = EarthLocation.from_geodetic(-70.80652 * u.deg, -30.16966 * u.deg, 2207.0 * u.m)  # Cerro Tololo-DECam W84

C_AUD = 173.14463267424
NAMES = ["sun", "mercury", "venus", "earth", "moon", "mars", "jupiter", "saturn", "uranus", "neptune"]
MU = 0.0002959122082855911 / np.array([
    1.0, 6023600.0, 408523.72, 332946.05, 27068700.0,
    3098703.59, 1047.34863, 3497.9018, 22902.98, 19412.24,
])
GM_SSB = float(MU.sum())
EPOCH_TDB = Time(57254.5940032851, format="mjd", scale="tdb")

STATE_INIT = np.array([
    42.22021759153354,
    28.64255327056388,
    -4.356933912200145,
    -0.0025628615822161868,
    0.0018636474980920493,
    0.00021659965174338083,
], dtype=np.float64)

FORECAST_DATES_UTC = [
    "2026-10-15T07:00:00Z", "2026-11-15T07:00:00Z", "2026-12-15T07:00:00Z",
    "2027-01-15T07:00:00Z", "2027-10-15T07:00:00Z", "2027-11-15T07:00:00Z",
    "2027-12-15T07:00:00Z", "2028-10-15T07:00:00Z", "2028-11-15T07:00:00Z",
]


def build_ephem_spline(dt_min: float, dt_max: float):
    grid = np.arange(math.floor(dt_min) - 10.0, math.ceil(dt_max) + 12.0, 2.0)
    tg = Time(EPOCH_TDB.mjd + grid, format="mjd", scale="tdb")
    pts = np.stack([get_body_barycentric(k, tg).xyz.to_value(u.au).T for k in NAMES], axis=1)
    return CubicSpline(grid, pts, axis=0)


def elements_from_state(s: np.ndarray) -> dict:
    x, v = s[:3], s[3:]
    r = float(np.linalg.norm(x))
    v2 = float(np.dot(v, v))
    h_v = np.cross(x, v)
    e_v = np.cross(v, h_v) / GM_SSB - x / r
    e = float(np.linalg.norm(e_v))
    a = 1.0 / (2.0 / r - v2 / GM_SSB)
    q = a * (1.0 - e)
    Q = a * (1.0 + e)
    eps = math.radians(23.4392911)
    ce, se = math.cos(eps), math.sin(eps)
    R = np.array([[1.0, 0.0, 0.0], [0.0, ce, se], [0.0, -se, ce]])
    re, ve = R @ x, R @ v
    he = np.cross(re, ve)
    ee = np.cross(ve, he) / GM_SSB - re / r
    inc = math.degrees(math.acos(np.clip(he[2] / np.linalg.norm(he), -1.0, 1.0)))
    n_v = np.array([-he[1], he[0], 0.0])
    nm = float(np.linalg.norm(n_v))
    Omega = math.degrees(math.atan2(n_v[1], n_v[0])) % 360.0
    omega = math.degrees(math.acos(np.clip(float(np.dot(n_v, ee)) / (nm * e), -1.0, 1.0)))
    if ee[2] < 0:
        omega = 360.0 - omega
    nu = math.degrees(math.acos(np.clip(float(np.dot(ee, re)) / (e * r), -1.0, 1.0)))
    if float(np.dot(re, ve)) < 0:
        nu = 360.0 - nu
    E_an = 2.0 * math.atan2(
        math.sqrt(max(0.0, 1.0 - e)) * math.sin(math.radians(nu) / 2.0),
        math.sqrt(1.0 + e) * math.cos(math.radians(nu) / 2.0),
    )
    M_an = math.degrees(E_an - e * math.sin(E_an)) % 360.0
    P_yr = 2.0 * math.pi * math.sqrt(a ** 3 / GM_SSB) / 365.25
    return {
        "r_bary_au": r, "a_au": a, "e": e, "q_au": q, "Q_au": Q,
        "i_deg": inc, "Omega_deg": Omega, "omega_deg": omega,
        "varpi_deg": (Omega + omega) % 360.0, "true_anom_deg": nu,
        "mean_anom_deg": M_an, "n_deg_day": 360.0 / (P_yr * 365.25), "period_yr": P_yr,
    }


def make_obs_vectors(rows: list[dict]):
    t = Time([r["mid_mjd_utc"] for r in rows], format="mjd", scale="utc")
    dt = (t.tdb - EPOCH_TDB).to_value(u.day)
    obs = get_body_barycentric("earth", t).xyz.to_value(u.au).T.copy()
    for stn, loc in [("T09", LOC_T09), ("W84", LOC_W84)]:
        sel = np.array([r["stn"] == stn for r in rows])
        if np.any(sel):
            obs[sel] += loc.get_gcrs_posvel(t[sel])[0].xyz.to_value(u.au).T
    return dt, obs


def predict_sky(s: np.ndarray, dt_q: np.ndarray, obs_q: np.ndarray, ephem: CubicSpline):
    def rhs(q, st):
        vec = ephem(q) - st[:3]
        acc = (MU / (vec ** 2).sum(axis=1) ** 1.5) @ vec
        return np.concatenate([st[3:], acc])

    x = np.zeros_like(obs_q)
    for k, end in [(dt_q < 0.0, min(-1.0, float(dt_q.min()) - 3.0)),
                   (dt_q >= 0.0, max(1.0, float(dt_q.max()) + 3.0))]:
        if not np.any(k):
            continue
        sol = solve_ivp(rhs, [0.0, end], s, rtol=1e-13, atol=1e-15, dense_output=True, method="DOP853")
        if not sol.success:
            raise ValueError(sol.message)
        emit = dt_q[k].copy()
        for _ in range(4):
            x[k] = sol.sol(emit)[:3].T - obs_q[k]
            emit = dt_q[k] - np.linalg.norm(x[k], axis=1) / C_AUD
    ra = np.degrees(np.arctan2(x[:, 1], x[:, 0])) % 360.0
    dec = np.degrees(np.arctan2(x[:, 2], np.hypot(x[:, 0], x[:, 1])))
    return ra, dec


def fit_subset(name: str, all_rows: list[dict], sel_mask: np.ndarray, ephem: CubicSpline,
               dt_all: np.ndarray, obs_all: np.ndarray, jac_all: np.ndarray, nom_all: np.ndarray,
               sig_night: float = 0.0, with_forecasts: bool = False):
    steps = np.array([1e-5, 1e-5, 1e-5, 1e-8, 1e-8, 1e-8])
    sc_all = np.c_[np.cos(np.radians(nom_all[:, 1])), np.ones(len(nom_all))] * 3600.0
    target_all = np.array([[r["ra"], r["dec"]] for r in all_rows])
    sig_all = np.array([[r["sig_ra"], r["sig_dec"]] for r in all_rows])
    nights_all = np.array([r["night"] for r in all_rows])

    inds = np.flatnonzero(sel_mask)
    sv = STATE_INIT.copy()
    J = jac_all[inds].reshape(-1, 6)
    same = (nights_all[inds, None] == nights_all[inds]).astype(float)
    C = np.diag(sig_all[inds].ravel() ** 2) + (sig_night ** 2) * np.kron(same, np.eye(2))
    L = np.linalg.cholesky(C)
    u_m, w_m, v_m = np.linalg.svd(solve_triangular(L, J, lower=True), full_matrices=False)

    def pred_as(s):
        ra_p, de_p = predict_sky(s, dt_all, obs_all, ephem)
        dra = (((ra_p - nom_all[:, 0] + 180.0) % 360.0) - 180.0) * sc_all[:, 0]
        dde = (de_p - nom_all[:, 1]) * 3600.0
        return np.column_stack([dra, dde])

    obs_as = np.column_stack([
        (((target_all[:, 0] - nom_all[:, 0] + 180.0) % 360.0) - 180.0) * sc_all[:, 0],
        (target_all[:, 1] - nom_all[:, 1]) * 3600.0,
    ])
    for _ in range(10):
        dif = obs_as - pred_as(sv)
        r = dif[inds].ravel()
        de = v_m.T @ ((u_m.T @ solve_triangular(L, r, lower=True)) / w_m)
        sv += de * steps
        if float(np.linalg.norm(de)) < 1e-6:
            break
    if float(np.linalg.norm(de)) >= 1e-3:
        raise RuntimeError(f"{name}: fit did not converge ({np.linalg.norm(de):.3e})")

    dif = obs_as - pred_as(sv)
    r_fit = dif[inds].ravel()
    w_res = solve_triangular(L, r_fit, lower=True)
    chi2 = float(np.sum(w_res ** 2))
    dof = 2 * len(inds) - 6
    rms_1d = float(np.sqrt(np.mean(dif[inds] ** 2)))
    rms_2d = float(np.sqrt(np.mean(np.sum(dif[inds] ** 2, axis=1))))
    radial = np.linalg.norm(dif, axis=1)

    M = v_m.T / w_m
    V_scaled = M @ M.T
    cov = V_scaled * np.outer(steps, steps)  # formal covariance without shrinking for chi2 < dof

    el = elements_from_state(sv)
    sigmas = {}
    for key in ("a_au", "q_au", "e", "Q_au", "i_deg", "Omega_deg", "omega_deg", "varpi_deg", "r_bary_au"):
        grad = np.array([(elements_from_state(sv + d)[key] - elements_from_state(sv - d)[key]) / 2.0
                         for d in np.diag(steps)])
        sigmas[key] = float(np.sqrt(grad @ V_scaled @ grad))

    excluded_radial = {r["id"]: float(d) for r, d, inc in zip(all_rows, radial, sel_mask) if not inc}

    # Joint holdout chi2 accounting for shared prediction covariance across all withheld positions
    hold_inds = np.flatnonzero(~sel_mask)
    holdout_joint = None
    if len(hold_inds) > 0:
        Jh = jac_all[hold_inds].reshape(-1, 6)
        same_h = (nights_all[hold_inds, None] == nights_all[hold_inds]).astype(float)
        Ch = Jh @ V_scaled @ Jh.T + np.diag(sig_all[hold_inds].ravel() ** 2) + (sig_night ** 2) * np.kron(same_h, np.eye(2))
        rh = dif[hold_inds].ravel()
        h_chi2 = float(rh @ np.linalg.solve(Ch, rh))
        h_dof = len(rh)
        holdout_joint = {
            "n_held": int(len(hold_inds)),
            "chi2": round(h_chi2, 4),
            "dof": int(h_dof),
            "p_value": round(float(chi2_dist.sf(h_chi2, h_dof)), 4),
            "max_radial_as": round(float(radial[hold_inds].max()), 4),
        }

    summary = {
        "n_obs": int(len(inds)),
        "nightly_shared_sigma_as": float(sig_night),
        "rms_1d_as": round(rms_1d, 6),
        "rms_2d_as": round(rms_2d, 6),
        "max_2d_as": round(float(radial[inds].max()), 6),
        "chi2": round(chi2, 4),
        "dof": int(dof),
        "barycentric_elements_j2000_ecliptic": el,
        "formal_sigma": sigmas,
        "state_icrs_au_au_day": sv.tolist(),
        "covariance_icrs_au_day": cov.tolist(),
        "excluded_radial_as": excluded_radial,
    }
    if holdout_joint is not None:
        summary["holdout_joint"] = holdout_joint

    if with_forecasts:
        fc_rows = [dict(stn="T09", mid_mjd_utc=Time(d, format="isot", scale="utc").mjd) for d in FORECAST_DATES_UTC]
        dt_fc, obs_fc = make_obs_vectors(fc_rows)
        ra_fc, de_fc = predict_sky(sv, dt_fc, obs_fc, ephem)
        sc_fc = np.c_[np.cos(np.radians(de_fc)), np.ones(len(fc_rows))] * 3600.0
        j_fc = []
        for d in np.diag(steps):
            rp1, dp1 = predict_sky(sv + d, dt_fc, obs_fc, ephem)
            rp2, dp2 = predict_sky(sv - d, dt_fc, obs_fc, ephem)
            j_fc.append(np.column_stack([
                (((rp1 - rp2 + 180.0) % 360.0) - 180.0) * sc_fc[:, 0] / 2.0,
                (dp1 - dp2) * 3600.0 / 2.0,
            ]))
        jac_fc = np.array(j_fc).transpose(1, 2, 0)
        def rhs_f(q, st):
            vec = ephem(q) - st[:3]
            acc = (MU / (vec ** 2).sum(axis=1) ** 1.5) @ vec
            return np.concatenate([st[3:], acc])
        sol_f = solve_ivp(rhs_f, [0.0, float(dt_fc.max()) + 5.0], sv, rtol=1e-13, atol=1e-15, dense_output=True, method="DOP853")
        t_fc = Time(FORECAST_DATES_UTC, format="isot", scale="utc")
        forecasts = []
        for idx, d_iso in enumerate(FORECAST_DATES_UTC):
            cov_xy = jac_fc[idx] @ V_scaled @ jac_fc[idx].T
            axes = np.sqrt(np.linalg.eigvalsh(cov_xy))[::-1]
            pos_b = sol_f.sol(float(dt_fc[idx]))[:3]
            sun = get_body_barycentric("sun", t_fc[idx]).xyz.to_value(u.au)
            ear = get_body_barycentric("earth", t_fc[idx]).xyz.to_value(u.au)
            r_hel = float(np.linalg.norm(pos_b - sun))
            delta = float(np.linalg.norm(pos_b - ear))
            alpha = math.degrees(math.acos(float(np.clip(np.dot(pos_b - sun, pos_b - ear) / (r_hel * delta), -1.0, 1.0))))
            sky_c = SkyCoord(ra=ra_fc[idx] * u.deg, dec=de_fc[idx] * u.deg, frame="icrs")
            forecasts.append({
                "utc": d_iso,
                "ra_deg": round(float(ra_fc[idx]), 6),
                "dec_deg": round(float(de_fc[idx]), 6),
                "ra_hms": sky_c.ra.to_string(unit=u.hour, sep=":", pad=True, precision=2),
                "dec_dms": sky_c.dec.to_string(unit=u.deg, sep=":", alwayssign=True, pad=True, precision=1),
                "major_1sig_as": round(float(axes[0]), 3),
                "minor_1sig_as": round(float(axes[1]), 3),
                "r_hel_au": round(r_hel, 3),
                "delta_au": round(delta, 3),
                "phase_deg": round(alpha, 2),
                "pred_r_mag": round(8.08 + 5.0 * math.log10(r_hel * delta) + 0.10 * alpha, 2),
            })
        summary["ephemeris_2026_2028_t09"] = forecasts

    print(f"{name}: a={el['a_au']:.4f} +/- {sigmas['a_au']:.4f} AU, q={el['q_au']:.5f} +/- {sigmas['q_au']:.5f} AU, "
          f"RMS={rms_1d:.5f} arcsec/axis, chi2={chi2:.2f}/{dof}")
    return summary, dif


def read_positions(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        obs = list(csv.DictReader(f))
    if len(obs) != 36 or len({o["obsSubID"] for o in obs}) != 36 or {o["stn"] for o in obs} != {"T09", "W84"}:
        raise ValueError(f"Unexpected observation table ({len(obs)} rows)")
    rows = [dict(
        id=o["obsSubID"], stn=o["stn"], night=o["obsTime_utc"][:10],
        mid_mjd_utc=Time(o["obsTime_utc"], format="isot", scale="utc").mjd,
        ra=float(o["ra_deg"]), dec=float(o["dec_deg"]),
        sig_ra=float(o["rmsRA_as"]), sig_dec=float(o["rmsDec_as"]),
    ) for o in obs]
    return obs, rows


def check_psv_matches_positions(obs: list[dict]):
    psv_path = HERE / "H15S001.psv"
    if not psv_path.is_file():
        raise ValueError("Missing H15S001.psv")
    psv_rows = []
    hdr = None
    for raw in psv_path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith(("#", "!")):
            continue
        cols = [c.strip() for c in s.split("|")]
        if cols[0] == "trkSub":
            hdr = cols
            continue
        if hdr is not None and len(cols) == len(hdr):
            psv_rows.append(dict(zip(hdr, cols)))
    if len(psv_rows) != len(obs):
        raise ValueError(f"PSV row count {len(psv_rows)} != positions.csv {len(obs)}")
    for o, p in zip(obs, psv_rows):
        if o["obsSubID"] != p["obsSubID"] or o["stn"] != p["stn"] or o["obsTime_utc"] != p["obsTime"]:
            raise ValueError(f"PSV mismatch on {o['obsSubID']}")
        np.testing.assert_allclose(float(o["ra_deg"]), float(p["ra"]), rtol=0.0, atol=1e-8)
        np.testing.assert_allclose(float(o["dec_deg"]), float(p["dec"]), rtol=0.0, atol=1e-8)


def check_inputs(obs: list[dict]):
    with (HERE / "input_exposures.csv").open(encoding="utf-8-sig", newline="") as f:
        frames = list(csv.DictReader(f))
    if len(frames) != 96 or len({(r["archive"], r["frame"]) for r in frames}) != 96:
        raise ValueError(f"Expected 96 distinct input exposures, found {len(frames)}")
    for o in obs:
        group = [r for r in frames if r["obsSubID"] == o["obsSubID"]]
        is_stack = o.get("notes") == "K"
        if (len(group) > 1) != is_stack or len(group) == 0:
            raise ValueError("Wrong exposure grouping for " + o["obsSubID"])
        weights = [float(r["weight_fraction"]) for r in group]
        np.testing.assert_allclose(sum(weights), 1.0, atol=1e-6)
        np.testing.assert_allclose(sum(float(r["exp_s"]) for r in group), float(o["exp_s"]), atol=0.05)
        mids = Time([r["frame_mid_utc"] for r in group], format="isot", scale="utc")
        offsets = (mids - Time(o["obsTime_utc"], format="isot", scale="utc")).to_value(u.s)
        np.testing.assert_allclose(float(np.dot(weights, offsets)), 0.0, atol=0.05)

    with (HERE / "stack_tests.csv").open(encoding="utf-8-sig", newline="") as f:
        tests = {r["obsSubID"]: r for r in csv.DictReader(f) if r["obsSubID"]}
    for o in obs:
        if o.get("notes") == "K":
            t = tests[o["obsSubID"]]
            np.testing.assert_allclose([float(t["meas_ra"]), float(t["meas_dec"])],
                                       [float(o["ra_deg"]), float(o["dec_deg"])], rtol=0.0, atol=5.1e-8)
    return tests


def describe_nights(obs: list[dict]):
    out = {}
    for day in sorted({o["obsTime_utc"][:10] for o in obs}):
        night = [o for o in obs if o["obsTime_utc"].startswith(day)]
        a, b = night[0], night[-1]
        t = Time([a["obsTime_utc"], b["obsTime_utc"]], format="isot", scale="utc")
        dec = 0.5 * (float(b["dec_deg"]) + float(a["dec_deg"]))
        dra = (float(b["ra_deg"]) - float(a["ra_deg"])) * math.cos(math.radians(dec))
        dde = float(b["dec_deg"]) - float(a["dec_deg"])
        out[day] = {
            "stn": a["stn"],
            "positions": len(night),
            "span_min": round(float((t[1] - t[0]).to_value(u.min)), 2),
            "first_to_last_as": round(3600.0 * math.hypot(dra, dde), 3),
        }
    return out


def make_table(obs: list[dict], oc: np.ndarray):
    data = []
    for o, (east, north) in zip(obs, oc):
        data.append({
            "obsSubID": o["obsSubID"], "stn": o["stn"], "obsTime_utc": o["obsTime_utc"],
            "ra_deg": o["ra_deg"], "dec_deg": o["dec_deg"],
            "rmsRA_as": o["rmsRA_as"], "rmsDec_as": o["rmsDec_as"],
            "band": o["band"], "mag_ps1_ab": o["mag_ps1_ab"], "rmsMag": o["rmsMag"],
            "exp_s": o["exp_s"], "seeing_as": o.get("seeing_as", ""),
            "snr_from_logSNR": o["snr_from_logSNR"], "notes": o.get("notes", ""),
            "oc_east_as": f"{east:+.6f}", "oc_north_as": f"{north:+.6f}",
            "oc_radial_as": f"{math.hypot(east, north):.6f}",
            "remarks": o.get("remarks", ""),
        })
    return data


def compare_values(v, other):
    if isinstance(v, dict):
        if v.keys() != other.keys():
            raise ValueError(f"Summary field mismatch: {set(v) ^ set(other)}")
        for key in v:
            compare_values(v[key], other[key])
    elif isinstance(v, list):
        if len(v) != len(other):
            raise ValueError("Summary list length mismatch")
        for a, b in zip(v, other):
            compare_values(a, b)
    elif isinstance(v, str):
        if v != other:
            raise ValueError(f"Mismatch: {v!r} != {other!r}")
    else:
        np.testing.assert_allclose(v, other, rtol=3e-5, atol=2e-5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate positions.csv and orbit_summary.json")
    parser.add_argument("--kernel", default="de440s", help="local de440s.bsp or Astropy kernel name")
    args = parser.parse_args()

    obs, rows = read_positions(HERE / "positions.csv")
    check_psv_matches_positions(obs)
    check_inputs(obs)

    solar_system_ephemeris.set(args.kernel)
    dt_all, obs_all = make_obs_vectors(rows)
    dt_fc_max = float((Time(FORECAST_DATES_UTC[-1], format="isot", scale="utc").tdb - EPOCH_TDB).to_value(u.day))
    eph = build_ephem_spline(min(float(dt_all.min()), -10.0), max(float(dt_all.max()), dt_fc_max) + 10.0)

    ra0, de0 = predict_sky(STATE_INIT, dt_all, obs_all, eph)
    nom_all = np.column_stack([ra0, de0])
    sc_all = np.c_[np.cos(np.radians(de0)), np.ones(len(rows))] * 3600.0
    steps = np.array([1e-5, 1e-5, 1e-5, 1e-8, 1e-8, 1e-8])
    j_cols = []
    for d in np.diag(steps):
        rp1, dp1 = predict_sky(STATE_INIT + d, dt_all, obs_all, eph)
        rp2, dp2 = predict_sky(STATE_INIT - d, dt_all, obs_all, eph)
        j_cols.append(np.column_stack([
            (((rp1 - rp2 + 180.0) % 360.0) - 180.0) * sc_all[:, 0] / 2.0,
            (dp1 - dp2) * 3600.0 / 2.0,
        ]))
    jac_all = np.array(j_cols).transpose(1, 2, 0)

    mjds = np.array([r["mid_mjd_utc"] for r in rows])
    summary = {
        "object": "H15S001",
        "internal_search_label": "HSC15SX_001",
        "epoch_tdb_mjd": float(EPOCH_TDB.mjd),
        "epoch_tdb_jd": float(EPOCH_TDB.jd),
        "arc_days_utc": round(float(np.ptp(mjds)), 4),
        "arc_years_utc": round(float(np.ptp(mjds) / 365.25), 5),
        "model": "10 point masses (Sun, 8 planets, Moon), DE440s, TDB, topocentric light time",
        "nights": describe_nights(obs),
    }

    full = np.ones(len(rows), dtype=bool)
    mask_3opp = np.array([r["night"][:4] != "2017" for r in rows])
    mask_subaru = np.array([r["stn"] == "T09" for r in rows])

    summary["fit_36_4opp"], oc_full = fit_subset("All 36 (2014-2017)", rows, full, eph, dt_all, obs_all, jac_all, nom_all, sig_night=0.0, with_forecasts=True)
    summary["fit_36_sens30mas"], _ = fit_subset("All 36 (+30 mas/night)", rows, full, eph, dt_all, obs_all, jac_all, nom_all, sig_night=0.030, with_forecasts=True)
    summary["fit_31_3opp"], _ = fit_subset("31 pos (2014-2016)", rows, mask_3opp, eph, dt_all, obs_all, jac_all, nom_all, sig_night=0.0, with_forecasts=False)
    summary["fit_26_subaru_only"], _ = fit_subset("26 Subaru (2014-2015)", rows, mask_subaru, eph, dt_all, obs_all, jac_all, nom_all, sig_night=0.0, with_forecasts=False)

    loo = {}
    for night_out in ("2016-08-25", "2016-09-22", "2017-10-14", "2017-11-14"):
        m = np.array([r["night"] != night_out for r in rows])
        sub_s, _ = fit_subset(f"Omit {night_out}", rows, m, eph, dt_all, obs_all, jac_all, nom_all, sig_night=0.0)
        loo[night_out] = {
            "holdout_joint": sub_s["holdout_joint"],
            "excluded_radial_as": sub_s["excluded_radial_as"],
        }
    summary["loo_w84_nights"] = loo

    data = make_table(obs, oc_full)
    p_csv, p_json = HERE / "positions.csv", HERE / "orbit_summary.json"
    if args.write:
        with p_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        p_json.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(f"Wrote {p_csv.name} and {p_json.name}.")
    else:
        with p_csv.open(encoding="utf-8-sig", newline="") as f:
            saved = list(csv.DictReader(f))
        for expected, got in zip(data, saved, strict=True):
            for key, v in expected.items():
                if key.startswith("oc_"):
                    np.testing.assert_allclose(float(v), float(got[key]), rtol=0.0, atol=2e-5)
                elif v != got[key]:
                    raise ValueError(f"Mismatch in {key} for {expected['obsSubID']}")
        compare_values(summary, json.loads(p_json.read_text(encoding="utf-8")))
        print("Verified H15S001.psv, 96 input-frame assignments, 36 position rows, fitted residuals, 4 orbital fits and 4 LOO night holdouts.")


if __name__ == "__main__":
    main()
