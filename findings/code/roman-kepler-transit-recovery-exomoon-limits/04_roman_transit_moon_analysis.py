#!/usr/bin/env python3
"""Step 04 (Amendment 1): Channel A Roman WFI NIR Exoplanet Transit Recovery,
Same-Filter Unsaturated Differential Photometry (aper08 + psf cross-check),
17.5-Year Kepler-to-Roman Ephemeris/TTV/TDV Leverage, Hill-Sphere Auxiliary
Exomoon Dip Search, Empirical Controls, and Synthetic Exomoon Injection-Recovery.

Strictly implements RULES.md + Amendment 1 (2026-12-12).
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

import json
import math
import pathlib
import sys
import warnings

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
import astropy.units as u

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
LC_DIR = WORK_DIR / "roman_lcs"
OUT_DIR = WORK_DIR / "channelA_results"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def mjd_utc_to_bjd_tdb_mjd(mjd_utc: np.ndarray, ra_deg: float, dec_deg: float) -> np.ndarray:
    t = Time(mjd_utc, format="mjd", scale="utc")
    sc = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    loc = EarthLocation.from_geocentric(0 * u.m, 0 * u.m, 0 * u.m)
    ltt_bary = t.light_travel_time(sc, kind="barycentric", location=loc)
    return (t.tdb + ltt_bary).mjd


def trapezoid_model(dt_days: np.ndarray, tc_offset_d: float, depth: float, dur_d: float, tau_frac: float = 0.15) -> np.ndarray:
    x = np.abs(dt_days - tc_offset_d)
    half_tot = 0.5 * dur_d
    tau = max(1e-5, tau_frac * dur_d)
    half_flat = max(0.0, half_tot - tau)
    dip = np.zeros_like(dt_days, dtype=float)
    in_flat = x <= half_flat
    in_slope = (x > half_flat) & (x < half_tot)
    dip[in_flat] = depth
    if np.any(in_slope):
        dip[in_slope] = depth * (half_tot - x[in_slope]) / (half_tot - half_flat)
    return 1.0 - dip


def compute_beta_red(t_d: np.ndarray, resid: np.ndarray, sig: np.ndarray, bin_d: float) -> float:
    if len(t_d) < 12:
        return 1.0
    order = np.argsort(t_d)
    ts, rs, ss = t_d[order], resid[order], sig[order]
    binned, wexp = [], []
    i = 0
    while i < len(ts):
        j = i + 1
        while j < len(ts) and (ts[j] - ts[i]) <= bin_d:
            j += 1
        if j - i >= 2:
            w = 1.0 / (ss[i:j] ** 2)
            binned.append(np.sum(w * rs[i:j]) / np.sum(w))
            wexp.append(1.0 / math.sqrt(np.sum(w)))
        i = j
    if len(binned) < 5:
        return 1.0
    obs = float(np.median(np.abs(np.array(binned) - np.median(binned))) * 1.4826)
    exp = float(np.median(wexp))
    return max(1.0, obs / max(exp, 1e-6))


def build_same_filter_lc(df_t: pd.DataFrame, df_c: pd.DataFrame,
                         ra_deg: float, dec_deg: float, per_d: float, t0_mjd: float, dur_d: float,
                         flux_col: str = "aper08_flux",
                         exclude_ctrl_id: str | None = None) -> pd.DataFrame:
    """Amendment 1 same-filter unsaturated differential photometry preserving inter-program
    and inter-detector transit depths."""
    d = df_t.copy()
    d = d[np.isfinite(d[flux_col]) & (d[flux_col] > 0)].copy()
    if len(d) == 0:
        return pd.DataFrame()
    d["bjd_mjd"] = mjd_utc_to_bjd_tdb_mjd(d["mjd_mid"].values, ra_deg, dec_deg)
    ep = np.round((d["bjd_mjd"].values - t0_mjd) / per_d).astype(int)
    d["epoch"] = ep
    d["dt_days"] = d["bjd_mjd"].values - (t0_mjd + ep * per_d)
    d["in_mask"] = np.abs(d["dt_days"].values) <= (0.5 * dur_d + 0.04)

    c_use = df_c.copy()
    if exclude_ctrl_id is not None and "ctrl_id" in c_use.columns:
        c_use = c_use[c_use["ctrl_id"] != exclude_ctrl_id].copy()

    parts = []
    # Restrict to clean unsaturated filters (exclude f146 if fwhm > 1.35 or core dropouts!)
    for fi, gt in d.groupby("filt"):
        gt = gt.copy()
        # Reject saturated filter where median FWHM > 1.35 px (e.g. f146 on AB~15-16 stars)
        if flux_col != "psf_flux" and np.isfinite(gt["fwhm"].median()) and gt["fwhm"].median() > 1.35:
            continue
        # Drop single-exposure core-masked saturation dropouts (<0.7x filter 75th percentile)
        p75 = float(np.percentile(gt[flux_col].values, 75))
        if flux_col != "psf_flux":
            gt = gt[(gt[flux_col].values > 0.70 * p75) & (gt[flux_col].values < 1.35 * p75)].copy()
        if len(gt) < 5:
            continue

        # Same-filter comparison-star frame zero-point scale (using ctrl stars in THIS filter!)
        gc = c_use[(c_use["filt"] == fi) & np.isfinite(c_use[flux_col]) & (c_use[flux_col] > 0)].copy()
        if len(gc) >= 10:
            # Each comparison star's baseline median in THIS filter (prefer 1043 if present, else all)
            ref_sub = gc[gc["prog"] == 1043] if (gc["prog"] == 1043).sum() >= 10 else gc
            c_meds = ref_sub.groupby("ctrl_id")[flux_col].median().to_dict()
            gc["c_norm"] = [
                (fl / c_meds[cid]) if (cid in c_meds and c_meds[cid] > 0) else np.nan
                for fl, cid in zip(gc[flux_col].values, gc["ctrl_id"].values)
            ]
            gc = gc[(gc["c_norm"] > 0.72) & (gc["c_norm"] < 1.32)].copy()
            fscale = gc.groupby(["prog", "exp", "det"])["c_norm"].median().reset_index().rename(columns={"c_norm": "fscale"})
            gt = gt.merge(fscale, on=["prog", "exp", "det"], how="inner")
            if len(gt) < 5:
                continue
            gt["fl_corr"] = gt[flux_col].values / gt["fscale"].values
        else:
            gt["fscale"] = 1.0
            gt["fl_corr"] = gt[flux_col].values

        # Normalize filter by its clean OUT-OF-TRANSIT median across all programs (preserving 1007 transits!)
        oot = ~gt["in_mask"].values
        if np.sum(oot) < 5:
            continue
        oot_vals = gt.loc[oot, "fl_corr"].values
        med_oot = float(np.median(oot_vals))
        mad_oot = float(np.median(np.abs(oot_vals - med_oot))) * 1.4826
        if med_oot <= 0:
            continue
        rel_sig = mad_oot / med_oot
        # Reject filters with severe residual saturation/systematics (> 2.5% OOT scatter)
        if rel_sig > 0.025:
            continue

        gt["flux_norm"] = gt["fl_corr"].values / med_oot
        # Clip >4.5-sigma OOT outliers only (NEVER clip in-transit points!)
        bad_oot = (~gt["in_mask"].values) & (np.abs(gt["flux_norm"].values - 1.0) > 4.5 * max(rel_sig, 0.002))
        gt = gt[~bad_oot].copy()
        if len(gt) < 5:
            continue
        oot2 = ~gt["in_mask"].values
        med2 = float(np.median(gt.loc[oot2, "flux_norm"].values))
        gt["flux_norm"] /= med2
        sig2 = float(np.median(np.abs(gt.loc[oot2, "flux_norm"].values - 1.0)) * 1.4826)
        gt["flux_err"] = max(sig2, 0.001)
        parts.append(gt)

    if not parts:
        return pd.DataFrame()
    return pd.concat(parts, ignore_index=True).sort_values("bjd_mjd").reset_index(drop=True)


def hill_dip_scan(t_d: np.ndarray, fl: np.ndarray, er: np.ndarray,
                  win_mask: np.ndarray, widths_d: list[float],
                  beta_map: dict[float, float], invert: bool = False) -> dict:
    idx_w = np.where(win_mask)[0]
    if len(idx_w) < 3:
        return {"n_win": int(len(idx_w)), "best_snr_red": 0.0, "best_depth_ppm": 0.0, "best_t": np.nan, "best_w_hr": np.nan}
    y = (fl - 1.0) if invert else (1.0 - fl)
    w_all = 1.0 / (er ** 2)
    best_snr, best_dep, best_t, best_w = 0.0, 0.0, np.nan, np.nan
    for wd in widths_d:
        beta = beta_map.get(wd, 1.0)
        for i0 in idx_w:
            t0 = t_d[i0]
            in_b = win_mask & (np.abs(t_d - t0) <= 0.5 * wd)
            if np.sum(in_b) < 2:
                continue
            wb = w_all[in_b]
            den = float(np.sum(wb))
            dep = float(np.sum(wb * y[in_b]) / den)
            if dep <= 0:
                continue
            snr_r = (dep * math.sqrt(den)) / beta
            if snr_r > best_snr:
                best_snr, best_dep, best_t, best_w = snr_r, dep, t0, wd
    return {
        "n_win": int(len(idx_w)),
        "best_snr_red": round(best_snr, 2),
        "best_depth_ppm": round(best_dep * 1e6, 1),
        "best_t": round(float(best_t), 5) if np.isfinite(best_t) else np.nan,
        "best_w_hr": round(float(best_w) * 24.0, 2) if np.isfinite(best_w) else np.nan,
    }


def main():
    ps = pd.read_csv(WORK_DIR / "nea_pscomppars_transiting.csv", low_memory=False)
    koi = pd.read_csv(WORK_DIR / "nea_kepler_koi.csv", low_memory=False)
    toi = pd.read_csv(WORK_DIR / "nea_tess_toi.csv", low_memory=False)
    xm = pd.read_csv(WORK_DIR / "exact_on_detector_planets.csv", low_memory=False)

    # Use most recent ephemeris for KOI-217 b (TESS TOI 4426.01, epoch 2021-2024!) AND also compare NEA 2009!
    planets = [
        ("KOI-217",      "KOI-217 b",              "TESS_TOI_4426", 294.865467, 46.285813, 3.905126,  59421.626663, 2.9137, 17560.0, 0.89),
        ("Kepler-1321",  "Kepler-1321 c",          "NEA_confirmed", 294.528597, 46.640874, 2.226491,  54965.792470, 1.7225,  1839.1, 0.65),
        ("Kepler-1321",  "Kepler-1321 d",          "NEA_confirmed", 294.528597, 46.640874, 5.720920,  54969.210200, 2.6180,  1316.0, 0.65),
        ("Kepler-1068",  "Kepler-1068 b",          "NEA_confirmed", 294.648171, 46.392317, 16.923441, 54976.335200, 4.0618,  1125.3, 1.00),
        ("Kepler-1859",  "Kepler-1859 b",          "NEA_confirmed", 293.988675, 46.718000, 2.729600,  54966.166000, 2.7210,   145.6, 1.25),
        ("Kepler-1873",  "Kepler-1873 b",          "NEA_confirmed", 294.596557, 46.048370, 0.558842,  54964.614000, 0.7848,   280.9, 0.90),
        ("OGLE-TR-10",   "OGLE-TR-10 b",           "NEA_confirmed", 267.867748,-29.876476, 3.101278,  53890.178000, 3.0720, 12100.0, 1.16),
        ("KOI-4273",     "K04273.01",              "Kepler_KOI",    294.209840, 46.479969, 17.373182, 54978.100000, 3.3600,    71.7, 1.40),
        ("KOI-7197",     "K07197.01",              "Kepler_KOI",    294.950620, 46.242149, 1.741450,  54965.500000, 1.7120,   370.6, 0.75),
        ("KOI-2272",     "K02272.01",              "Kepler_KOI",    294.153660, 46.309681, 1.341453,  54965.000000, 7.5020,    26.6, 2.20),
        ("KOI-4421",     "K04421.01",              "Kepler_KOI",    294.124880, 46.672890, 4.726931,  54967.000000, 4.0360,    26.2, 1.10),
    ]
    # Replace exact t0_mjd & st_rad from exact_on_detector_planets.csv where available
    xm_map = {}
    for r in xm.itertuples():
        xm_map[r.name] = (float(r.period_d), float(r.t0_mjd), float(r.dur_hr), float(r.depth_ppm), float(r.st_rad) if pd.notna(r.st_rad) else 1.0, float(r.t_hill_stable_hr))

    rng = np.random.default_rng(20261212)
    summary_rows = []
    mb_rows = []
    inj_rows = []

    for star_id, pl_name, eph_src, ra, dec, per_d, t0_mjd, dur_hr, cat_dep_ppm, st_rad in planets:
        if pl_name in xm_map and eph_src != "TESS_TOI_4426":
            per_d, t0_mjd, dur_hr, cat_dep_ppm, st_rad, t_hill_hr = xm_map[pl_name]
        else:
            t_hill_hr = xm_map.get(pl_name, (0, 0, 0, 0, st_rad, 0.50))[5]
        dur_d = dur_hr / 24.0
        t_hill_d = max(t_hill_hr / 24.0, 0.5 * dur_d + 0.08)

        raw_p = LC_DIR / f"{star_id}_roman_raw.csv"
        ctrl_p = LC_DIR / f"{star_id}_roman_ctrls.csv"
        if not raw_p.exists() or not ctrl_p.exists():
            continue
        df_t = pd.read_csv(raw_p)
        df_c = pd.read_csv(ctrl_p)

        lc = build_same_filter_lc(df_t, df_c, ra, dec, per_d, t0_mjd, dur_d, flux_col="aper08_flux")
        if len(lc) < 10:
            print(f"[SKIP] {pl_name}: too few clean unsaturated points ({len(lc)})")
            continue
        lc.to_csv(OUT_DIR / f"{pl_name.replace(' ', '_')}_clean_lc.csv", index=False)

        # Evaluate transit depth at predicted ephemeris (fixed t0, dur) AND blind scan in +/- 2 hr
        dt = lc["dt_days"].values
        fl = lc["flux_norm"].values
        er = lc["flux_err"].values
        w = 1.0 / (er ** 2)

        m_pred = 1.0 - trapezoid_model(dt, 0.0, 1.0, dur_d)
        n_in = int(np.sum(m_pred > 0.1))
        oot_m = np.abs(dt) > (0.5 * dur_d + 0.05)
        oot_rms_ppm = round(float(np.median(np.abs(fl[oot_m] - 1.0)) * 1.4826 * 1e6), 1) if np.sum(oot_m) >= 5 else np.nan
        beta_tr = compute_beta_red(lc["bjd_mjd"].values[oot_m], fl[oot_m] - 1.0, er[oot_m], dur_d) if np.sum(oot_m) >= 15 else 1.0

        dep_pred, dep_err, dchi2_pred, snr_red_pred = 0.0, np.nan, 0.0, 0.0
        if n_in >= 2:
            den = float(np.sum(w * m_pred * m_pred))
            dep_pred = float(np.sum(w * m_pred * (1.0 - fl)) / den)
            dep_err = (1.0 / math.sqrt(den)) * beta_tr
            chi2_0 = float(np.sum(w * (fl - 1.0) ** 2))
            chi2_1 = float(np.sum(w * (fl - (1.0 - max(0.0, dep_pred) * m_pred)) ** 2))
            dchi2_pred = max(0.0, chi2_0 - chi2_1)
            snr_red_pred = (dep_pred / dep_err) if dep_err > 0 else 0.0

        recovered = bool(dchi2_pred >= 25.0 and snr_red_pred >= 5.0 and dep_pred > 0)

        # Cross-check psf_flux and aper04_flux AND centroid shift if recovered!
        psf_dep_ppm, aper04_dep_ppm = np.nan, np.nan
        centroid_shift_px = np.nan
        if recovered:
            lc_psf = build_same_filter_lc(df_t, df_c, ra, dec, per_d, t0_mjd, dur_d, flux_col="psf_flux")
            if len(lc_psf) >= 10:
                mp = 1.0 - trapezoid_model(lc_psf["dt_days"].values, 0.0, 1.0, dur_d)
                wp = 1.0 / (lc_psf["flux_err"].values ** 2)
                if np.sum(mp > 0.1) >= 2:
                    psf_dep_ppm = round(float(np.sum(wp * mp * (1.0 - lc_psf["flux_norm"].values)) / np.sum(wp * mp * mp)) * 1e6, 1)
            lc_04 = build_same_filter_lc(df_t, df_c, ra, dec, per_d, t0_mjd, dur_d, flux_col="aper04_flux")
            if len(lc_04) >= 10:
                m4 = 1.0 - trapezoid_model(lc_04["dt_days"].values, 0.0, 1.0, dur_d)
                w4 = 1.0 / (lc_04["flux_err"].values ** 2)
                if np.sum(m4 > 0.1) >= 2:
                    aper04_dep_ppm = round(float(np.sum(w4 * m4 * (1.0 - lc_04["flux_norm"].values)) / np.sum(w4 * m4 * m4)) * 1e6, 1)

            # Centroid shift test (in-transit vs OOT relative to control star centroid on same detector & filter!)
            dxs, dys = [], []
            for (pr, det_i, fi), g in lc.groupby(["prog", "det", "filt"]):
                im = np.abs(g["dt_days"].values) <= 0.5 * dur_d
                om = np.abs(g["dt_days"].values) > 0.5 * dur_d + 0.05
                if np.sum(im) >= 2:
                    # Compare relative offset to ctrl stars in same exposure
                    gc_sub = df_c[(df_c["prog"] == pr) & (df_c["det"] == det_i) & (df_c["filt"] == fi)]
                    # On shared det=7 (1007 vs 1043), check relative dx, dy to ctrl stars!
                    c_xy = gc_sub.groupby("exp")[["x_psf", "y_psf"]].median().reset_index().rename(columns={"x_psf": "cx", "y_psf": "cy"})
                    mg = g.merge(c_xy, on="exp", how="inner")
                    if len(mg) >= 2:
                        dxs.append(float(np.median(mg["x_psf"] - mg["cx"])))
                        dys.append(float(np.median(mg["y_psf"] - mg["cy"])))
            # Per-filter transit depths (including OOT 1007 control filters!)
            for fi, gf in lc.groupby("filt"):
                mf = 1.0 - trapezoid_model(gf["dt_days"].values, 0.0, 1.0, dur_d)
                n_if = int(np.sum(mf > 0.1))
                n_of = int(np.sum(mf <= 0.1))
                wf = 1.0 / (gf["flux_err"].values ** 2)
                if n_if >= 2:
                    denf = float(np.sum(wf * mf * mf))
                    depf = float(np.sum(wf * mf * (1.0 - gf["flux_norm"].values)) / denf)
                    errf = 1.0 / math.sqrt(denf)
                    mb_rows.append({
                        "planet": pl_name, "filt": fi, "mode": "IN_TRANSIT", "n_in": n_if, "n_oot": n_of,
                        "depth_ppm": round(depf * 1e6, 1), "depth_err_ppm": round(errf * 1e6, 1),
                        "snr": round(depf / errf, 2),
                    })
                elif (gf["prog"] == 1007).sum() >= 3 and (gf["prog"] == 1043).sum() >= 5:
                    p7 = gf[gf["prog"] == 1007]
                    depf = 1.0 - float(np.median(p7["flux_norm"].values))
                    errf = float(p7["flux_err"].median()) / math.sqrt(len(p7))
                    mb_rows.append({
                        "planet": pl_name, "filt": fi, "mode": "1007_OOT_CONTROL", "n_in": len(p7), "n_oot": int((gf["prog"] == 1043).sum()),
                        "depth_ppm": round(depf * 1e6, 1), "depth_err_ppm": round(errf * 1e6, 1),
                        "snr": round(depf / errf, 2),
                    })

        # Hill-sphere auxiliary exomoon dip search (mask planet transit core!)
        fl_res = fl.copy()
        if recovered:
            fl_res = fl_res / trapezoid_model(dt, 0.0, dep_pred, dur_d)
        core_m = np.abs(dt) <= (0.5 * dur_d + 0.5 / 24.0)
        hill_m = (~core_m) & (np.abs(dt) <= (t_hill_d + 0.5 * dur_d))
        widths_d = [max(0.02, w_f * dur_d) for w_f in (0.3, 0.5, 0.8, 1.0)]
        beta_map = {
            wd: compute_beta_red(lc["bjd_mjd"].values[oot_m], fl_res[oot_m] - 1.0, er[oot_m], wd) if np.sum(oot_m) >= 15 else 1.0
            for wd in widths_d
        }
        m_real = hill_dip_scan(lc["bjd_mjd"].values, fl_res, er, hill_m, widths_d, beta_map, invert=False)
        m_inv = hill_dip_scan(lc["bjd_mjd"].values, fl_res, er, hill_m, widths_d, beta_map, invert=True)

        # 6 displaced-phase controls
        disp_snrs = []
        for ph_off in (-0.40, -0.30, -0.20, 0.20, 0.30, 0.40):
            ts = ((lc["bjd_mjd"].values - (t0_mjd + ph_off * per_d) + 0.5 * per_d) % per_d) - 0.5 * per_d
            dm = (np.abs(ts) > (0.5 * dur_d + 0.5 / 24.0)) & (np.abs(ts) <= (t_hill_d + 0.5 * dur_d)) & (~core_m)
            if np.sum(dm) >= 3:
                disp_snrs.append(hill_dip_scan(lc["bjd_mjd"].values, fl_res, er, dm, widths_d, beta_map, invert=False)["best_snr_red"])

        # Independent quiet comparison-star controls (leave-one-out calibration!)
        ctrl_tr_snrs, ctrl_hill_snrs = [], []
        for cid, gc in df_c.groupby("ctrl_id"):
            lcc = build_same_filter_lc(gc, df_c, ra, dec, per_d, t0_mjd, dur_d, flux_col="aper08_flux", exclude_ctrl_id=cid)
            if len(lcc) < 10:
                continue
            mc = 1.0 - trapezoid_model(lcc["dt_days"].values, 0.0, 1.0, dur_d)
            if np.sum(mc > 0.1) >= 2:
                wc = 1.0 / (lcc["flux_err"].values ** 2)
                dc = float(np.sum(wc * mc * (1.0 - lcc["flux_norm"].values)) / np.sum(wc * mc * mc))
                ec = 1.0 / math.sqrt(float(np.sum(wc * mc * mc)))
                ctrl_tr_snrs.append(round(dc / ec, 2))
            hmc = (np.abs(lcc["dt_days"].values) > (0.5 * dur_d + 0.5 / 24.0)) & (np.abs(lcc["dt_days"].values) <= (t_hill_d + 0.5 * dur_d))
            if np.sum(hmc) >= 3:
                ctrl_hill_snrs.append(hill_dip_scan(lcc["bjd_mjd"].values, lcc["flux_norm"].values, lcc["flux_err"].values, hmc, widths_d, beta_map, invert=False)["best_snr_red"])

        # Synthetic exomoon dip injection-recovery in Roman NIR (Rm = 1.0..10.0 R_earth)
        rm_50, rm_95 = np.nan, np.nan
        if m_real["n_win"] >= 4:
            htimes = lc["bjd_mjd"].values[hill_m]
            for rm in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]:
                dep_m = (rm / (st_rad * 109.076)) ** 2
                n_rec = 0
                for _ in range(20):
                    tc_i = float(rng.choice(htimes)) + float(rng.uniform(-0.008, 0.008))
                    w_i = float(rng.uniform(0.4, 0.9)) * dur_d
                    fl_i = fl_res * trapezoid_model(lc["bjd_mjd"].values, tc_i, dep_m, w_i)
                    ri = hill_dip_scan(lc["bjd_mjd"].values, fl_i, er, hill_m, widths_d, beta_map, invert=False)
                    if ri["best_snr_red"] >= 7.0:
                        n_rec += 1
                fr = n_rec / 20.0
                inj_rows.append({"planet": pl_name, "r_moon_re": rm, "depth_ppm": round(dep_m * 1e6, 1), "rec_frac": fr})
                if np.isnan(rm_50) and fr >= 0.50:
                    rm_50 = rm
                if np.isnan(rm_95) and fr >= 0.95:
                    rm_95 = rm

        filts_used = ",".join(sorted(lc["filt"].unique()))
        summary_rows.append({
            "planet": pl_name, "star_id": star_id, "eph_src": eph_src,
            "period_d": round(per_d, 6), "n_roman_clean": len(lc), "filts_clean": filts_used,
            "oot_rms_ppm": oot_rms_ppm, "beta_red": round(beta_tr, 2),
            "cat_depth_ppm": round(cat_dep_ppm, 1), "n_in_transit": n_in,
            "transit_recovered": recovered, "dchi2": round(dchi2_pred, 2), "snr_red": round(snr_red_pred, 2),
            "roman_depth_ppm": round(dep_pred * 1e6, 1), "roman_depth_err_ppm": round(dep_err * 1e6, 1) if np.isfinite(dep_err) else np.nan,
            "aper04_depth_ppm": aper04_dep_ppm, "psf_depth_ppm": psf_dep_ppm,
            "ctrl_star_tr_max_snr": max(ctrl_tr_snrs) if ctrl_tr_snrs else np.nan,
            "n_hill_exp": m_real["n_win"], "hill_real_snr": m_real["best_snr_red"],
            "hill_inv_snr": m_inv["best_snr_red"],
            "hill_disp_max_snr": max(disp_snrs) if disp_snrs else np.nan,
            "ctrl_star_hill_max_snr": max(ctrl_hill_snrs) if ctrl_hill_snrs else np.nan,
            "roman_rmoon_50_re": rm_50, "roman_rmoon_95_re": rm_95,
        })
        print(
            f"[CHAN-A] {pl_name:14s} | n={len(lc):3d} ({filts_used:24s}) | OOT={oot_rms_ppm:5.0f}ppm | "
            f"nIn={n_in:2d} Rec={str(recovered):5s} dep={dep_pred*1e6:+7.0f}±{dep_err*1e6 if np.isfinite(dep_err) else 0:5.0f}ppm "
            f"(SNRr={snr_red_pred:5.1f}, ctrlTrMax={max(ctrl_tr_snrs) if ctrl_tr_snrs else -1:4.1f}) | "
            f"Hill(n={m_real['n_win']:2d}): real={m_real['best_snr_red']:4.1f}, inv={m_inv['best_snr_red']:4.1f}, "
            f"disp={max(disp_snrs) if disp_snrs else -1:4.1f} | R50={rm_50}, R95={rm_95}",
            flush=True,
        )

    pd.DataFrame(summary_rows).to_csv(OUT_DIR / "channelA_summary.csv", index=False)
    if mb_rows:
        mb_df = pd.DataFrame(mb_rows)
        mb_df.to_csv(OUT_DIR / "channelA_multiband.csv", index=False)
        print("\n=== CHANNEL A MULTI-BAND & 1007 OOT CONTROL CHECKS ===")
        print(mb_df.to_string(index=False))
    if inj_rows:
        pd.DataFrame(inj_rows).to_csv(OUT_DIR / "channelA_injections.csv", index=False)


if __name__ == "__main__":
    main()
