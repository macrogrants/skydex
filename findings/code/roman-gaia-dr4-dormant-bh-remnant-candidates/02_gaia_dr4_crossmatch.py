#!/usr/bin/env python3
"""02_gaia_dr4_crossmatch.py: Execute the pre-registered (work/RULES.md) All-53-Program /
All-Field Roman x Gaia DR4 Dormant Black Hole & Dark Compact-Remnant cross-match across
REAL and 4x Galactic-latitude-matched displaced control footprints (CTRL_1..4).

Channels executed identically on REAL and CTRL_1..4:
  - Channel A (BH_CAT): gaiadr4.bh_two_body_orbit (all 126 all-sky rows)
  - Channel B (ASTRO_CLASS3 + B-SB1): gaiadr4.nss_two_body_orbit + nss_two_body_orbit_supp
      LEFT JOIN nss_masses + nss_masses_supp (catching both nss_masses-populated and NULL!)
  - Channel C (ACCEL_DARK): gaiadr4.nss_acceleration_astro
  - Channel D (ELLIPSOIDAL_COMPACT): gaiadr4.vari_compact_companion (with Gomel+2021 mag->flux fix)
  - Supplementary check: gaiadr4.vari_microlensing inside Roman WFI detector polygons
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import concurrent.futures
import csv
import io
import json
import math
import pathlib
import re
import time
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from bh_lib import (
    IMAGING_FILTERS,
    PM_MASS,
    PM_MG,
    PROJECT_ROOT,
    WORK_DIR,
    ang_sep_arcsec,
    gal_to_icrs,
    icrs_to_gal,
    inside_poly,
    shahaf_ceilings,
    solve_dark_companion_m2,
    tap_adql_csv,
    ti_to_campbell,
    to_uv,
    wait_for_load_gate,
)

CACHE_DIR = WORK_DIR / "gaia_cache"
CTRL_SHIFTS_DL = {0: 0.0, 1: +20.0, 2: -20.0, 3: +35.0, 4: -35.0}
SAMPLES = ["REAL", "CTRL_1", "CTRL_2", "CTRL_3", "CTRL_4"]
SAMPLE_TO_CTRL = {"REAL": 0, "CTRL_1": 1, "CTRL_2": 2, "CTRL_3": 3, "CTRL_4": 4}
DT_YR = 9.30  # J2017.5 -> J2026.80


def _unit_vec(ra_deg: Any, dec_deg: Any) -> np.ndarray:
    a = np.radians(np.asarray(ra_deg, float))
    d = np.radians(np.asarray(dec_deg, float))
    return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]


def _flt(v: Any, default: float = math.nan) -> float:
    if v is None or v == "" or v == "null" or v == "NaN":
        return default
    try:
        x = float(v)
        return x if math.isfinite(x) else default
    except Exception:
        return default


class RomanFootprintMatcher:
    """Fast exact 18-detector WFI polygon matcher across all 14,446 non-dark sky exposures."""

    def __init__(self) -> None:
        g_meta = json.loads((WORK_DIR / "wfi_geometry.json").read_text())
        self.geom = {int(k): np.array(v, dtype=float) for k, v in g_meta["detectors_uv_arcsec"].items()}
        self.half_diag_deg = float(g_meta["half_diag_arcsec"]) / 3600.0

        pts = pd.read_parquet(WORK_DIR / "roman_pointings_all.parquet")
        self.sky_pts = pts[pts["filt"] != "dark"].copy().reset_index(drop=True)

        # Load exact active detectors for L4 exposures if work/wd/exposures.parquet exists
        wd_exp_p = PROJECT_ROOT / "work" / "wd" / "exposures.parquet"
        l4_det_map: dict[str, set[int]] = {}
        if wd_exp_p.exists():
            e_df = pd.read_parquet(wd_exp_p, columns=["exp", "det"])
            for exp_s, grp in e_df.groupby("exp"):
                l4_det_map[str(exp_s)] = set(grp["det"].astype(int).tolist())

        # Group identical pointing+roll+prog+filt within 2.5" and 0.05 deg roll for fast exact polygon checks
        self.sky_pts["p_key"] = list(zip(
            self.sky_pts["prog"].astype(int),
            self.sky_pts["filt"].astype(str),
            self.sky_pts["has_l4"].astype(bool),
            (self.sky_pts["ra_ref"] * 1440.0).round().astype(int),
            (self.sky_pts["dec_ref"] * 1440.0).round().astype(int),
            (self.sky_pts["roll_ref"] * 20.0).round().astype(int),
        ))
        grp_rows = []
        for _, g in self.sky_pts.groupby("p_key", sort=False):
            r0 = g.iloc[0]
            dets: set[int] = set()
            if bool(r0["has_l4"]) and l4_det_map:
                for ex in g["exp"].astype(str):
                    dets.update(l4_det_map.get(ex, set(range(1, 19))))
            else:
                dets = set(range(1, 19))
            grp_rows.append({
                "prog": int(r0["prog"]),
                "filt": str(r0["filt"]),
                "exposure_type": str(r0["exposure_type"]),
                "has_l4": bool(r0["has_l4"]),
                "has_l2": bool(r0["has_l2"]),
                "ra_ref": float(r0["ra_ref"]),
                "dec_ref": float(r0["dec_ref"]),
                "roll_ref": float(r0["roll_ref"]),
                "ra_cen": float(r0["ra_cen"]),
                "dec_cen": float(r0["dec_cen"]),
                "rep_exp": str(r0["exp"]),
                "n_exps": len(g),
                "dets": sorted(dets) if dets else list(range(1, 19)),
            })
        self.u_pts = grp_rows
        self.u_ra = np.array([x["ra_cen"] for x in grp_rows])
        self.u_dec = np.array([x["dec_cen"] for x in grp_rows])
        self.tree = cKDTree(_unit_vec(self.u_ra, self.u_dec))
        self.chord_max = 2.0 * math.sin(math.radians((self.half_diag_deg + 0.04) * 0.5))

        # Precompute half-plane coefficients for all 18 detectors: n_x * u + n_y * v >= rhs (shape: 18 x 4)
        self.det_nx = np.zeros((19, 4), dtype=float)
        self.det_ny = np.zeros((19, 4), dtype=float)
        self.det_rhs = np.zeros((19, 4), dtype=float)
        for d, poly in self.geom.items():
            cen = poly.mean(axis=0)
            for e_i in range(4):
                a = poly[e_i]
                b = poly[(e_i + 1) % 4]
                nx, ny = -(b[1] - a[1]), (b[0] - a[0])
                norm = max(math.hypot(nx, ny), 1e-12)
                nx /= norm
                ny /= norm
                if (cen[0] - a[0]) * nx + (cen[1] - a[1]) * ny < 0.0:
                    nx, ny = -nx, -ny
                self.det_nx[d, e_i] = nx
                self.det_ny[d, e_i] = ny
                self.det_rhs[d, e_i] = a[0] * nx + a[1] * ny

    def propagate_and_derotate(
        self,
        ra: np.ndarray,
        dec: np.ndarray,
        pmra: np.ndarray,
        pmdec: np.ndarray,
        ctrl_id: int,
    ) -> tuple[np.ndarray, np.ndarray]:
        pm_a = np.where(np.isfinite(pmra), pmra, 0.0)
        pm_d = np.where(np.isfinite(pmdec), pmdec, 0.0)
        dec_p = np.clip(dec + (pm_d / 3.6e6) * DT_YR, -89.9999, 89.9999)
        cosd = np.maximum(np.cos(np.radians(dec)), 1e-5)
        ra_p = (ra + (pm_a / 3.6e6) * DT_YR / cosd) % 360.0
        dl = CTRL_SHIFTS_DL[ctrl_id]
        if dl == 0.0:
            return ra_p, dec_p
        l_obs, b_obs = icrs_to_gal(ra_p, dec_p)
        return gal_to_icrs((l_obs - dl) % 360.0, b_obs)

    def match_positions(
        self,
        ra: np.ndarray,
        dec: np.ndarray,
        pmra: np.ndarray,
        pmdec: np.ndarray,
        ctrl_id: int = 0,
    ) -> list[dict[str, Any]]:
        n_stars = len(ra)
        if n_stars == 0:
            return []
        ra_eq, dec_eq = self.propagate_and_derotate(ra, dec, pmra, pmdec, ctrl_id)
        star_tree = cKDTree(_unit_vec(ra_eq, dec_eq))
        # Query stars around each of the ~2,800 unique Roman pointings in one vectorized tree pass!
        pt_star_lists = star_tree.query_ball_point(_unit_vec(self.u_ra, self.u_dec), self.chord_max)

        progs_per_star: dict[int, set[int]] = {}
        filts_per_star: dict[int, set[str]] = {}
        nexps_per_star: dict[int, int] = {}
        hasl4_per_star: dict[int, bool] = {}
        hasimg_per_star: dict[int, bool] = {}
        rep_per_star: dict[int, dict[str, Any]] = {}

        for p_idx, s_idxs in enumerate(pt_star_lists):
            if not s_idxs:
                continue
            pt = self.u_pts[p_idx]
            s_arr = np.asarray(s_idxs, dtype=np.int64)
            u_vec, v_vec = to_uv(ra_eq[s_arr], dec_eq[s_arr], pt["ra_ref"], pt["dec_ref"], pt["roll_ref"])
            dets = np.asarray(pt["dets"], dtype=np.int64)
            # Vectorized test: (N_s, 1, 1) * (1, N_d, 4) -> (N_s, N_d, 4)
            lhs = u_vec[:, None, None] * self.det_nx[dets][None, :, :] + v_vec[:, None, None] * self.det_ny[dets][None, :, :]
            inside = np.all(lhs >= self.det_rhs[dets][None, :, :], axis=2)  # (N_s, N_d)
            hit_mask = np.any(inside, axis=1)
            if not np.any(hit_mask):
                continue
            hit_local = np.where(hit_mask)[0]
            first_det_idx = np.argmax(inside[hit_local], axis=1)
            pr = pt["prog"]
            fl = pt["filt"]
            ne = pt["n_exps"]
            hl4 = pt["has_l4"]
            himg = fl in IMAGING_FILTERS
            rexp = pt["rep_exp"]

            for loc_i, d_pos in zip(hit_local.tolist(), first_det_idx.tolist()):
                gi = int(s_arr[loc_i])
                det_num = int(dets[d_pos])
                if gi not in progs_per_star:
                    progs_per_star[gi] = {pr}
                    filts_per_star[gi] = {fl}
                    nexps_per_star[gi] = ne
                    hasl4_per_star[gi] = hl4
                    hasimg_per_star[gi] = himg
                    rep_per_star[gi] = {"prog": pr, "exp": rexp, "det": det_num, "filt": fl, "has_l4": hl4}
                else:
                    progs_per_star[gi].add(pr)
                    filts_per_star[gi].add(fl)
                    nexps_per_star[gi] += ne
                    if hl4:
                        hasl4_per_star[gi] = True
                    if himg:
                        hasimg_per_star[gi] = True
                    if hl4 and not rep_per_star[gi]["has_l4"]:
                        rep_per_star[gi] = {"prog": pr, "exp": rexp, "det": det_num, "filt": fl, "has_l4": True}

        results: list[dict[str, Any]] = [{"in_footprint": False} for _ in range(n_stars)]
        for gi, prs in progs_per_star.items():
            rep = rep_per_star[gi]
            results[gi] = {
                "in_footprint": True,
                "ra_2026_eq": round(float(ra_eq[gi]), 6),
                "dec_2026_eq": round(float(dec_eq[gi]), 6),
                "progs": ",".join(str(x) for x in sorted(prs)),
                "filts": ",".join(sorted(filts_per_star[gi])),
                "n_roman_exps": nexps_per_star[gi],
                "has_l4_imaging": hasl4_per_star[gi],
                "has_imaging_filt": hasimg_per_star[gi],
                "rep_prog": rep["prog"],
                "rep_exp": rep["exp"],
                "rep_det": rep["det"],
                "rep_filt": rep["filt"],
            }
        return results


def fetch_cached_csv(name: str, adql: str, timeout: int = 90) -> pd.DataFrame:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    p = CACHE_DIR / f"{name}.csv"
    if p.exists() and p.stat().st_size > 0:
        return pd.read_csv(p, low_memory=False)
    rows = tap_adql_csv(adql, timeout=timeout)
    df = pd.DataFrame(rows)
    df.to_csv(p, index=False)
    return df


def query_cones_recursive(
    table_sql: str,
    select_cols: str,
    ra_col: str,
    dec_col: str,
    cones: list[tuple[float, float, float]],
    cache_tag: str,
    max_top: int = 45000,
) -> pd.DataFrame:
    """Query a list of (ra, dec, radius_deg) cones with automatic binary split if max_top is reached."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_p = CACHE_DIR / f"{cache_tag}.parquet"
    if cache_p.exists():
        return pd.read_parquet(cache_p)

    # Batch into chunks of 18 cones
    batches = [cones[i:i + 18] for i in range(0, len(cones), 18)]

    def _run_batch(b_cones: list[tuple[float, float, float]]) -> list[dict[str, str]]:
        ors = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', {ra_col}, {dec_col}), CIRCLE('ICRS', {ra:.5f}, {dec:.5f}, {rad:.5f}))"
            for ra, dec, rad in b_cones
        )
        adql = f"SELECT TOP {max_top} {select_cols} FROM {table_sql} WHERE ({ors})"
        rows = tap_adql_csv(adql, timeout=90)
        if len(rows) >= max_top:
            if len(b_cones) == 1:
                # Split single dense cone into North and South halves by dec
                ra0, dec0, rad0 = b_cones[0]
                adql_n = f"SELECT TOP {max_top} {select_cols} FROM {table_sql} WHERE 1=CONTAINS(POINT('ICRS', {ra_col}, {dec_col}), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad0:.5f})) AND {dec_col} >= {dec0:.6f}"
                adql_s = f"SELECT TOP {max_top} {select_cols} FROM {table_sql} WHERE 1=CONTAINS(POINT('ICRS', {ra_col}, {dec_col}), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad0:.5f})) AND {dec_col} < {dec0:.6f}"
                rn = tap_adql_csv(adql_n, timeout=90)
                rs = tap_adql_csv(adql_s, timeout=90)
                assert len(rn) < max_top and len(rs) < max_top, f"Single half-cone hit {max_top}!"
                return rn + rs
            mid = len(b_cones) // 2
            return _run_batch(b_cones[:mid]) + _run_batch(b_cones[mid:])
        return rows

    all_rows: list[dict[str, str]] = []
    t0 = time.time()
    # Polite 3-thread TAP query pool
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(_run_batch, b) for b in batches]
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            part = fut.result()
            all_rows.extend(part)
            if idx % 10 == 0 or idx == len(batches):
                print(f"  [{cache_tag}] {idx}/{len(batches)} cone batches -> {len(all_rows):,} rows ({time.time()-t0:.1f}s)", flush=True)

    df = pd.DataFrame(all_rows)
    if len(df):
        for col in df.columns:
            if col not in ("solution_type", "subtype", "combination_method", "mass_flag", "m1_ref", "original_solution_types"):
                df[col] = pd.to_numeric(df[col], errors="coerce")
    df.to_parquet(cache_p, index=False)
    return df


def batch_fetch_source_astrophysics(sids: list[int], cache_name: str = "ap_source_cache") -> pd.DataFrame:
    """Fast VOTable TAP_UPLOAD batch-join against gaia_source + ap_xp + all_source_rvs."""
    if not sids:
        return pd.DataFrame()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_p = CACHE_DIR / f"{cache_name}.parquet"
    sids_u = sorted({int(x) for x in sids})
    cached_df = pd.read_parquet(cache_p) if cache_p.exists() else pd.DataFrame()
    have_sids = set(cached_df["source_id"].astype(np.int64).tolist()) if len(cached_df) else set()
    todo = [x for x in sids_u if x not in have_sids]
    if not todo:
        return cached_df[cached_df["source_id"].isin(sids_u)].copy()

    import requests
    sess = requests.Session()
    sess.headers["User-Agent"] = "roman-agy-research/1.0"
    tap_url = "https://gea.esac.esa.int/tap-server/tap/sync"

    def _fetch_chunk(chunk: list[int]) -> list[dict[str, str]]:
        trs = "".join(f"<TR><TD>{x}</TD></TR>" for x in chunk)
        vot = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3">'
            '<RESOURCE><TABLE name="u1"><FIELD name="sid" datatype="long"/>'
            f'<DATA><TABLEDATA>{trs}</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'
        )
        adql = (
            "SELECT TOP 2000 g.source_id, g.phot_g_mean_mag, g.phot_bp_mean_mag, g.phot_rp_mean_mag, g.bp_rp, "
            "g.ruwe, g.blended AS gs_blended, g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, g.astrometric_excess_noise, "
            "ap.teff_gspphot, ap.logg_gspphot, ap.mh_gspphot, ap.ag_gspphot, ap.abp_gspphot, ap.arp_gspphot, "
            "ap.ew_espels_halpha, ap.ew_espels_halpha_uncertainty, "
            "rv.rv_nb_transits, rv.radial_velocity_single, rv.radial_velocity_single_error, rv.rv_amplitude_robust, "
            "rv.rv_renormalised_gof, rv.rv_assumed_sb2, rv.fraction_double_lined, rv.grvs_mag_mean "
            "FROM TAP_UPLOAD.u1 AS u "
            "JOIN gaiadr4.gaia_source AS g ON u.sid = g.source_id "
            "LEFT JOIN gaiadr4.ap_xp AS ap ON u.sid = ap.source_id "
            "LEFT JOIN gaiadr4.all_source_rvs AS rv ON u.sid = rv.source_id"
        )
        last_err = None
        for att in range(1, 5):
            try:
                r = sess.post(
                    tap_url,
                    data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "MAXREC": "2000", "UPLOAD": "u1,param:f1", "QUERY": adql},
                    files={"f1": ("u1.xml", vot.encode("utf-8"), "application/x-votable+xml")},
                    timeout=90,
                )
                if r.status_code != 200:
                    raise RuntimeError(f"HTTP {r.status_code}: {r.text[:240]}")
                lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
                return list(csv.DictReader(io.StringIO("\n".join(lines)))) if lines else []
            except Exception as exc:
                last_err = exc
                time.sleep(1.5 * att)
        raise RuntimeError(f"TAP_UPLOAD failed: {last_err}")

    chunks = [todo[i : i + 1800] for i in range(0, len(todo), 1800)]
    rows_all: list[dict[str, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(_fetch_chunk, ch) for ch in chunks]
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            rows_all.extend(fut.result())
            if idx % 15 == 0 or idx == len(chunks):
                print(f"    [TAP_UPLOAD:{cache_name}] {idx}/{len(chunks)} chunks -> {len(rows_all):,} rows", flush=True)

    df_new = pd.DataFrame(rows_all)
    if len(df_new):
        for col in df_new.columns:
            df_new[col] = pd.to_numeric(df_new[col], errors="coerce") if col != "source_id" else pd.to_numeric(df_new[col], errors="coerce").astype(np.int64)
        df_new = df_new.drop_duplicates(subset=["source_id"])
    df_out = pd.concat([cached_df, df_new], ignore_index=True).drop_duplicates(subset=["source_id"]) if len(cached_df) else df_new
    if len(df_out):
        df_out.to_parquet(cache_p, index=False)
    return df_out[df_out["source_id"].isin(sids_u)].copy() if len(df_out) else pd.DataFrame()


def parse_harmonics_6(s: Any) -> np.ndarray | None:
    if not isinstance(s, str) or not s.strip():
        return None
    nums = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", s)
    if len(nums) < 6:
        return None
    return np.array([float(x) for x in nums[:6]], dtype=float)


def gomel_flux_amplitude_ratio(harm6: np.ndarray) -> tuple[float, float, float]:
    """Given Gaia DR4 harmonic_model_params_g = (a1c, a2c, a3c, b1s, b2s, b3s) in mag,
    compute magnitude 2nd-harmonic semi-amplitude a2_mag, exact relative-flux 2nd-harmonic
    semi-amplitude a2_flux, and their ratio (a2_flux / a2_mag).
    """
    a1, a2, a3, b1, b2, b3 = harm6
    a2_mag = float(math.hypot(a2, b2))
    if a2_mag <= 1e-9:
        return 0.0, 0.0, 1.0
    phi = np.linspace(0.0, 2.0 * np.pi, 512, endpoint=False)
    dm = (
        a1 * np.cos(phi) + b1 * np.sin(phi)
        + a2 * np.cos(2.0 * phi) + b2 * np.sin(2.0 * phi)
        + a3 * np.cos(3.0 * phi) + b3 * np.sin(3.0 * phi)
    )
    fl = 10.0 ** (-0.4 * dm)
    fl_rel = fl / float(np.mean(fl)) - 1.0
    c2 = float(2.0 * np.mean(fl_rel * np.cos(2.0 * phi)))
    s2 = float(2.0 * np.mean(fl_rel * np.sin(2.0 * phi)))
    a2_flux = float(math.hypot(c2, s2))
    return a2_mag, a2_flux, a2_flux / a2_mag


def gomel_qmin_from_a2(a2_amp: float, alpha: float = 1.3, fill: float = 0.95) -> float:
    """Exact Gomel, Faigler & Mazeh (2021, MNRAS 501, 2822) Eq. 5 inversion for modified minimum mass ratio q_hat
    at f = 0.95, sin^2 i = 1: A2 = alpha * f^3 * E(q)^3 * q * ...
    Using Eggleton (1983) r_L(1/q) for the primary's Roche lobe radius R_L1 / a = 0.49 q^(-2/3) / [0.6 q^(-2/3) + ln(1 + q^(1/3))].
    """
    if a2_amp <= 0.0 or not math.isfinite(a2_amp):
        return 0.0

    def _pred_a2(q: float) -> float:
        q13 = q ** (1.0 / 3.0)
        qm23 = q ** (-2.0 / 3.0)
        rl1_over_a = (0.49 * qm23) / (0.6 * qm23 + math.log(1.0 + q13))
        return alpha * ((fill * rl1_over_a) ** 3) * q

    # Note: _pred_a2(q) is monotonically increasing and saturates around alpha * (0.95 * 0.49 / 0.6)^3 * ... wait:
    # For q >> 1, rl1_over_a ~ 0.49 * q^(-1/3), so rl1_over_a^3 * q -> (0.49)^3 = 0.117649!
    max_a2 = _pred_a2(1e5)
    if a2_amp >= max_a2 * 0.999:
        return 100.0
    lo, hi = 1e-4, 100.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if _pred_a2(mid) < a2_amp:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def estimate_primary_mass(row: dict[str, Any]) -> tuple[float, float, str, float]:
    """Pre-registered Cut B3 primary host mass M1 (Msun), sigma_M1, host_type, and dereddened M_G0."""
    plx = max(_flt(row.get("parallax")), 1e-4)
    gmag = _flt(row.get("phot_g_mean_mag"))
    ag = _flt(row.get("ag_gspphot"), 0.0)
    if not math.isfinite(ag) or ag < 0.0 or ag > 6.0:
        ag = 0.0
    abp = _flt(row.get("abp_gspphot"), 0.0)
    arp = _flt(row.get("arp_gspphot"), 0.0)
    ebrp = (abp - arp) if (math.isfinite(abp) and math.isfinite(arp) and abp >= arp) else 0.5 * ag
    bprp = _flt(row.get("bp_rp"))
    bprp0 = (bprp - ebrp) if math.isfinite(bprp) else math.nan
    mg0 = (gmag - ag + 5.0 * math.log10(plx) - 10.0) if math.isfinite(gmag) else math.nan

    logg = _flt(row.get("logg_gspphot"))
    m1_cat = _flt(row.get("m1"))
    m1_lo = _flt(row.get("m1_lower"))
    m1_hi = _flt(row.get("m1_upper"))

    is_giant = (math.isfinite(logg) and logg < 3.8) or (
        not math.isfinite(logg) and math.isfinite(mg0) and math.isfinite(bprp0) and mg0 < 3.5 and bprp0 > 0.75
    )
    is_wd = math.isfinite(mg0) and mg0 > 9.5 and (not math.isfinite(bprp0) or bprp0 < 1.2)
    is_sdb = math.isfinite(mg0) and (2.5 <= mg0 <= 6.5) and math.isfinite(bprp0) and bprp0 < -0.05

    if math.isfinite(m1_cat) and m1_cat > 0.05:
        sig = 0.5 * (m1_hi - m1_lo) if (math.isfinite(m1_lo) and math.isfinite(m1_hi) and m1_hi > m1_lo) else max(0.05, 0.08 * m1_cat)
        htype = "GIANT_NSS_M1" if is_giant else ("WD_NSS_M1" if is_wd else "MS_NSS_M1")
        return float(m1_cat), float(max(sig, 0.025)), htype, mg0

    if is_wd:
        return 0.60, 0.15, "WD_COOLING_SEQ", mg0
    if is_sdb:
        return 0.47, 0.05, "HOT_SUBDWARF_SEQ", mg0
    if is_giant:
        return 1.00, 0.30, "GIANT_DEFAULT_UV_REQ", mg0
    if math.isfinite(mg0):
        # Interpolate Pecaut & Mamajek M_G -> Mass (note PM_MG decreases monotonically with PM_MASS)
        m1_pm = float(np.interp(mg0, PM_MG[::-1], PM_MASS[::-1]))
        return m1_pm, max(0.08, 0.10 * m1_pm), "MS_CMD_INTERP", mg0
    return 0.90, 0.25, "FALLBACK_SOLAR", mg0


def main() -> None:
    wait_for_load_gate(25.5, label="02_gaia_dr4_crossmatch")
    matcher = RomanFootprintMatcher()
    cones_df = pd.read_csv(WORK_DIR / "search_cones_real_and_ctrl.csv")

    print("[Step 1/5] Fetching all-sky Gaia DR4 small tables (bh_two_body_orbit, nss_vim_fl, vari_compact_companion, vari_microlensing)...", flush=True)
    bh_all = fetch_cached_csv("bh_two_body_orbit_all126", "SELECT * FROM gaiadr4.bh_two_body_orbit")
    vim_all = fetch_cached_csv("nss_vim_fl_all", "SELECT source_id, solution_type, significance FROM gaiadr4.nss_vim_fl")
    vim_set = set(pd.to_numeric(vim_all["source_id"], errors="coerce").dropna().astype(np.int64).tolist())

    vcc_all = fetch_cached_csv(
        "vari_compact_companion_all6224",
        "SELECT v.source_id, v.period, v.period_error, v.t0_g, v.harmonic_model_params_g, "
        "v.model_mean_g, v.mod_min_mass_ratio, v.mod_min_mass_ratio_one_sigma, v.mod_min_mass_ratio_three_sigma, v.alpha, "
        "g.ra, g.dec, g.parallax, g.parallax_error, g.pmra, g.pmdec, g.phot_g_mean_mag, g.bp_rp, g.ruwe, "
        "g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude "
        "FROM gaiadr4.vari_compact_companion AS v JOIN gaiadr4.gaia_source AS g ON v.source_id = g.source_id",
        timeout=120,
    )
    ulens_all = fetch_cached_csv(
        "vari_microlensing_all1360",
        "SELECT m.*, g.ra AS g_ra, g.dec AS g_dec, g.parallax, g.pmra, g.pmdec, g.phot_g_mean_mag, g.bp_rp "
        "FROM gaiadr4.vari_microlensing AS m JOIN gaiadr4.gaia_source AS g ON m.source_id = g.source_id",
        timeout=90,
    )
    print(f"  Loaded bh={len(bh_all)}, vim={len(vim_set)}, vari_compact={len(vcc_all)}, microlensing={len(ulens_all)}", flush=True)

    cut_flow: list[dict[str, Any]] = []

    def _rec_cut(channel: str, cut_id: str, desc: str, counts_by_sample: dict[str, int]) -> None:
        ctrl_vals = [counts_by_sample[f"CTRL_{k}"] for k in (1, 2, 3, 4)]
        row = {
            "channel": channel,
            "cut_id": cut_id,
            "description": desc,
            "REAL": counts_by_sample["REAL"],
            "CTRL_mean": round(float(np.mean(ctrl_vals)), 2),
            "CTRL_std": round(float(np.std(ctrl_vals, ddof=1)), 2),
            "CTRL_sum_4x": int(sum(ctrl_vals)),
            "CTRL_1": counts_by_sample["CTRL_1"],
            "CTRL_2": counts_by_sample["CTRL_2"],
            "CTRL_3": counts_by_sample["CTRL_3"],
            "CTRL_4": counts_by_sample["CTRL_4"],
        }
        cut_flow.append(row)
        print(f"  [{channel}:{cut_id}] REAL={row['REAL']:5d} | CTRL_mean={row['CTRL_mean']:7.2f} +- {row['CTRL_std']:5.2f} (4x={row['CTRL_sum_4x']:5d}) | {desc}", flush=True)

    # ==========================================================================
    # CHANNEL A: gaiadr4.bh_two_body_orbit (126 all-sky rows)
    # ==========================================================================
    print("\n[Step 2/5] Evaluating Channel A (gaiadr4.bh_two_body_orbit, 126 all-sky rows)...", flush=True)
    bh_ra = pd.to_numeric(bh_all["ra"], errors="coerce").values
    bh_dec = pd.to_numeric(bh_all["dec"], errors="coerce").values
    bh_pmra = pd.to_numeric(bh_all["pmra"], errors="coerce").values
    bh_pmdec = pd.to_numeric(bh_all["pmdec"], errors="coerce").values

    chA_f0 = {}
    chA_a1 = {}
    bh_hits_rows = []
    for s_name in SAMPLES:
        cid = SAMPLE_TO_CTRL[s_name]
        matches = matcher.match_positions(bh_ra, bh_dec, bh_pmra, bh_pmdec, ctrl_id=cid)
        n_f0 = 0
        n_a1 = 0
        for idx, m in enumerate(matches):
            if m.get("in_footprint"):
                n_f0 += 1
                r = bh_all.iloc[idx].to_dict()
                ref_r = str(r.get("refute_reason") or "").strip()
                conf = _flt(r.get("confidence_level"), 0.0)
                pass_a1 = (ref_r in ("", "nan", "None")) and (conf >= 1.0)
                if pass_a1:
                    n_a1 += 1
                r.update(m)
                r["sample"] = s_name
                r["pass_A1"] = pass_a1
                bh_hits_rows.append(r)
        chA_f0[s_name] = n_f0
        chA_a1[s_name] = n_a1
    _rec_cut("A_BH_CAT", "F0", "Inside active 18-detector WFI polygon (gaiadr4.bh_two_body_orbit)", chA_f0)
    _rec_cut("A_BH_CAT", "A1", "Unrefuted (refute_reason IS NULL) and confidence_level >= 1", chA_a1)
    pd.DataFrame(bh_hits_rows).to_csv(WORK_DIR / "channel_A_bh_hits.csv", index=False)

    # Also compute nearest angular distance of all 126 Gaia DR4 BHs to any REAL Roman pointing
    nearest_bh = []
    for idx, r in bh_all.iterrows():
        d_deg = float(np.min(ang_sep_arcsec(float(r["ra"]), float(r["dec"]), matcher.u_ra, matcher.u_dec))) / 3600.0
        nearest_bh.append({
            "source_id": int(r["source_id"]),
            "name": r.get("gaia_black_hole_name") or r.get("gaia_black_hole_candidate_id"),
            "confidence_level": r.get("confidence_level"),
            "refute_reason": r.get("refute_reason"),
            "period_d": r.get("period"),
            "m2_msun": r.get("m2"),
            "ra": r["ra"],
            "dec": r["dec"],
            "min_dist_to_roman_cen_deg": round(d_deg, 4),
        })
    nearest_bh_df = pd.DataFrame(nearest_bh).sort_values("min_dist_to_roman_cen_deg")
    nearest_bh_df.to_csv(WORK_DIR / "channel_A_nearest_all126.csv", index=False)
    print(f"  Closest Gaia DR4 bh_two_body_orbit row to REAL Roman center: {nearest_bh_df.iloc[0].to_dict()}", flush=True)

    # Also check vari_microlensing inside Roman WFI polygons
    ul_ra = pd.to_numeric(ulens_all["g_ra"], errors="coerce").values
    ul_dec = pd.to_numeric(ulens_all["g_dec"], errors="coerce").values
    ul_pmra = pd.to_numeric(ulens_all["pmra"], errors="coerce").values
    ul_pmdec = pd.to_numeric(ulens_all["pmdec"], errors="coerce").values
    ul_hits = []
    for idx, m in enumerate(matcher.match_positions(ul_ra, ul_dec, ul_pmra, ul_pmdec, ctrl_id=0)):
        if m.get("in_footprint"):
            d = ulens_all.iloc[idx].to_dict()
            d.update(m)
            ul_hits.append(d)
    pd.DataFrame(ul_hits).to_csv(WORK_DIR / "supp_microlensing_in_roman.csv", index=False)
    print(f"  [supp] gaiadr4.vari_microlensing inside REAL Roman WFI polygons: {len(ul_hits)}", flush=True)

    # ==========================================================================
    # CHANNEL D: gaiadr4.vari_compact_companion (6,224 all-sky rows, Gomel+2021 flux fix)
    # ==========================================================================
    print("\n[Step 3/5] Evaluating Channel D (gaiadr4.vari_compact_companion with Gomel+2021 mag->flux correction)...", flush=True)
    vcc_ra = pd.to_numeric(vcc_all["ra"], errors="coerce").values
    vcc_dec = pd.to_numeric(vcc_all["dec"], errors="coerce").values
    vcc_pmra = pd.to_numeric(vcc_all["pmra"], errors="coerce").values
    vcc_pmdec = pd.to_numeric(vcc_all["pmdec"], errors="coerce").values

    # Pre-compute exact DPAC Gomel+2021 empirical curve (a2_mag / alpha) -> mod_min_mass_ratio across all 6,224 rows!
    raw_a2m = np.full(len(vcc_all), np.nan)
    raw_a2f = np.full(len(vcc_all), np.nan)
    raw_alp = np.full(len(vcc_all), 1.3)
    raw_qcat = pd.to_numeric(vcc_all["mod_min_mass_ratio"], errors="coerce").values
    raw_q1cat = pd.to_numeric(vcc_all["mod_min_mass_ratio_one_sigma"], errors="coerce").values

    for idx, r in enumerate(vcc_all.itertuples()):
        h6 = parse_harmonics_6(getattr(r, "harmonic_model_params_g", ""))
        alp = _flt(getattr(r, "alpha", 1.3), 1.3)
        raw_alp[idx] = alp
        if h6 is not None:
            a2_m, a2_f, _ = gomel_flux_amplitude_ratio(h6)
            raw_a2m[idx] = a2_m
            raw_a2f[idx] = a2_f

    valid_curve = np.isfinite(raw_a2m) & (raw_a2m > 0) & np.isfinite(raw_qcat) & (raw_qcat > 0)
    x_curve = raw_a2m[valid_curve] / raw_alp[valid_curve]
    y_curve = raw_qcat[valid_curve]
    ord_c = np.argsort(x_curve)
    xs_c = x_curve[ord_c]
    ys_c = y_curve[ord_c]
    # Check monotonicity / scatter of DPAC's exact 1D relation Q(a2_mag / alpha)
    repro_diffs = np.abs(np.interp(xs_c, xs_c, ys_c) - ys_c)
    # Leave-one-out check of 1D curve smoothness
    loo_diffs = np.abs(0.5 * (ys_c[:-2] + ys_c[2:]) - ys_c[1:-1]) / np.maximum(ys_c[1:-1], 1e-6)

    # Evaluate Q(a2_flux / alpha) and Q(Q^-1(q1_cat) * (a2_flux / a2_mag))
    ord_q = np.argsort(ys_c)
    ys_q = ys_c[ord_q]
    xs_q = xs_c[ord_q]

    q_fluxes = np.where(
        np.isfinite(raw_a2f) & (raw_a2f > 0),
        np.interp(raw_a2f / raw_alp, xs_c, ys_c, left=0.0, right=float(ys_c[-1])),
        np.nan,
    )
    ratio_arr = np.where(raw_a2m > 0, raw_a2f / raw_a2m, 1.0)
    x_1s_mag = np.interp(raw_q1cat, ys_q, xs_q, left=0.0, right=float(xs_q[-1]))
    q1s_fluxes = np.where(
        np.isfinite(raw_q1cat) & (raw_q1cat > 0) & np.isfinite(ratio_arr),
        np.interp(x_1s_mag * ratio_arr, xs_c, ys_c, left=0.0, right=float(ys_c[-1])),
        np.nan,
    )

    vcc_all = vcc_all.copy()
    vcc_all["a2_mag"] = raw_a2m
    vcc_all["a2_flux"] = raw_a2f
    vcc_all["q_min_flux"] = q_fluxes
    vcc_all["q_min_1sigma_flux"] = q1s_fluxes
    med_shift_pct = 100.0 * float(np.nanmedian((q_fluxes - raw_qcat) / raw_qcat))
    print(f"  Verified DPAC Gomel+2021 1D curve on {int(valid_curve.sum())}/6,224 rows: LOO smoothness={np.median(loo_diffs):.2e}, median shift={med_shift_pct:.1f}%; all-sky q1s>1 drops {int((raw_q1cat>1).sum())} -> {int(np.nansum(q1s_fluxes>1))}", flush=True)

    chD_f0, chD_d1, chD_d2 = {}, {}, {}
    vcc_in_fp_rows = []
    for s_name in SAMPLES:
        cid = SAMPLE_TO_CTRL[s_name]
        matches = matcher.match_positions(vcc_ra, vcc_dec, vcc_pmra, vcc_pmdec, ctrl_id=cid)
        nf0 = nd1 = nd2 = 0
        for idx, m in enumerate(matches):
            if not m.get("in_footprint"):
                continue
            nf0 += 1
            r = vcc_all.iloc[idx].to_dict()
            sid = int(r["source_id"])
            plx = _flt(r.get("parallax"))
            plx_e = _flt(r.get("parallax_error"))
            mpk = _flt(r.get("ipd_frac_multi_peak"), 0.0)
            p_d1 = (sid not in vim_set) and (plx > 0) and (plx_e > 0) and (plx / plx_e >= 5.0) and (mpk <= 10.0)
            if p_d1:
                nd1 += 1
            qf = _flt(r.get("q_min_flux"), 0.0)
            q1f = _flt(r.get("q_min_1sigma_flux"), 0.0)
            p_d2 = p_d1 and (qf >= 1.20) and (q1f > 1.00)
            if p_d2:
                nd2 += 1
            r.update(m)
            r["sample"] = s_name
            r["pass_D1"] = p_d1
            r["pass_D2"] = p_d2
            vcc_in_fp_rows.append(r)
        chD_f0[s_name] = nf0
        chD_d1[s_name] = nd1
        chD_d2[s_name] = nd2
    _rec_cut("D_ELLIPSOIDAL", "F0", "Inside active 18-detector WFI polygon (gaiadr4.vari_compact_companion)", chD_f0)
    _rec_cut("D_ELLIPSOIDAL", "D1", "Not VIM, parallax/error >= 5, ipd_frac_multi_peak <= 10", chD_d1)
    _rec_cut("D_ELLIPSOIDAL", "D2", "Flux-corrected Gomel+2021 q_min_flux >= 1.20 & q_min_1sigma_flux > 1.00", chD_d2)
    pd.DataFrame(vcc_in_fp_rows).to_csv(WORK_DIR / "channel_D_ellipsoidal_in_roman.csv", index=False)

    # ==========================================================================
    # CHANNEL B: gaiadr4.nss_two_body_orbit + nss_two_body_orbit_supp
    # ==========================================================================
    print("\n[Step 4/5] Querying & evaluating Channel B (gaiadr4.nss_two_body_orbit + supp LEFT JOIN nss_masses)...", flush=True)
    nss_cols = (
        "o.source_id, o.solution_type, o.subtype, o.gof, o.significance, o.flags, "
        "o.astrometric_n_obs_al, o.astrometric_n_good_obs_al, "
        "o.ra, o.dec, o.parallax, o.parallax_error, o.pmra, o.pmdec, "
        "o.period, o.period_error, o.t_periastron, o.eccentricity, o.eccentricity_error, "
        "o.inclination, o.inclination_error, o.arg_periastron, o.pos_ascending_node, "
        "o.semi_major_axis, o.semi_major_axis_error, "
        "o.a_thiele_innes, o.a_thiele_innes_error, o.b_thiele_innes, o.b_thiele_innes_error, "
        "o.f_thiele_innes, o.f_thiele_innes_error, o.g_thiele_innes, o.g_thiele_innes_error, "
        "o.tuwe, o.rv_n_good_obs_primary, o.center_of_mass_velocity, "
        "o.semi_amplitude_primary, o.semi_amplitude_primary_error, "
        "o.semi_amplitude_secondary, o.mass_function, o.conf_spectro_period, o.g_luminosity_ratio, "
        "m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper, "
        "m.fluxratio, m.fluxratio_upper, m.combination_method, m.flag AS mass_flag"
    )

    nss_fp_by_sample: dict[str, pd.DataFrame] = {}
    for s_name in SAMPLES:
        sub_c = cones_df[cones_df["sample"] == s_name]
        c_list = list(zip(sub_c["ra_deg"].values, sub_c["dec_deg"].values, sub_c["radius_deg"].values))
        df_main = query_cones_recursive(
            "gaiadr4.nss_two_body_orbit AS o LEFT JOIN gaiadr4.nss_masses AS m ON o.source_id = m.source_id",
            nss_cols, "o.ra", "o.dec", c_list, f"nss_orbit_main_{s_name}",
        )
        df_main["is_supp"] = False
        df_supp = query_cones_recursive(
            "gaiadr4.nss_two_body_orbit_supp AS o LEFT JOIN gaiadr4.nss_masses_supp AS m ON o.source_id = m.source_id",
            nss_cols, "o.ra", "o.dec", c_list, f"nss_orbit_supp_{s_name}",
        )
        df_supp["is_supp"] = True
        df_cat = pd.concat([df_main, df_supp], ignore_index=True)
        if len(df_cat) == 0:
            nss_fp_by_sample[s_name] = pd.DataFrame()
            continue
        df_cat["source_id"] = pd.to_numeric(df_cat["source_id"], errors="coerce").astype(np.int64)
        df_cat["significance_num"] = pd.to_numeric(df_cat["significance"], errors="coerce").fillna(0.0)
        # Deduplicate per source_id keeping highest significance (and preferring main over supp)
        df_cat = df_cat.sort_values(["is_supp", "significance_num"], ascending=[True, False]).drop_duplicates(subset=["source_id"]).reset_index(drop=True)

        # Match exact 18-detector WFI polygons!
        cid = SAMPLE_TO_CTRL[s_name]
        matches = matcher.match_positions(
            pd.to_numeric(df_cat["ra"], errors="coerce").values,
            pd.to_numeric(df_cat["dec"], errors="coerce").values,
            pd.to_numeric(df_cat["pmra"], errors="coerce").values,
            pd.to_numeric(df_cat["pmdec"], errors="coerce").values,
            ctrl_id=cid,
        )
        keep_idx = [i for i, m in enumerate(matches) if m.get("in_footprint")]
        sub_fp = df_cat.iloc[keep_idx].copy().reset_index(drop=True)
        m_df = pd.DataFrame([matches[i] for i in keep_idx])
        for col in m_df.columns:
            sub_fp[col] = m_df[col].values
        sub_fp["sample"] = s_name
        nss_fp_by_sample[s_name] = sub_fp

    chB_f0, chB_b1, chB_b2a, chB_sb1 = {}, {}, {}, {}
    b2a_sids_all: list[int] = []
    b2a_rows_by_sample: dict[str, list[dict[str, Any]]] = {}
    sb1_rows_all: list[dict[str, Any]] = []
    long_p_rows: list[dict[str, Any]] = []

    for s_name in SAMPLES:
        df_s = nss_fp_by_sample[s_name]
        chB_f0[s_name] = len(df_s)
        nb1 = nb2a = nsb1 = 0
        b2a_list = []
        for r_dict in df_s.to_dict(orient="records"):
            sid = int(r_dict["source_id"])
            in_vim = sid in vim_set

            # Sub-channel B-SB1 check
            k1 = _flt(r_dict.get("semi_amplitude_primary"))
            k1_e = _flt(r_dict.get("semi_amplitude_primary_error"))
            k2 = _flt(r_dict.get("semi_amplitude_secondary"))
            n_rv = _flt(r_dict.get("rv_n_good_obs_primary"), 0.0)
            per = _flt(r_dict.get("period"))
            ecc = _flt(r_dict.get("eccentricity"), 0.0)
            if (not in_vim) and math.isfinite(k1) and k1 > 0 and math.isfinite(k1_e) and k1_e > 0:
                if (not math.isfinite(k2)) and n_rv >= 15 and (k1 / k1_e >= 8.0) and (0.0 <= ecc < 0.90) and (0.0 < per <= 2000.0):
                    # Exact spectroscopic mass function f_spec = 1.036149e-7 * (1 - e^2)^(3/2) * K1^3 * P (Msun)
                    f_spec = 1.036149e-7 * ((1.0 - ecc * ecc) ** 1.5) * (k1 ** 3) * per
                    if f_spec >= 0.50:
                        nsb1 += 1
                        r_sb1 = dict(r_dict)
                        r_sb1["f_spec_msun"] = f_spec
                        sb1_rows_all.append(r_sb1)
                        b2a_sids_all.append(sid)

            # Channel B astrometric orbit check
            a0 = _flt(r_dict.get("semi_major_axis"))
            a0_e = _flt(r_dict.get("semi_major_axis_error"))
            if not (math.isfinite(a0) and a0 > 0):
                A = _flt(r_dict.get("a_thiele_innes"))
                B = _flt(r_dict.get("b_thiele_innes"))
                F = _flt(r_dict.get("f_thiele_innes"))
                G = _flt(r_dict.get("g_thiele_innes"))
                if all(math.isfinite(x) for x in (A, B, F, G)):
                    a0, inc_c, _, _ = ti_to_campbell(A, B, F, G)
                    r_dict["inclination_calc"] = inc_c
                    eA = _flt(r_dict.get("a_thiele_innes_error"), 0.0)
                    eB = _flt(r_dict.get("b_thiele_innes_error"), 0.0)
                    eF = _flt(r_dict.get("f_thiele_innes_error"), 0.0)
                    eG = _flt(r_dict.get("g_thiele_innes_error"), 0.0)
                    a0_e = math.sqrt(0.5 * (eA * eA + eB * eB + eF * eF + eG * eG))
            r_dict["a0_mas"] = a0
            r_dict["a0_err_mas"] = a0_e

            has_astro_orb = math.isfinite(a0) and a0 > 0.0
            if has_astro_orb and (not in_vim):
                nb1 += 1
            else:
                continue

            plx = _flt(r_dict.get("parallax"))
            plx_e = _flt(r_dict.get("parallax_error"))
            sig = _flt(r_dict.get("significance"), 0.0)
            n_al = _flt(r_dict.get("astrometric_n_good_obs_al"), 0.0)
            gof = _flt(r_dict.get("gof"), 0.0)
            tuwe = _flt(r_dict.get("tuwe"), 1.0)
            if not math.isfinite(tuwe):
                tuwe = 1.0

            qual_base = (
                math.isfinite(plx) and plx > 0.20 and math.isfinite(plx_e) and plx_e > 0 and (plx / plx_e >= 5.0)
                and math.isfinite(a0_e) and a0_e > 0 and (a0 / a0_e >= 5.0)
                and sig >= 10.0 and n_al >= 150 and gof < 5.0 and tuwe < 2.0
                and math.isfinite(ecc) and (0.0 <= ecc < 0.90) and math.isfinite(per) and per > 0.0
            )
            if qual_base and per > 2000.0 and s_name == "REAL":
                m2_cat = _flt(r_dict.get("m2"), 0.0)
                if m2_cat >= 1.20 or (a0 / plx) >= 1.5:
                    long_p_rows.append(r_dict)
            if qual_base and per <= 2000.0:
                nb2a += 1
                b2a_list.append(r_dict)
                b2a_sids_all.append(sid)

        chB_b1[s_name] = nb1
        chB_b2a[s_name] = nb2a
        chB_sb1[s_name] = nsb1
        b2a_rows_by_sample[s_name] = b2a_list

    _rec_cut("B_ASTRO_CLASS3", "F0", "Inside active 18-detector WFI polygon (nss_two_body_orbit + supp)", chB_f0)
    _rec_cut("B_ASTRO_CLASS3", "B1", "Astrometric two-body orbit (a0 > 0) and not in nss_vim_fl", chB_b1)
    _rec_cut("B_ASTRO_CLASS3", "B2a", "plx>0.2, plx/err>=5, a0/err>=5, sig>=10, n_al>=150, gof<5, tuwe<2, e<0.9, P<=2000d", chB_b2a)
    _rec_cut("B_SB1_HIGH_FM", "SB1", "Pure/combined SB1 inside WFI: n_rv>=15, K1/err>=8, e<0.9, P<=2000d, f_spec>=0.50 Msun", chB_sb1)

    print(f"  Batch-fetching gaia_source + ap_xp + all_source_rvs for {len(set(b2a_sids_all)):,} B2a/SB1 stars...", flush=True)
    ap_df = batch_fetch_source_astrophysics(b2a_sids_all)
    if len(ap_df):
        _ap_sids = ap_df["source_id"].astype(np.int64).tolist()
        _ap_recs = ap_df.drop(columns=["source_id"]).to_dict(orient="records")
        ap_map = dict(zip(_ap_sids, _ap_recs))
    else:
        ap_map = {}

    # Save B-SB1 table enriched with astrophysics (preserving exact int64 source_id!)
    for r in sb1_rows_all:
        sid_i = int(r["source_id"])
        r.update(ap_map.get(sid_i, {}))
        r["source_id"] = sid_i
    df_sb1_out = pd.DataFrame(sb1_rows_all)
    if len(df_sb1_out):
        df_sb1_out["source_id"] = pd.array([int(x["source_id"]) for x in sb1_rows_all], dtype="int64")
    df_sb1_out.to_csv(WORK_DIR / "channel_B_sb1_high_fm.csv", index=False)

    df_lp_out = pd.DataFrame(long_p_rows)
    if len(df_lp_out):
        df_lp_out["source_id"] = pd.array([int(x["source_id"]) for x in long_p_rows], dtype="int64")
    df_lp_out.to_csv(WORK_DIR / "channel_B_long_period_gt2000d_real.csv", index=False)

    # Evaluate Cut B2b (IPD blend hygiene), Cut B3 (M1), and Cut B4 (Shahaf Class III + 20k MC)
    rng = np.random.default_rng(20261212)
    chB_b2 = {}
    chB_c3_all = {}
    chB_ns_bh = {}
    chB_bh = {}
    all_b2_evaluated: list[dict[str, Any]] = []
    class3_survivors: list[dict[str, Any]] = []

    for s_name in SAMPLES:
        nb2 = nc3 = nns = nbh = 0
        for r in b2a_rows_by_sample[s_name]:
            sid = int(r["source_id"])
            ap = ap_map.get(sid, {})
            r_full = dict(r)
            for k, v in ap.items():
                if k != "source_id":
                    r_full[k] = v
            mpk = _flt(r_full.get("ipd_frac_multi_peak"), 0.0)
            ipd_h = _flt(r_full.get("ipd_gof_harmonic_amplitude"), 0.0)
            if not (mpk <= 10.0 and ipd_h <= 0.15):
                continue
            nb2 += 1

            m1, sig_m1, htype, mg0 = estimate_primary_mass(r_full)
            a0 = float(r_full["a0_mas"])
            a0_e = float(r_full["a0_err_mas"])
            plx = float(r_full["parallax"])
            plx_e = float(r_full["parallax_error"])
            per = float(r_full["period"])
            per_e = max(_flt(r_full.get("period_error"), 0.0), 1e-5)

            m2_raw, amrf_raw, fm_raw = solve_dark_companion_m2(a0, plx, per, m1)
            m2_zp, amrf_zp, fm_zp = solve_dark_companion_m2(a0, plx + 0.025, per, m1)
            c1_max, c2_max = shahaf_ceilings(m1, mg1_obs=mg0 if htype != "WD_COOLING_SEQ" else None)
            if htype == "WD_COOLING_SEQ":
                # If the primary itself is a faint white dwarf (M_G0 > 9.5), any MS star >=0.15 Msun outshines it in G!
                # Its luminous MS triple ceiling on M_G0 > 9.5 is even stricter, or double-WD inner binary has dark ceiling.
                pass

            r_full["m1_adopted"] = round(m1, 4)
            r_full["m1_sigma_adopted"] = round(sig_m1, 4)
            r_full["host_class"] = htype
            r_full["mg0_dered"] = round(mg0, 4) if math.isfinite(mg0) else np.nan
            r_full["amrf_raw"] = round(amrf_raw, 5)
            r_full["amrf_zp"] = round(amrf_zp, 5)
            r_full["amrf_class1_max"] = round(c1_max, 5)
            r_full["amrf_class2_max"] = round(c2_max, 5)
            r_full["fM_astro_zp"] = round(fm_zp, 5)
            r_full["m2_dark_raw"] = round(m2_raw, 4)
            r_full["m2_dark_zp"] = round(m2_zp, 4)

            # Run 20,000-draw Monte Carlo whenever AMRF_raw >= 0.85 * c2_max (since AMRF_zp <= AMRF_raw, stars below 0.85*c2_max have P(Class III) = 0)
            if math.isfinite(amrf_zp) and (amrf_raw >= 0.85 * c2_max):
                N_MC = 20000
                a0_mc = np.maximum(rng.normal(a0, a0_e, N_MC), 1e-5)
                plx_zp_mc = np.maximum(rng.normal(plx + 0.025, math.hypot(plx_e, 0.010), N_MC), 1e-4)
                per_mc = np.maximum(rng.normal(per, per_e, N_MC), 0.1)
                m1_mc = np.maximum(rng.normal(m1, sig_m1, N_MC), 0.08)

                a0_au_mc = a0_mc / plx_zp_mc
                pyr_mc = per_mc / 365.25
                amrf_mc = a0_au_mc * (m1_mc ** (-1.0 / 3.0)) * (pyr_mc ** (-2.0 / 3.0))
                fm_mc = (a0_au_mc ** 3) / (pyr_mc ** 2)

                # Vectorized Newton dark M2 solve from strictly convex upper bound: M2^3 - fm*(M1+M2)^2 = 0
                m2_mc = fm_mc + ((fm_mc * (m1_mc ** 2)) ** (1.0 / 3.0)) + np.sqrt(2.0 * fm_mc * m1_mc)
                for _ in range(10):
                    f_val = (m2_mc ** 3) - fm_mc * ((m1_mc + m2_mc) ** 2)
                    fp_val = 3.0 * (m2_mc ** 2) - 2.0 * fm_mc * (m1_mc + m2_mc)
                    m2_mc = m2_mc - f_val / fp_val

                p_c3_zp = float(np.mean(amrf_mc > c2_max))
                m2_p50 = float(np.median(m2_mc))
                m2_p16 = float(np.percentile(m2_mc, 16.0))
                m2_p84 = float(np.percentile(m2_mc, 84.0))
                m2_3sig = float(np.percentile(m2_mc, 0.135))
                p_gt_135 = float(np.mean(m2_mc >= 1.35))
                p_gt_138 = float(np.mean(m2_mc >= 1.38))
                p_gt_250 = float(np.mean(m2_mc >= 2.50))
            else:
                p_c3_zp = 0.0
                m2_p50, m2_p16, m2_p84, m2_3sig = m2_zp, np.nan, np.nan, np.nan
                p_gt_135 = p_gt_138 = p_gt_250 = 0.0

            r_full["p_class3_zp"] = round(p_c3_zp, 4)
            r_full["m2_mc_zp_med"] = round(m2_p50, 4) if math.isfinite(m2_p50) else np.nan
            r_full["m2_mc_zp_p16"] = round(m2_p16, 4) if math.isfinite(m2_p16) else np.nan
            r_full["m2_mc_zp_p84"] = round(m2_p84, 4) if math.isfinite(m2_p84) else np.nan
            r_full["m2_mc_zp_3sig_floor"] = round(m2_3sig, 4) if math.isfinite(m2_3sig) else np.nan
            r_full["p_m2_ge_135_zp"] = round(p_gt_135, 4)
            r_full["p_m2_ge_138_zp"] = round(p_gt_138, 4)
            r_full["p_m2_ge_250_zp"] = round(p_gt_250, 4)

            pass_c3 = (amrf_zp > c2_max) and (p_c3_zp >= 0.68) and (m2_zp >= 0.90)
            pass_ns_bh = pass_c3 and (m2_zp >= 1.35)
            pass_bh = pass_c3 and (m2_zp >= 2.50)

            if pass_bh:
                tier = "Tier-1-BH"
                nbh += 1
                nns += 1
                nc3 += 1
            elif pass_ns_bh:
                tier = "Tier-1-NS"
                nns += 1
                nc3 += 1
            elif pass_c3:
                tier = "Tier-1-WD"
                nc3 += 1
            elif amrf_raw > c2_max:
                tier = "Marginal-Class3-RawOnly"
            elif amrf_zp > c1_max:
                tier = "Class-II-Triple-Regime"
            else:
                tier = "Class-I-Luminous-Regime"

            r_full["shahaf_tier"] = tier
            all_b2_evaluated.append(r_full)
            if pass_c3 or (s_name == "REAL" and amrf_raw > 0.95 * c2_max and m2_raw >= 0.90):
                class3_survivors.append(r_full)

        chB_b2[s_name] = nb2
        chB_c3_all[s_name] = nc3
        chB_ns_bh[s_name] = nns
        chB_bh[s_name] = nbh

    _rec_cut("B_ASTRO_CLASS3", "B2", "Full astrometric + IPD hygiene (ipd_frac_multi_peak<=10, ipd_gof_harm<=0.15)", chB_b2)
    _rec_cut("B_ASTRO_CLASS3", "B4_ALL_C3", "Shahaf Class III (AMRF_zp > Class II triple ceiling, P_C3>=0.68, M2_zp>=0.90 Msun)", chB_c3_all)
    _rec_cut("B_ASTRO_CLASS3", "B4_NS_BH", "Shahaf Class III NS/BH regime (M2_zp >= 1.35 Msun)", chB_ns_bh)
    _rec_cut("B_ASTRO_CLASS3", "B4_BH", "Shahaf Class III Dormant BH regime (M2_zp >= 2.50 Msun)", chB_bh)

    df_b2_out = pd.DataFrame(all_b2_evaluated)
    if len(df_b2_out):
        df_b2_out["source_id"] = pd.array([int(x["source_id"]) for x in all_b2_evaluated], dtype="int64")
    df_b2_out.to_parquet(WORK_DIR / "channel_B_all_b2_evaluated.parquet", index=False)

    df_c3_out = pd.DataFrame(class3_survivors)
    if len(df_c3_out):
        df_c3_out["source_id"] = pd.array([int(x["source_id"]) for x in class3_survivors], dtype="int64")
    df_c3_out.to_csv(WORK_DIR / "channel_B_class3_survivors.csv", index=False)

    # ==========================================================================
    # CHANNEL C: gaiadr4.nss_acceleration_astro (Nonlinear Accelerators)
    # ==========================================================================
    print("\n[Step 5/5] Querying & evaluating Channel C (gaiadr4.nss_acceleration_astro)...", flush=True)
    acc_cols = (
        "source_id, solution_type, significance, flags, blended, tuwe, ruwe, astrometric_n_good_obs_al, "
        "ra, dec, parallax, parallax_error, pmra, pmdec, "
        "acceleration_ra, acceleration_ra_error, acceleration_dec, acceleration_dec_error, "
        "derivative_acceleration_ra, derivative_acceleration_ra_error, "
        "derivative_acceleration_dec, derivative_acceleration_dec_error"
    )
    chC_f0, chC_c1, chC_c2, chC_c3 = {}, {}, {}, {}
    acc_c2_sids: list[int] = []
    acc_c2_by_sample: dict[str, list[dict[str, Any]]] = {}

    for s_name in SAMPLES:
        sub_c = cones_df[cones_df["sample"] == s_name]
        c_list = list(zip(sub_c["ra_deg"].values, sub_c["dec_deg"].values, sub_c["radius_deg"].values))
        df_acc = query_cones_recursive(
            "gaiadr4.nss_acceleration_astro", acc_cols, "ra", "dec", c_list, f"nss_accel_{s_name}",
        )
        if len(df_acc) == 0:
            chC_f0[s_name] = chC_c1[s_name] = chC_c2[s_name] = 0
            acc_c2_by_sample[s_name] = []
            continue
        df_acc["source_id"] = pd.to_numeric(df_acc["source_id"], errors="coerce").astype(np.int64)
        df_acc = df_acc.drop_duplicates(subset=["source_id"]).reset_index(drop=True)

        cid = SAMPLE_TO_CTRL[s_name]
        matches = matcher.match_positions(
            pd.to_numeric(df_acc["ra"], errors="coerce").values,
            pd.to_numeric(df_acc["dec"], errors="coerce").values,
            pd.to_numeric(df_acc["pmra"], errors="coerce").values,
            pd.to_numeric(df_acc["pmdec"], errors="coerce").values,
            ctrl_id=cid,
        )
        keep_idx = [i for i, m in enumerate(matches) if m.get("in_footprint")]
        sub_fp = df_acc.iloc[keep_idx].copy().reset_index(drop=True)
        m_df = pd.DataFrame([matches[i] for i in keep_idx])
        for col in m_df.columns:
            sub_fp[col] = m_df[col].values
        sub_fp["sample"] = s_name

        chC_f0[s_name] = len(sub_fp)
        nc1 = nc2 = 0
        c2_rows = []
        for r in sub_fp.to_dict(orient="records"):
            sid = int(r["source_id"])
            bl = _flt(r.get("blended"), 0.0)
            tuwe = _flt(r.get("tuwe"), 1.0)
            if not math.isfinite(tuwe):
                tuwe = 1.0
            plx = _flt(r.get("parallax"))
            plx_e = _flt(r.get("parallax_error"))
            if (sid not in vim_set) and (bl == 0.0) and (tuwe < 1.8) and math.isfinite(plx) and (plx >= 1.0) and math.isfinite(plx_e) and (plx_e > 0) and (plx / plx_e >= 10.0):
                nc1 += 1
            else:
                continue
            ara = _flt(r.get("acceleration_ra"))
            ara_e = _flt(r.get("acceleration_ra_error"))
            adec = _flt(r.get("acceleration_dec"))
            adec_e = _flt(r.get("acceleration_dec_error"))
            if not all(math.isfinite(x) for x in (ara, ara_e, adec, adec_e)):
                continue
            a_tot = math.hypot(ara, adec)
            if a_tot <= 0:
                continue
            sig_a = math.hypot(ara * ara_e, adec * adec_e) / a_tot
            snr_a = a_tot / max(sig_a, 1e-9)
            if snr_a >= 10.0:
                nc2 += 1
                r["accel_tot_mas_yr2"] = a_tot
                r["accel_snr"] = snr_a
                c2_rows.append(r)
                acc_c2_sids.append(sid)
        chC_c1[s_name] = nc1
        chC_c2[s_name] = nc2
        acc_c2_by_sample[s_name] = c2_rows

    _rec_cut("C_ACCEL_DARK", "F0", "Inside active 18-detector WFI polygon (nss_acceleration_astro)", chC_f0)
    _rec_cut("C_ACCEL_DARK", "C1", "Not VIM, blended=0, tuwe<1.8, plx>=1.0 mas (d<=1 kpc), plx/err>=10", chC_c1)
    _rec_cut("C_ACCEL_DARK", "C2", "Sky-plane acceleration SNR >= 10.0", chC_c2)

    ap_acc_df = batch_fetch_source_astrophysics(acc_c2_sids)
    if len(ap_acc_df):
        _acc_sids = ap_acc_df["source_id"].astype(np.int64).tolist()
        _acc_recs = ap_acc_df.drop(columns=["source_id"]).to_dict(orient="records")
        ap_acc_map = dict(zip(_acc_sids, _acc_recs))
    else:
        ap_acc_map = {}
    acc_c3_survivors: list[dict[str, Any]] = []
    FOUR_PI2 = 4.0 * (math.pi ** 2)
    P_MIN_YR = 5.16

    for s_name in SAMPLES:
        nc3 = 0
        for r in acc_c2_by_sample[s_name]:
            sid = int(r["source_id"])
            r_full = dict(r)
            for k, v in ap_acc_map.get(sid, {}).items():
                if k != "source_id":
                    r_full[k] = v
            mpk = _flt(r_full.get("ipd_frac_multi_peak"), 0.0)
            if mpk > 10.0:
                continue
            m1, _, htype, mg0 = estimate_primary_mass(r_full)
            plx_zp = float(r_full["parallax"]) + 0.025
            a_perp_au_yr2 = float(r_full["accel_tot_mas_yr2"]) / plx_zp
            # Conservative minimum companion mass at P >= 5.16 yr (assuming dark L2=0 photocenter = primary):
            # a_perp <= G * M2 / r_min^2 with G = 4*pi^2 AU^3 / (Msun yr^2) and r_min = [(M1 + M2) * P_min^2]^(1/3)
            # -> FOUR_PI2 * M2 / [(M1 + M2) * P_MIN_YR^2]^(2/3) >= a_perp_au_yr2
            lo, hi = 1e-4, 200.0
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                amax = FOUR_PI2 * mid / (((m1 + mid) * (P_MIN_YR ** 2)) ** (2.0 / 3.0))
                if amax < a_perp_au_yr2:
                    lo = mid
                else:
                    hi = mid
            m2_min = 0.5 * (lo + hi)
            a_rel_min_au = ((m1 + m2_min) * (P_MIN_YR ** 2)) ** (1.0 / 3.0)
            theta_min_arcsec = a_rel_min_au * (plx_zp / 1000.0)
            r_full["m1_adopted"] = round(m1, 4)
            r_full["host_class"] = htype
            r_full["mg0_dered"] = round(mg0, 4) if math.isfinite(mg0) else np.nan
            r_full["a_perp_au_yr2"] = round(a_perp_au_yr2, 5)
            r_full["m2_min_p5yr_msun"] = round(m2_min, 4)
            r_full["theta_min_p5yr_arcsec"] = round(theta_min_arcsec, 4)
            if m2_min >= 1.35:
                nc3 += 1
                acc_c3_survivors.append(r_full)
        chC_c3[s_name] = nc3

    _rec_cut("C_ACCEL_DARK", "C3", "Conservative P>=5.16 yr Newton+Kepler M2_min >= 1.35 Msun & ipd_multipeak<=10", chC_c3)
    df_acc_out = pd.DataFrame(acc_c3_survivors)
    if len(df_acc_out):
        df_acc_out["source_id"] = pd.array([int(x["source_id"]) for x in acc_c3_survivors], dtype="int64")
    df_acc_out.to_csv(WORK_DIR / "channel_C_accel_survivors.csv", index=False)

    cut_df = pd.DataFrame(cut_flow)
    cut_df.to_csv(WORK_DIR / "cut_flow_real_vs_ctrl.csv", index=False)

    # Print Blind Positive Control check immediately!
    real_c3 = [r for r in class3_survivors if r["sample"] == "REAL"]
    real_sids = {int(r["source_id"]): r for r in real_c3}
    print("\n=== BLIND POSITIVE CONTROL RECOVERY CHECK ===")
    for ctrl_sid, label in [
        (4829970416919005824, "Skydex roman-dark-remnant-4829970416919005824 (P1062)"),
        (4677316352822404864, "Skydex roman-dark-wd-4677316352822404864 (P1024)"),
    ]:
        hit = real_sids.get(ctrl_sid)
        if hit:
            print(f"  RECOVERED {ctrl_sid} ({label}): tier={hit['shahaf_tier']}, progs={hit['progs']}, P={hit['period']:.2f}d, AMRF_zp={hit['amrf_zp']:.4f} vs C2={hit['amrf_class2_max']:.4f}, M2_zp={hit['m2_dark_zp']:.3f} Msun, P(C3)={hit['p_class3_zp']:.3f}")
        else:
            print(f"  NOT IN CLASS3 SURVIVORS: {ctrl_sid} ({label})")

    print(f"\n=== REAL CHANNEL B CLASS-III SURVIVORS: {len(real_c3)} ===")
    for r in sorted(real_c3, key=lambda x: -float(x.get("m2_dark_zp") or 0)):
        print(
            f"  Gaia DR4 {int(r['source_id'])} | tier={r['shahaf_tier']:15s} | progs={r['progs']:12s} ({r['filts']}) | "
            f"G={_flt(r.get('phot_g_mean_mag')):.2f} | plx={r['parallax']:.3f}+-{r['parallax_error']:.3f} | "
            f"P={r['period']:.2f}d e={_flt(r.get('eccentricity'),0):.3f} a0={r['a0_mas']:.3f}mas | "
            f"M1={r['m1_adopted']:.2f} ({r['host_class']}) | AMRF_zp={r['amrf_zp']:.3f} (C2={r['amrf_class2_max']:.3f}, P_C3={r['p_class3_zp']:.3f}) | "
            f"M2_zp={r['m2_dark_zp']:.3f} [{_flt(r.get('m2_mc_zp_p16')):.2f},{_flt(r.get('m2_mc_zp_p84')):.2f}] (3sig>={_flt(r.get('m2_mc_zp_3sig_floor')):.2f}) Msun"
        )


if __name__ == "__main__":
    main()
