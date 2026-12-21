"""Fit the published positions in positions.csv. Run without arguments to verify the attached tables."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, get_body_barycentric, solar_system_ephemeris
from astropy.time import Time
from astropy.utils import iers
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_triangular
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
iers.conf.auto_download = False
iers.conf.auto_max_age = None

LOC_T09 = EarthLocation.from_geodetic(-155.4767 * u.deg, 19.8256 * u.deg, 4139.0 * u.m)  # Subaru T09
LOC_T14 = EarthLocation.from_geodetic(-155.4681 * u.deg, 19.8253 * u.deg, 4204.0 * u.m)  # CFHT T14

C_AUD = 173.14463267424
NAMES = ["sun", "mercury", "venus", "earth", "moon", "mars", "jupiter", "saturn", "uranus", "neptune"]
MU = 0.0002959122082855911 / np.array([
    1.0, 6023600.0, 408523.72, 332946.05, 27068700.0,
    3098703.59, 1047.34863, 3497.9018, 22902.98, 19412.24,
])
GM_SSB = float(MU.sum())
EPOCH = Time(57964.5265712037, format="mjd", scale="utc")


def build_ephem_spline(dt_min: float, dt_max: float):
    grid = np.arange(math.floor(dt_min) - 5.0, math.ceil(dt_max) + 6.0, 1.0)
    tg = Time(EPOCH.tdb.mjd + grid, format="mjd", scale="tdb")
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
    E_an = 2.0 * math.atan2(math.sqrt(max(0.0, 1.0 - e)) * math.sin(math.radians(nu) / 2.0),
                            math.sqrt(1.0 + e) * math.cos(math.radians(nu) / 2.0))
    M_an = math.degrees(E_an - e * math.sin(E_an)) % 360.0
    P_yr = 2 * math.pi * math.sqrt(a**3 / GM_SSB) / 365.25
    return {
        "r_bary_au": r, "a_au": a, "e": e, "q_au": q, "Q_au": Q,
        "i_deg": inc, "Omega_deg": Omega, "omega_deg": omega,
        "varpi_deg": (Omega + omega) % 360.0, "true_anom_deg": nu, "mean_anom_deg": M_an, "period_yr": P_yr,
    }


def make_obs_vectors(rows: list[dict]):
    t = Time([r["mid_mjd_utc"] for r in rows], format="mjd", scale="utc")
    dt = (t.tdb - EPOCH.tdb).to_value(u.day)
    obs = get_body_barycentric("earth", t).xyz.to_value(u.au).T.copy()
    for stn, loc in [("T09", LOC_T09), ("T14", LOC_T14)]:
        sel = np.array([r["stn"] == stn for r in rows])
        if np.any(sel):
            obs[sel] += loc.get_gcrs_posvel(t[sel])[0].xyz.to_value(u.au).T
    return dt, obs


def fit_subset(name: str, all_rows: list[dict], sel_mask: np.ndarray, ephem: CubicSpline):
    rows = [r for r, m in zip(all_rows, sel_mask) if m]
    dt_all, obs_all = make_obs_vectors(all_rows)
    dt = dt_all[sel_mask]
    obs = obs_all[sel_mask]
    target = np.array([[r["ra"], r["dec"]] for r in rows])
    target_all = np.array([[r["ra"], r["dec"]] for r in all_rows])

    # Build Cholesky covariance matrix (per-axis independent_err + shared night_err = 0.025" per site and UTC night)
    nights = np.array([r["night"] for r in rows])
    same = nights[:, None] == nights[None, :]
    err_ra = np.array([r["sig_ra"] for r in rows])
    err_de = np.array([r["sig_dec"] for r in rows])
    comm = np.array([r["sig_night"] for r in rows])
    L_ra = np.linalg.cholesky(np.diag(err_ra ** 2) + same * np.outer(comm, comm))
    L_de = np.linalg.cholesky(np.diag(err_de ** 2) + same * np.outer(comm, comm))

    start = np.array([57.4114, 0.5503, 0.4879, 0.0007827, 0.0029861, 0.0006895])
    scale = np.array([1e-3, 1e-3, 1e-3, 1e-6, 1e-6, 1e-6])

    def rhs(q, s):
        vec = ephem(q) - s[:3]
        acc = (MU / (vec ** 2).sum(axis=1) ** 1.5) @ vec
        return np.concatenate([s[3:], acc])

    def predict_at(s: np.ndarray, dt_q: np.ndarray, obs_q: np.ndarray):
        x = np.zeros_like(obs_q)
        for k, end in [(dt_q < 0.5, min(-1.0, float(dt_q.min()) - 2.0)),
                       (dt_q >= 0.5, max(1.0, float(dt_q.max()) + 2.0))]:
            if not np.any(k):
                continue
            sol = solve_ivp(rhs, [0.0, end], s, rtol=1e-12, atol=2e-15, dense_output=True, method="DOP853")
            if not sol.success:
                raise ValueError(sol.message)
            emit = dt_q[k].copy()
            for _ in range(4):
                x[k] = sol.sol(emit)[:3].T - obs_q[k]
                emit = dt_q[k] - np.linalg.norm(x[k], axis=1) / C_AUD
        ra = np.degrees(np.arctan2(x[:, 1], x[:, 0])) % 360.0
        dec = np.degrees(np.arctan2(x[:, 2], np.hypot(x[:, 0], x[:, 1])))
        return ra, dec

    def res_fn(z, weighted=True):
        s = start + z * scale
        ra_p, de_p = predict_at(s, dt, obs)
        dra = (((target[:, 0] - ra_p + 180.0) % 360.0) - 180.0) * np.cos(np.radians(target[:, 1])) * 3600.0
        dde = (target[:, 1] - de_p) * 3600.0
        if not weighted:
            return np.column_stack([dra, dde])
        w_ra = solve_triangular(L_ra, dra, lower=True)
        w_de = solve_triangular(L_de, dde, lower=True)
        return np.concatenate([w_ra, w_de])

    def jac_fn(z):
        h = 5e-4
        return np.column_stack([(res_fn(z + r) - res_fn(z - r)) / (2.0 * h) for r in h * np.eye(6)])

    sol = least_squares(res_fn, np.zeros(6), jac=jac_fn, x_scale="jac", ftol=1e-10, max_nfev=25)
    if not sol.success:
        raise ValueError(sol.message)
    s_best = start + sol.x * scale
    oc_fit = res_fn(sol.x, weighted=False)
    chi2 = float(np.sum(sol.fun ** 2))
    dof = 2 * len(rows) - 6
    rms_1d = float(np.sqrt(np.mean(oc_fit ** 2)))
    rms_2d = float(np.sqrt(np.mean(oc_fit[:, 0] ** 2 + oc_fit[:, 1] ** 2)))

    if sol.status <= 0 or np.linalg.matrix_rank(sol.jac) < 6:
        raise RuntimeError("Fit did not converge or is underconstrained")
    cov = np.linalg.inv(sol.jac.T @ sol.jac) * np.outer(scale, scale) * max(1., chi2 / dof)
    el = elements_from_state(s_best)
    el["n_deg_day"] = 360. / (el["period_yr"] * 365.25)
    # First-order element uncertainties. In particular, do not tighten them for low chi-square.
    steps = np.eye(6) * scale * 1e-4
    sigmas = {}
    for key in ("a_au", "q_au", "Q_au", "i_deg", "e"):
        grad = np.array([(elements_from_state(s_best + d)[key] - elements_from_state(s_best - d)[key])
                         / (2 * np.linalg.norm(d)) for d in steps])
        sigmas[key] = float(np.sqrt(grad @ cov @ grad))
    ra, de = predict_at(s_best, dt_all, obs_all)
    east = ((target_all[:, 0] - ra + 180.) % 360. - 180.) * np.cos(np.radians(target_all[:, 1]))
    oc = 3600. * np.column_stack((east, target_all[:, 1] - de))
    radial = np.linalg.norm(oc, axis=1)
    summary = dict(n_obs=len(rows), rms_1d_as=rms_1d, rms_2d_as=rms_2d, max_2d_as=float(radial[sel_mask].max()),
                   chi2=chi2, dof=dof, barycentric_elements_j2000_ecliptic=el, formal_sigma=sigmas,
                   state_icrs_au_au_day=s_best.tolist(), covariance_icrs_au_day=cov.tolist(),
                   excluded_radial_as={r["id"]: float(d) for r, d, include in zip(all_rows, radial, sel_mask) if not include})
    print(f"{name}: a={el['a_au']:.4f} +/- {sigmas['a_au']:.4f} AU, q={el['q_au']:.6f} AU, "
          f"RMS={rms_1d:.6f} arcsec/axis, chi2={chi2:.3f}/{dof}")
    return summary, oc


def read_positions(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        obs = list(csv.DictReader(f))
    if (len(obs) != 17 or len({o["obsSubID"] for o in obs}) != 17 or
            {o["stn"] for o in obs} != {"T09", "T14"}):
        raise ValueError("Unexpected observations")
    rows = [dict(id=o["obsSubID"], stn=o["stn"], night=o["obsTime_utc"][:10],
                 mid_mjd_utc=Time(o["obsTime_utc"], format="isot", scale="utc").mjd,
                 ra=float(o["ra_deg"]), dec=float(o["dec_deg"]), sig_ra=float(o["rmsRA_as"]),
                 sig_dec=float(o["rmsDec_as"]), sig_night=.025) for o in obs]
    return obs, rows


def make_table(obs, oc):
    data = []
    for o, (east, north) in zip(obs, oc):
        data.append(dict(obsSubID=o["obsSubID"], stn=o["stn"], obsTime_utc=o["obsTime_utc"],
                         ra_deg=o["ra_deg"], dec_deg=o["dec_deg"], rmsRA_as=o["rmsRA_as"], rmsDec_as=o["rmsDec_as"],
                         band=o["band"], mag_ps1_ab=o["mag_ps1_ab"], rmsMag=o["rmsMag"], exp_s=o["exp_s"],
                         seeing_as=o.get("seeing_as", ""), snr_from_logSNR=o["snr_from_logSNR"],
                         notes=o.get("notes", ""), oc_east_as=f"{east:+.6f}", oc_north_as=f"{north:+.6f}",
                         oc_radial_as=f"{math.hypot(east, north):.6f}", remarks=o.get("remarks", "")))
    return data


def check_inputs(obs):
    with (HERE / "input_exposures.csv").open(encoding="utf-8-sig", newline="") as f:
        frames = list(csv.DictReader(f))
    if len(frames) != 20 or len({r["frame"] for r in frames}) != 20:
        raise ValueError("Unexpected or reused input frames")
    for o in obs:
        group = [r for r in frames if r["obsSubID"] == o["obsSubID"]]
        expected = 2 if o["obsSubID"].endswith("_H1") else 3 if o["obsSubID"].endswith("_H2") else 1
        if len(group) != expected or (expected > 1) != (o.get("notes") == "K"):
            raise ValueError("Wrong grouping for " + o["obsSubID"])
        weights = [float(r["weight_fraction"]) for r in group]
        np.testing.assert_allclose(sum(weights), 1., atol=1e-7)
        np.testing.assert_allclose(sum(float(r["exp_s"]) for r in group), float(o["exp_s"]), atol=.02)
        mids = Time([r["frame_mid_utc"] for r in group], scale="utc")
        offsets = (mids - Time(o["obsTime_utc"], scale="utc")).to_value(u.s)
        np.testing.assert_allclose(np.dot(weights, offsets), 0., atol=.02)
    with (HERE / "may_tests.csv").open(encoding="utf-8-sig", newline="") as f:
        tests = {r["group"]: r for r in csv.DictReader(f)}
    for o in obs:
        if o.get("notes") == "K":
            t = tests["early" if o["obsSubID"].endswith("_H1") else "late"]
            np.testing.assert_allclose(float(t["snr"]), float(o["snr_from_logSNR"]), rtol=0., atol=.01)
            np.testing.assert_allclose([float(t["meas_ra"]), float(t["meas_dec"])],
                                       [float(o["ra_deg"]), float(o["dec_deg"])], rtol=0., atol=5.1e-8)

    return tests


def describe(obs, tests):
    out = {}
    for day in sorted({o["obsTime_utc"][:10] for o in obs}):
        night = [o for o in obs if o["obsTime_utc"].startswith(day)]
        a, b = night[0], night[-1]
        t = Time([a["obsTime_utc"], b["obsTime_utc"]], format="isot", scale="utc")
        dec = 0.5 * (float(b["dec_deg"]) + float(a["dec_deg"]))
        dra = (float(b["ra_deg"]) - float(a["ra_deg"])) * math.cos(math.radians(dec))
        dde = float(b["dec_deg"]) - float(a["dec_deg"])
        out[day] = dict(positions=len(night), span_min=float((t[1]-t[0]).to_value(u.min)),
                        first_to_last_as=3600*math.hypot(dra, dde))
    for k in ("early", "late", "all"):
        r = tests[k]
        print(f"{k} on 25 May 2020: recorded S/N {float(r['snr']):.2f}, "
              f"controls at least as strong {r['equal_or_higher']}/{r['controls']}")
    return out


def compare_values(v, other):
    if isinstance(v, dict):
        if v.keys() != other.keys():
            raise ValueError("Unexpected summary fields")
        for key in v:
            compare_values(v[key], other[key])
    elif isinstance(v, str):
        if v != other:
            raise ValueError(v)
    else:
        np.testing.assert_allclose(v, other, rtol=2e-5, atol=1e-5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate positions.csv and orbit_summary.json")
    parser.add_argument("--kernel", default="de440s", help="local de440s.bsp or Astropy kernel name")
    args = parser.parse_args()
    obs, rows = read_positions(HERE / "positions.csv")
    tests = check_inputs(obs)
    solar_system_ephemeris.set(args.kernel)
    times = np.array([r["mid_mjd_utc"] for r in rows]) - EPOCH.utc.mjd
    eph = build_ephem_spline(times.min(), times.max())
    summary = dict(object="HV17020", epoch_utc_mjd=float(EPOCH.utc.mjd), epoch_tdb_jd=float(EPOCH.tdb.jd),
                   arc_days_utc=float(np.ptp(times)), model="10 point masses, DE440s, TDB, topocentric light time",
                   nightly_shared_sigma_as=.025, nights=describe(obs, tests))
    full = np.ones(len(rows), dtype=bool)
    singles = np.array([o.get("notes") != "K" for o in obs])
    summary["fit_17"], oc = fit_subset("All 17", rows, full, eph)
    summary["fit_15"], _ = fit_subset("15 singles", rows, singles, eph)
    summary["omit_2006"], _ = fit_subset("Omit 2006", rows, np.array([r["night"][:4] != "2006" for r in rows]), eph)
    for key in ("fit_15", "omit_2006"):
        print(key, "excluded radial residuals (arcsec)", summary[key]["excluded_radial_as"])
    data = make_table(obs, oc)
    p, j = HERE / "positions.csv", HERE / "orbit_summary.json"
    if args.write:
        with p.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        j.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    else:
        with p.open(encoding="utf-8-sig", newline="") as f:
            saved = list(csv.DictReader(f))
        for expected, got in zip(data, saved, strict=True):
            for key, v in expected.items():
                if key.startswith("oc_"):
                    np.testing.assert_allclose(float(v), float(got[key]), rtol=0., atol=.00002)
                elif v != got[key]:
                    raise ValueError("Mismatch in " + key + " for " + expected["obsSubID"])
        compare_values(summary, json.loads(j.read_text(encoding="utf-8")))
        print("Verified 20 input-frame assignments, 17 position rows, fitted residuals and three orbital fits.")


if __name__ == "__main__":
    main()
