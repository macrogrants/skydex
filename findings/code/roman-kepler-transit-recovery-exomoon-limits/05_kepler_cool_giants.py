#!/usr/bin/env python3
"""Step 05: Channel B — Photodynamical Exomoon & TTV/TDV Search on 30 Confirmed
Long-Period Cool-Giant Exoplanets (P = 15-350 d, Rp >= 4 R_earth, Hill-Sphere Stable)
Inside Roman's Kepler Commissioning Footprint (1007/1043/1087), Strictly Non-Overlapping
with Skydex PR 509 (tess-exomoon-trojan-limits).

Implements all pre-registered cuts in agy/exomoons_roman/work/RULES.md (frozen 2026-12-12):
- Sibling KOI transit masking before detrending & controls
- Per-transit mid-time T_c(n) & duration T_14(n) fitting (TTV, TDV, Kipping 2009 90-deg quadrature test)
- Per-transit matched-filter auxiliary exomoon dip search (with Pont et al. 2006 red-noise beta)
- Stacked Orbital-Sampling Effect (OSE; Heller 2014) Hill-sphere shoulder test aligned on T_c(n)
- Empirical controls: 6 displaced out-of-transit phase windows + inverted-flux control per planet
- Synthetic physical exomoon transit-dip injections (Rm = 0.5-3.5 R_earth) into raw pre-detrended flux
- Synthetic sinusoidal TTV injections (Mm = 0.1-10 M_earth) at exact observed epochs for 95% CL mass limits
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

import io
import json
import math
import pathlib
import sys
import tarfile
import time
import warnings

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import minimize
from scipy.stats import chi2 as chi2_dist

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
KEP_CACHE = WORK_DIR / "kepler_lc_cache"
OUT_DIR = WORK_DIR / "channelB_results"
KEP_CACHE.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import GENERIC_UA, wait_for_load_gate

HEADERS = {"User-Agent": GENERIC_UA}
MAST_API = "https://mast.stsci.edu/api/v0/invoke"


def trapezoid_model(dt_days: np.ndarray, tc: float, depth: float, dur_d: float, tau_frac: float = 0.14) -> np.ndarray:
    x = np.abs(dt_days - tc)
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


def ose_shoulder_profile(dt_days: np.ndarray, dur_d: float, t_hill_d: float) -> np.ndarray:
    """Normalized Orbital Sampling Effect (Heller 2014) average moon-dip profile outside planet core.
    For a circular moon orbit at a_m = 0.4895 R_H, transit probability peaks near +/- t_hill (arcsine
    density 1/sqrt(1 - (t/t_hill)^2)), convolved with finite transit width ~0.5*dur_d.
    Normalized to unit peak in the wings (|dt| > 0.5*dur_d + 0.02).
    """
    u = np.abs(dt_days) / max(t_hill_d, 0.05)
    # Smooth arcsine-like wing density capped at u=0.98 and tapering smoothly to 0 beyond u=1.15
    prof = np.zeros_like(dt_days, dtype=float)
    m1 = u < 0.96
    prof[m1] = 1.0 / np.sqrt(np.maximum(0.08, 1.0 - u[m1] ** 2))
    m2 = (u >= 0.96) & (u <= 1.12)
    prof[m2] = (1.0 / math.sqrt(0.08)) * np.cos(0.5 * math.pi * (u[m2] - 0.96) / 0.16) ** 2
    # Mask planet core
    prof[np.abs(dt_days) <= (0.5 * dur_d + 0.5 / 24.0)] = 0.0
    mx = np.max(prof) if len(prof) else 0.0
    if mx > 0:
        prof /= mx
    return prof


def fetch_kepler_lc(kepid: int) -> dict | None:
    """Download Q1-Q17 Kepler DR25 PDCSAP long-cadence light curve from MAST into compact .npz cache."""
    npz_p = KEP_CACHE / f"kplr{kepid:09d}.npz"
    if npz_p.exists():
        z = np.load(npz_p)
        return {k: z[k] for k in z.files}

    # Query MAST CAOM for exact tar URL
    tname = f"kplr{kepid:09d}"
    q = {
        "service": "Mast.Caom.Filtered",
        "params": {
            "columns": "obs_id,dataURL,t_exptime",
            "filters": [
                {"paramName": "obs_collection", "values": ["Kepler"]},
                {"paramName": "target_name", "values": [tname]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
            ],
        },
        "format": "json",
        "pagesize": 20,
        "page": 1,
    }
    try:
        r = requests.post(MAST_API, data={"request": json.dumps(q)}, headers=HEADERS, timeout=30)
        r.raise_for_status()
        rows = r.json().get("data", [])
    except Exception as exc:
        print(f"  [WARN] MAST CAOM query failed for KIC {kepid}: {exc}", flush=True)
        return None

    # Pick long-cadence (~1800s) tar bundle
    lc_rows = [x for x in rows if str(x.get("dataURL", "")).endswith(".tar") and "_lc_" in str(x.get("dataURL", ""))]
    if not lc_rows:
        lc_rows = [x for x in rows if str(x.get("dataURL", "")).endswith(".tar")]
    if not lc_rows:
        return None
    url = str(lc_rows[0]["dataURL"]).replace("http://", "https://")

    try:
        resp = requests.get(url, headers=HEADERS, timeout=90)
        resp.raise_for_status()
    except Exception as exc:
        print(f"  [WARN] Kepler tar download failed for KIC {kepid}: {exc}", flush=True)
        return None

    t_all, f_all, e_all, c1_all, c2_all, q_all = [], [], [], [], [], []
    with tarfile.open(fileobj=io.BytesIO(resp.content), mode="r:*") as tf:
        for m in tf.getmembers():
            if not m.name.endswith("_llc.fits"):
                continue
            fh = tf.extractfile(m)
            if fh is None:
                continue
            with fits.open(io.BytesIO(fh.read())) as hdul:
                d = hdul[1].data
                t = np.asarray(d["TIME"], dtype=float)  # BKJD = BJD - 2454833.0
                fl = np.asarray(d["PDCSAP_FLUX"], dtype=float)
                er = np.asarray(d["PDCSAP_FLUX_ERR"], dtype=float)
                qual = np.asarray(d["SAP_QUALITY"], dtype=int)
                c1 = np.asarray(d["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in d.columns.names else np.full_like(t, np.nan)
                c2 = np.asarray(d["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in d.columns.names else np.full_like(t, np.nan)
                ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(er) & (fl > 0) & (er > 0) & (qual == 0)
                if np.sum(ok) < 20:
                    continue
                med = float(np.median(fl[ok]))
                t_all.append(t[ok] + 54832.5)  # Convert BKJD -> BJD_TDB - 2400000.5 (MJD scale)
                f_all.append(fl[ok] / med)
                e_all.append(er[ok] / med)
                c1_all.append(c1[ok] - np.nanmedian(c1[ok]) if np.any(np.isfinite(c1[ok])) else c1[ok])
                c2_all.append(c2[ok] - np.nanmedian(c2[ok]) if np.any(np.isfinite(c2[ok])) else c2[ok])
                q_all.append(np.full(int(np.sum(ok)), len(t_all), dtype=np.int16))

    if not t_all:
        return None
    time_mjd = np.concatenate(t_all)
    flux = np.concatenate(f_all)
    ferr = np.concatenate(e_all)
    cx = np.concatenate(c1_all)
    cy = np.concatenate(c2_all)
    qtr = np.concatenate(q_all)
    order = np.argsort(time_mjd)
    out = {
        "time": time_mjd[order],
        "flux": flux[order],
        "ferr": ferr[order],
        "cx": cx[order],
        "cy": cy[order],
        "qtr": qtr[order],
    }
    np.savez_compressed(npz_p, **out)
    return out


def compute_beta_red(t_d: np.ndarray, resid: np.ndarray, sig: np.ndarray, bin_d: float) -> float:
    """Pont et al. (2006) empirical red-noise factor beta at bin duration bin_d."""
    if len(t_d) < 15:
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
    if len(binned) < 6:
        return 1.0
    obs = float(np.median(np.abs(np.array(binned) - np.median(binned))) * 1.4826)
    exp = float(np.median(wexp))
    return max(1.0, obs / max(exp, 1e-7))


def detrend_segments(time: np.ndarray, flux: np.ndarray, ferr: np.ndarray,
                     centers: list[float], dur_d: float, t_hill_d: float,
                     sib_mask: np.ndarray) -> list[dict]:
    """Extract and locally detrend each transit/control window with a quadratic polynomial
    fitted strictly to out-of-Hill-sphere flanks (excluding sibling planet transits).
    """
    half_inner = t_hill_d + 0.5 * dur_d + 0.04
    half_flank = max(half_inner + 0.50, 1.8 * half_inner)
    segs = []
    for n_idx, t_mid in enumerate(centers):
        m = (np.abs(time - t_mid) <= half_flank) & (~sib_mask)
        if np.sum(m) < 12:
            continue
        dt = time[m] - t_mid
        fl = flux[m].copy()
        er = ferr[m].copy()
        flank = np.abs(dt) > half_inner
        if np.sum(flank) < 8:
            continue
        # Ensure flanks exist on both sides or at least substantial baseline
        if np.sum(dt < -half_inner) < 3 or np.sum(dt > half_inner) < 3:
            continue
        # Sigma-clipped quadratic baseline on flanks
        xf, yf = dt[flank], fl[flank]
        med_f = float(np.median(yf))
        mad_f = float(np.median(np.abs(yf - med_f))) * 1.4826
        good_f = np.abs(yf - med_f) <= max(3.5 * mad_f, 0.001)
        if np.sum(good_f) < 6:
            good_f = np.ones_like(yf, dtype=bool)
        deg = 2 if np.sum(good_f) >= 12 else 1
        coef = np.polyfit(xf[good_f], yf[good_f], deg)
        base = np.polyval(coef, dt)
        fl_d = fl / base
        # Empirical flank noise floor
        flank_resid = fl_d[flank][good_f] - 1.0
        emp_sig = float(np.median(np.abs(flank_resid - np.median(flank_resid))) * 1.4826)
        er_use = np.maximum(er / np.abs(base), max(emp_sig, 2e-5))
        segs.append({
            "epoch_idx": n_idx,
            "t_pred": t_mid,
            "time": time[m],
            "dt": dt,
            "flux": fl_d,
            "err": er_use,
            "flank": flank,
        })
    return segs


def fit_individual_transits(segs: list[dict], dur_d: float, cat_dep: float) -> tuple[list[dict], float, float]:
    """First fit pooled depth & duration, then measure individual T_c(n), T_14(n), depth(n) per transit."""
    # Pooled transit template fit first (fast median/chi2 estimate)
    all_dt = np.concatenate([s["dt"] for s in segs])
    all_fl = np.concatenate([s["flux"] for s in segs])
    all_er = np.concatenate([s["err"] for s in segs])
    w_all = 1.0 / (all_er ** 2)

    def pooled_loss(p):
        tc0, dep0, dur0 = p
        if dep0 <= 0 or dur0 < 0.5 * dur_d or dur0 > 1.6 * dur_d or abs(tc0) > 0.15:
            return 1e12
        mod = trapezoid_model(all_dt, tc0, dep0, dur0)
        return float(np.sum(w_all * (all_fl - mod) ** 2))

    dep_init = cat_dep if (np.isfinite(cat_dep) and cat_dep > 1e-4) else 0.005
    res0 = minimize(pooled_loss, [0.0, dep_init, dur_d], method="Nelder-Mead", options={"maxiter": 500})
    tc_glob, dep_glob, dur_glob = (float(res0.x[0]), float(res0.x[1]), float(res0.x[2])) if res0.success else (0.0, dep_init, dur_d)

    timing_rows = []
    for s in segs:
        dt = s["dt"]
        fl = s["flux"]
        er = s["err"]
        w = 1.0 / (er ** 2)
        in_core = np.abs(dt - tc_glob) <= 0.55 * dur_glob
        expected_pts = max(3, int(round(dur_glob / (29.42 / 1440.0))))
        if np.sum(in_core) < max(3, int(0.6 * expected_pts)):
            continue
        # Scan tc in +/- 0.15 d around tc_glob (wider for known strong-TTV planets like Kepler-9/30/51/108)
        tc_grid = np.linspace(tc_glob - 0.18, tc_glob + 0.18, 121)
        best_c2 = 1e18
        best_tc = tc_glob
        for tg in tc_grid:
            mod = trapezoid_model(dt, tg, dep_glob, dur_glob)
            c2 = float(np.sum(w * (fl - mod) ** 2))
            if c2 < best_c2:
                best_c2 = c2
                best_tc = tg

        # Joint refine (tc, dur) holding depth fixed at dep_glob (standard Kipping/Holczer TDV method)
        def loc_loss(p):
            tc_i, dur_i = p
            if dur_i < 0.6 * dur_glob or dur_i > 1.5 * dur_glob or abs(tc_i - best_tc) > 0.08:
                return 1e12
            mod = trapezoid_model(dt, tc_i, dep_glob, dur_i)
            return float(np.sum(w * (fl - mod) ** 2))

        r_loc = minimize(loc_loss, [best_tc, dur_glob], method="Nelder-Mead", options={"maxiter": 400})
        tc_f, dur_f = (float(r_loc.x[0]), float(r_loc.x[1])) if r_loc.success else (best_tc, dur_glob)
        c2_min = float(np.sum(w * (fl - trapezoid_model(dt, tc_f, dep_glob, dur_f)) ** 2))

        # Profile chi2 1-sigma errors for tc and dur
        tc_s = np.linspace(tc_f - 0.04, tc_f + 0.04, 81)
        c_tc = np.array([float(np.sum(w * (fl - trapezoid_model(dt, t, dep_glob, dur_f)) ** 2)) - c2_min for t in tc_s])
        ok_tc = tc_s[c_tc <= 1.0]
        tc_err = 0.5 * (ok_tc[-1] - ok_tc[0]) if len(ok_tc) >= 2 else 0.005

        du_s = np.linspace(max(0.55 * dur_glob, dur_f - 0.06), min(1.55 * dur_glob, dur_f + 0.06), 61)
        c_du = np.array([float(np.sum(w * (fl - trapezoid_model(dt, tc_f, dep_glob, du)) ** 2)) - c2_min for du in du_s])
        ok_du = du_s[c_du <= 1.0]
        dur_err = 0.5 * (ok_du[-1] - ok_du[0]) if len(ok_du) >= 2 else 0.01

        # Also measure residual flux after subtracting fitted planet transit!
        s["tc_fit"] = tc_f
        s["dur_fit"] = dur_f
        s["flux_resid"] = fl / trapezoid_model(dt, tc_f, dep_glob, dur_f)
        timing_rows.append({
            "epoch_idx": s["epoch_idx"],
            "t_pred": s["t_pred"],
            "tc_mjd": s["t_pred"] + tc_f,
            "oc_min": tc_f * 1440.0,
            "tc_err_min": max(0.2, tc_err * 1440.0),
            "dur_hr": dur_f * 24.0,
            "dur_err_hr": max(0.02, dur_err * 24.0),
        })
    return timing_rows, dep_glob, dur_glob


def eval_hill_search(segs: list[dict], dur_d: float, t_hill_d: float, invert: bool = False) -> dict:
    """Evaluate BOTH:
      1. Best individual-transit Hill-sphere auxiliary dip SNR_red (Pont 2006 beta-corrected)
      2. Stacked Orbital-Sampling Effect (OSE; Heller 2014) Delta_chi2_OSE across all transits
    """
    widths_d = [max(0.04, w * dur_d) for w in (0.3, 0.5, 0.8, 1.0)]
    # Measure empirical beta_red from all flank residuals pooled
    flank_t = np.concatenate([s["time"][s["flank"]] for s in segs])
    flank_r = np.concatenate([s["flux"][s["flank"]] - 1.0 for s in segs])
    flank_e = np.concatenate([s["err"][s["flank"]] for s in segs])
    beta_map = {wd: compute_beta_red(flank_t, flank_r, flank_e, wd) for wd in widths_d}

    best_snr = 0.0
    best_dep = 0.0
    best_t = np.nan
    best_ep = -1
    best_w_hr = np.nan

    # Also build stacked wing arrays for OSE (aligned by fitted tc_fit if present!)
    wing_dt_all, wing_y_all, wing_w_all = [], [], []
    wing_dt_odd, wing_y_odd, wing_w_odd = [], [], []
    wing_dt_evn, wing_y_evn, wing_w_evn = [], [], []

    for s in segs:
        tc_use = s.get("tc_fit", 0.0)
        fl_use = s.get("flux_resid", s["flux"])
        dt_r = s["dt"] - tc_use
        er = s["err"]
        y = (fl_use - 1.0) if invert else (1.0 - fl_use)
        w = 1.0 / (er ** 2)
        hill_m = (np.abs(dt_r) > (0.5 * dur_d + 0.5 / 24.0)) & (np.abs(dt_r) <= (t_hill_d + 0.5 * dur_d))
        if np.sum(hill_m) < 2:
            continue
        wing_dt_all.append(dt_r[hill_m])
        wing_y_all.append(y[hill_m])
        wing_w_all.append(w[hill_m])
        if s["epoch_idx"] % 2 == 0:
            wing_dt_evn.append(dt_r[hill_m]); wing_y_evn.append(y[hill_m]); wing_w_evn.append(w[hill_m])
        else:
            wing_dt_odd.append(dt_r[hill_m]); wing_y_odd.append(y[hill_m]); wing_w_odd.append(w[hill_m])

        # Individual transit matched filter
        t_seg = s["time"]
        idx_h = np.where(hill_m)[0]
        for wd in widths_d:
            beta = beta_map[wd]
            for i0 in idx_h:
                t0 = t_seg[i0]
                in_b = hill_m & (np.abs(t_seg - t0) <= 0.5 * wd)
                if np.sum(in_b) < 2:
                    continue
                wb = w[in_b]
                den = float(np.sum(wb))
                dep = float(np.sum(wb * y[in_b]) / den)
                if dep <= 0:
                    continue
                snr_r = (dep * math.sqrt(den)) / beta
                if snr_r > best_snr:
                    best_snr = snr_r
                    best_dep = dep
                    best_t = t0
                    best_ep = s["epoch_idx"]
                    best_w_hr = wd * 24.0

    def _fit_ose(dts, ys, ws):
        if not dts:
            return 0.0, 0.0
        dt_a = np.concatenate(dts)
        y_a = np.concatenate(ys)
        w_a = np.concatenate(ws)
        prof = ose_shoulder_profile(dt_a, dur_d, t_hill_d)
        den = float(np.sum(w_a * prof * prof))
        if den <= 0:
            return 0.0, 0.0
        amp = float(np.sum(w_a * prof * y_a) / den)
        if amp <= 0:
            return 0.0, 0.0
        # Apply median red-noise beta^2 scaling so OSE dchi2 reflects correlated noise!
        beta_med = float(np.median(list(beta_map.values())))
        dchi2 = (amp * amp * den) / (beta_med ** 2)
        return round(dchi2, 2), round(amp * 1e6, 1)

    ose_dchi2, ose_amp_ppm = _fit_ose(wing_dt_all, wing_y_all, wing_w_all)
    ose_odd, _ = _fit_ose(wing_dt_odd, wing_y_odd, wing_w_odd)
    ose_evn, _ = _fit_ose(wing_dt_evn, wing_y_evn, wing_w_evn)

    return {
        "best_dip_snr_red": round(best_snr, 2),
        "best_dip_depth_ppm": round(best_dep * 1e6, 1),
        "best_dip_t_mjd": round(float(best_t), 4) if np.isfinite(best_t) else np.nan,
        "best_dip_epoch": int(best_ep),
        "best_dip_w_hr": round(float(best_w_hr), 2) if np.isfinite(best_w_hr) else np.nan,
        "ose_dchi2": ose_dchi2,
        "ose_amp_ppm": ose_amp_ppm,
        "ose_dchi2_odd": ose_odd,
        "ose_dchi2_evn": ose_evn,
        "beta_med": round(float(np.median(list(beta_map.values()))), 2),
    }


def main():
    ps = pd.read_csv(WORK_DIR / "nea_pscomppars_transiting.csv", low_memory=False)
    koi = pd.read_csv(WORK_DIR / "nea_kepler_koi.csv", low_memory=False)
    xm = pd.read_csv(WORK_DIR / "roman_exoplanet_crossmatch_all.csv", low_memory=False)

    # 1. Select pre-registered Channel B sample (confirmed cool giants in Roman Kepler footprint, non-PR509)
    xm_cg = xm[
        (xm["catalog"] == "NEA_confirmed")
        & (~xm["in_pr509"])
        & (xm["period_d"] >= 15.0)
        & (xm["period_d"] <= 350.0)
        & (xm["rade"] >= 4.0)
        & (xm["mag"] <= 15.5)
    ].copy()
    # Keep those in Kepler-field Roman programs (1007, 1043, 1087, 1085)
    xm_cg = xm_cg[xm_cg["best_prog"].isin([1007, 1043, 1087, 1085])].copy()
    # Exclude known circumbinary host Kepler-35 b (binary eclipses)
    xm_cg = xm_cg[xm_cg["name"] != "Kepler-35 b"].copy()

    # Map kepler_name -> kepid using cumulative table
    kmap = koi[koi["kepler_name"].notna()].drop_duplicates("kepler_name").set_index("kepler_name")["kepid"].to_dict()
    # Also coordinate match for KOI-named confirmed planets (e.g. KOI-12 b, KOI-3680 b, PH2 b, KOI-1257 b)
    koi_ra = koi["ra"].values
    koi_dec = koi["dec"].values
    koi_kid = koi["kepid"].values
    koi_per = koi["koi_period"].values

    rows_sel = []
    for r in xm_cg.itertuples():
        kid = kmap.get(r.name)
        if kid is None:
            # Match by position (< 3 arcsec) and period (< 1%)
            d_deg = np.hypot((koi_ra - r.ra) * math.cos(math.radians(r.dec)), koi_dec - r.dec)
            hit = np.where((d_deg < 3.0 / 3600.0) & (np.abs(koi_per - r.period_d) / r.period_d < 0.02))[0]
            if len(hit):
                kid = int(koi_kid[hit[0]])
        if kid is None:
            continue
        # Pull mass & stellar params from pscomppars
        mp_row = ps[ps["pl_name"] == r.name]
        if len(mp_row) == 0:
            continue
        mpr = mp_row.iloc[0]
        mstar = float(mpr["st_mass"]) if pd.notna(mpr["st_mass"]) and mpr["st_mass"] > 0 else 1.0
        rstar = float(mpr["st_rad"]) if pd.notna(mpr["st_rad"]) and mpr["st_rad"] > 0 else 1.0
        rp = float(mpr["pl_rade"])
        mp = float(mpr["pl_bmasse"]) if pd.notna(mpr["pl_bmasse"]) and mpr["pl_bmasse"] > 0 else (300.0 if rp > 8 else 35.0)
        per = float(mpr["pl_orbper"])
        # Semi-major axis a (AU) from Kepler's 3rd law
        a_au = ((per / 365.25) ** 2 * mstar) ** (1.0 / 3.0)
        r_hill_au = a_au * ((mp * 3.003e-6) / (3.0 * mstar)) ** (1.0 / 3.0)
        a_max_au = 0.4895 * r_hill_au
        rp_au = rp * 4.2635e-5
        amax_over_rp = a_max_au / rp_au
        if amax_over_rp < 5.0:
            continue
        t_hill_d = (per / (2.0 * math.pi)) * (a_max_au / a_au)
        n_tr_exp = 1460.0 / per
        if n_tr_exp < 4.0:
            continue
        # Pre-registered SNR proxy
        snr_proxy = (1.0 / (rstar ** 2)) * math.sqrt(n_tr_exp) * (10.0 ** (-0.2 * (float(r.mag) - 12.0)))
        is_1043 = int(r.best_prog) in (1007, 1043)
        rows_sel.append({
            "pl_name": r.name, "kepid": int(kid), "ra": float(r.ra), "dec": float(r.dec),
            "period_d": per, "t0_mjd": float(r.t0_mjd), "dur_hr": float(r.dur_hr),
            "depth_ppm": float(mpr["pl_trandep"]) * 1e4 if pd.notna(mpr["pl_trandep"]) else (rp / (rstar * 109.076)) ** 2 * 1e6,
            "rade": rp, "bmasse": mp, "st_rad": rstar, "st_mass": mstar, "mag": float(r.mag),
            "a_au": round(a_au, 4), "amax_over_rp": round(amax_over_rp, 1),
            "t_hill_hr": round(t_hill_d * 24.0, 2), "n_tr_exp": round(n_tr_exp, 1),
            "roman_prog": int(r.best_prog), "is_1043": is_1043, "snr_proxy": round(snr_proxy, 4),
        })

    sel_df = pd.DataFrame(rows_sel).sort_values(["is_1043", "snr_proxy"], ascending=[False, False]).reset_index(drop=True)
    # Keep top 30 (including all 1007/1043 cool giants automatically at top!)
    sel_top = sel_df.head(30).copy()
    sel_top.to_csv(OUT_DIR / "channelB_selected_targets.csv", index=False)
    print(f"Selected {len(sel_top)} pre-registered Channel B cool giants (from {len(sel_df)} eligible; 0 in PR 509):")
    print(sel_top[["pl_name", "kepid", "period_d", "rade", "mag", "t_hill_hr", "n_tr_exp", "roman_prog"]].to_string(index=False))

    # Build sibling KOI lookup per kepid (ALL KOIs on the same star, to mask sibling transits!)
    sib_by_kepid: dict[int, list[tuple[str, float, float, float]]] = {}
    for kr in koi.itertuples():
        if pd.notna(kr.koi_period) and kr.koi_period > 0 and pd.notna(kr.koi_time0bk):
            dur_k = float(kr.koi_duration) / 24.0 if pd.notna(kr.koi_duration) and kr.koi_duration > 0 else 0.15
            sib_by_kepid.setdefault(int(kr.kepid), []).append(
                (str(kr.kepoi_name), float(kr.koi_period), float(kr.koi_time0bk) + 54832.5, dur_k)
            )

    rng = np.random.default_rng(20261212)
    summary_rows = []
    all_timing_rows = []
    all_ctrl_rows = []
    all_inj_rows = []

    for idx_pl, pl in enumerate(sel_top.itertuples(), 1):
        wait_for_load_gate(25.5, label=f"chanB_{idx_pl}_{pl.pl_name}")
        lc = fetch_kepler_lc(int(pl.kepid))
        if lc is None or len(lc["time"]) < 500:
            print(f"[{idx_pl:2d}/30] [SKIP] {pl.pl_name}: no Kepler PDCSAP data", flush=True)
            continue

        time_mjd, flux, ferr = lc["time"], lc["flux"], lc["ferr"]
        per_d = float(pl.period_d)
        t0_mjd = float(pl.t0_mjd)
        dur_d = float(pl.dur_hr) / 24.0
        t_hill_d = float(pl.t_hill_hr) / 24.0
        cat_dep = float(pl.depth_ppm) * 1e-6

        # Build sibling planet mask (exclude any OTHER KOI on same star whose period differs by >2%)
        sib_mask = np.zeros(len(time_mjd), dtype=bool)
        n_sibs = 0
        for s_name, s_per, s_t0, s_dur in sib_by_kepid.get(int(pl.kepid), []):
            if abs(s_per - per_d) / per_d < 0.02:
                continue
            ph_s = ((time_mjd - s_t0 + 0.5 * s_per) % s_per) - 0.5 * s_per
            sib_mask |= np.abs(ph_s) <= (0.65 * s_dur + 0.03)
            n_sibs += 1

        # Enumerate all transit epochs spanning the Kepler time series
        n0 = int(math.floor((time_mjd.min() - t0_mjd) / per_d)) - 1
        n1 = int(math.ceil((time_mjd.max() - t0_mjd) / per_d)) + 1
        centers = [t0_mjd + n * per_d for n in range(n0, n1 + 1)]

        segs = detrend_segments(time_mjd, flux, ferr, centers, dur_d, t_hill_d, sib_mask)
        if len(segs) < 4:
            print(f"[{idx_pl:2d}/30] [SKIP] {pl.pl_name}: only {len(segs)} usable transits (<4)", flush=True)
            continue

        # 1. Fit individual transit times & durations (TTV / TDV)
        t_rows, dep_fit, dur_fit = fit_individual_transits(segs, dur_d, cat_dep)
        for tr in t_rows:
            tr["pl_name"] = pl.pl_name
            all_timing_rows.append(tr)

        n_timed = len(t_rows)
        ttv_rms_min, ttv_chi2, ttv_p = np.nan, np.nan, np.nan
        tdv_rms_min, tdv_chi2, tdv_p = np.nan, np.nan, np.nan
        quad_lag_deg, ttv_tdv_pass = np.nan, False
        mm_95_mearth = np.nan

        if n_timed >= 4:
            tc_arr = np.array([r["tc_mjd"] for r in t_rows])
            ep_arr = np.array([r["epoch_idx"] for r in t_rows], dtype=float)
            tc_err_d = np.array([r["tc_err_min"] / 1440.0 for r in t_rows])
            # Fit linear ephemeris weighted by tc_err_d
            wt = 1.0 / (tc_err_d ** 2)
            A = np.c_[np.ones(n_timed), ep_arr]
            c_lin = np.linalg.solve(A.T @ (A * wt[:, None]), A.T @ (wt * tc_arr))
            oc_d = tc_arr - (A @ c_lin)
            ttv_rms_min = round(float(np.std(oc_d) * 1440.0), 2)
            ttv_chi2 = float(np.sum((oc_d / tc_err_d) ** 2))
            ttv_p = float(chi2_dist.sf(ttv_chi2, max(1, n_timed - 2)))

            du_arr = np.array([r["dur_hr"] for r in t_rows])
            du_err = np.array([r["dur_err_hr"] for r in t_rows])
            wd = 1.0 / (du_err ** 2)
            du_mean = float(np.sum(wd * du_arr) / np.sum(wd))
            tdv_rms_min = round(float(np.std(du_arr - du_mean) * 60.0), 2)
            tdv_chi2 = float(np.sum(((du_arr - du_mean) / du_err) ** 2))
            tdv_p = float(chi2_dist.sf(tdv_chi2, max(1, n_timed - 1)))

            # Kipping (2009) 90-degree quadrature test if BOTH TTV and TDV significant (p < 1e-3)
            if ttv_p < 1e-3 and tdv_p < 1e-3 and n_timed >= 6:
                ls = LombScargle(tc_arr, oc_d * 1440.0, tc_err_d * 1440.0)
                freqs, pwr = ls.autopower(minimum_frequency=1.0 / (2.0 * (tc_arr.max() - tc_arr.min())),
                                          maximum_frequency=0.5 / per_d)
                if len(pwr):
                    f_best = float(freqs[int(np.argmax(pwr))])
                    # Fit sin/cos at f_best to TTV and TDV to measure phase difference
                    phi = 2.0 * math.pi * f_best * (tc_arr - tc_arr[0])
                    M = np.c_[np.ones(n_timed), np.cos(phi), np.sin(phi)]
                    b_ttv, *_ = np.linalg.lstsq(M, oc_d * 1440.0, rcond=None)
                    b_tdv, *_ = np.linalg.lstsq(M, (du_arr - du_mean) * 60.0, rcond=None)
                    ang_ttv = math.atan2(b_ttv[2], b_ttv[1])
                    ang_tdv = math.atan2(b_tdv[2], b_tdv[1])
                    diff_deg = abs((math.degrees(ang_ttv - ang_tdv) + 180.0) % 360.0 - 180.0)
                    quad_lag_deg = round(diff_deg, 1)
                    amp_ttv_d = math.hypot(b_ttv[1], b_ttv[2]) / 1440.0
                    # Implied moon mass at outer stable orbit a_max = 0.4895 R_H
                    # A_TTV = (a_m / a) * (M_m / (M_p + M_m)) * (P / 2pi)
                    a_max_over_a = 0.4895 * (((pl.bmasse * 3.003e-6) / (3.0 * pl.st_mass)) ** (1.0 / 3.0))
                    m_frac = amp_ttv_d / max(1e-9, a_max_over_a * per_d / (2.0 * math.pi))
                    if 60.0 <= diff_deg <= 120.0 and m_frac < 0.2:
                        ttv_tdv_pass = True

            # 95% CL exomoon mass upper limit from TTVs (for planets WITHOUT significant planetary TTVs!)
            if ttv_p >= 1e-3:
                # Synthetic sinusoidal TTV injection at observed epochs across Mm = 0.1..30 M_earth
                a_max_over_a = 0.4895 * (((pl.bmasse * 3.003e-6) / (3.0 * pl.st_mass)) ** (1.0 / 3.0))
                for mm_test in [0.1, 0.2, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 30.0]:
                    amp_d = a_max_over_a * (mm_test / (pl.bmasse + mm_test)) * (per_d / (2.0 * math.pi))
                    n_det = 0
                    for _ in range(40):
                        ph0 = float(rng.uniform(0, 2.0 * math.pi))
                        # Random moon period P_m between 0.05 P and 0.45 P (stroboscopic sampling)
                        pm_d = float(rng.uniform(0.05, 0.45)) * per_d
                        inj_oc = oc_d + amp_d * np.sin(2.0 * math.pi * (tc_arr - tc_arr[0]) / pm_d + ph0)
                        c2_inj = float(np.sum((inj_oc / tc_err_d) ** 2))
                        if chi2_dist.sf(c2_inj, max(1, n_timed - 2)) < 1e-3:
                            n_det += 1
                    if n_det / 40.0 >= 0.95:
                        mm_95_mearth = mm_test
                        break

        # 2. Hill-sphere auxiliary exomoon dip & OSE search (Real + Inverted + 6 Displaced Controls)
        res_real = eval_hill_search(segs, dur_fit, t_hill_d, invert=False)
        res_inv = eval_hill_search(segs, dur_fit, t_hill_d, invert=True)

        disp_dip_snrs, disp_ose_dchi2 = [], []
        for ph_off in (-0.40, -0.30, -0.20, 0.20, 0.30, 0.40):
            c_disp = [t0_mjd + (n + ph_off) * per_d for n in range(n0, n1 + 1)]
            # Also mask real planet transits in displaced controls!
            real_pl_m = np.abs(((time_mjd - t0_mjd + 0.5 * per_d) % per_d) - 0.5 * per_d) <= (0.65 * dur_fit + 0.03)
            segs_d = detrend_segments(time_mjd, flux, ferr, c_disp, dur_fit, t_hill_d, sib_mask | real_pl_m)
            if len(segs_d) >= 4:
                rd = eval_hill_search(segs_d, dur_fit, t_hill_d, invert=False)
                disp_dip_snrs.append(rd["best_dip_snr_red"])
                disp_ose_dchi2.append(rd["ose_dchi2"])
                all_ctrl_rows.append({
                    "pl_name": pl.pl_name, "phase_off": ph_off, "n_segs": len(segs_d),
                    "dip_snr_red": rd["best_dip_snr_red"], "ose_dchi2": rd["ose_dchi2"],
                })

        # Check pre-registered candidate triggers (RULES.md Section 2)
        ctrl_dip_max = max(disp_dip_snrs + [res_inv["best_dip_snr_red"]]) if disp_dip_snrs else res_inv["best_dip_snr_red"]
        ctrl_ose_max = max(disp_ose_dchi2 + [res_inv["ose_dchi2"]]) if disp_ose_dchi2 else res_inv["ose_dchi2"]
        dip_trigger = (res_real["best_dip_snr_red"] >= 7.0) and (res_real["best_dip_snr_red"] > ctrl_dip_max)
        ose_trigger = (res_real["ose_dchi2"] >= 25.0) and (res_real["ose_dchi2"] > ctrl_ose_max) and (res_real["ose_dchi2_odd"] >= 6.0) and (res_real["ose_dchi2_evn"] >= 6.0)

        # Centroid shift check if dip triggered!
        dip_centroid_sig = np.nan
        if res_real["best_dip_snr_red"] >= 6.0 and np.isfinite(res_real["best_dip_t_mjd"]):
            td = res_real["best_dip_t_mjd"]
            wd = max(0.05, res_real["best_dip_w_hr"] / 24.0)
            in_d = np.abs(time_mjd - td) <= 0.5 * wd
            near_d = (np.abs(time_mjd - td) > 0.5 * wd) & (np.abs(time_mjd - td) <= 0.6)
            if np.sum(in_d & np.isfinite(lc["cx"])) >= 2 and np.sum(near_d & np.isfinite(lc["cx"])) >= 5:
                dcx = float(np.nanmedian(lc["cx"][in_d]) - np.nanmedian(lc["cx"][near_d]))
                dcy = float(np.nanmedian(lc["cy"][in_d]) - np.nanmedian(lc["cy"][near_d]))
                scx = float(np.nanstd(lc["cx"][near_d])) / math.sqrt(max(1, int(np.sum(in_d))))
                scy = float(np.nanstd(lc["cy"][near_d])) / math.sqrt(max(1, int(np.sum(in_d))))
                dip_centroid_sig = round(math.hypot(dcx / max(scx, 1e-5), dcy / max(scy, 1e-5)), 2)

        # 3. Synthetic physical exomoon transit-dip injection-recovery into RAW pre-detrended Kepler flux!
        rm_50 = np.nan
        rm_95 = np.nan
        r_grid = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
        # Only test up to min(3.5, 0.8 * R_p)
        for rm in r_grid:
            dep_m = (rm / (pl.st_rad * 109.076)) ** 2
            n_rec_dip = 0
            n_rec_ose = 0
            n_trials = 16
            for _ in range(n_trials):
                # Physical prograde moon orbit: a_m in [0.15, 0.4895] R_H, random period & initial phase
                am_frac = float(rng.uniform(0.30, 1.0))  # fraction of a_max = 0.4895 R_H
                pm_d = float(rng.uniform(0.08, 0.40)) * per_d
                phi0 = float(rng.uniform(0, 2.0 * math.pi))
                flux_inj = flux.copy()
                # Inject moon transit into EVERY observed planet transit epoch!
                for s in segs:
                    t_c_pl = s["t_pred"] + s.get("tc_fit", 0.0)
                    ph_m = 2.0 * math.pi * (t_c_pl - segs[0]["t_pred"]) / pm_d + phi0
                    dt_moon = am_frac * t_hill_d * math.sin(ph_m)
                    t_c_m = t_c_pl + dt_moon
                    # Relative velocity slightly modulates moon duration (0.7 to 1.3 x dur_fit)
                    w_m = dur_fit * float(rng.uniform(0.75, 1.15))
                    loc_m = np.abs(time_mjd - t_c_m) <= 0.6 * w_m
                    if np.any(loc_m):
                        flux_inj[loc_m] *= trapezoid_model(time_mjd[loc_m], t_c_m, dep_m, w_m)
                # Pass RAW injected flux through the EXACT SAME detrending + search pipeline!
                segs_inj = detrend_segments(time_mjd, flux_inj, ferr, centers, dur_fit, t_hill_d, sib_mask)
                # Keep pre-fitted planet transit subtraction
                tc_map = {s["epoch_idx"]: (s.get("tc_fit", 0.0), s.get("dur_fit", dur_fit)) for s in segs}
                for si in segs_inj:
                    tcf, duf = tc_map.get(si["epoch_idx"], (0.0, dur_fit))
                    si["tc_fit"] = tcf
                    si["flux_resid"] = si["flux"] / trapezoid_model(si["dt"], tcf, dep_fit, duf)
                ri = eval_hill_search(segs_inj, dur_fit, t_hill_d, invert=False)
                if ri["best_dip_snr_red"] >= 7.0:
                    n_rec_dip += 1
                if ri["ose_dchi2"] >= 25.0:
                    n_rec_ose += 1
            frac_any = max(n_rec_dip, n_rec_ose) / n_trials
            all_inj_rows.append({
                "pl_name": pl.pl_name, "r_moon_re": rm, "depth_ppm": round(dep_m * 1e6, 1),
                "rec_dip_frac": round(n_rec_dip / n_trials, 3),
                "rec_ose_frac": round(n_rec_ose / n_trials, 3),
                "rec_any_frac": round(frac_any, 3),
            })
            if np.isnan(rm_50) and frac_any >= 0.50:
                rm_50 = rm
            if np.isnan(rm_95) and frac_any >= 0.95:
                rm_95 = rm

        summary_rows.append({
            "pl_name": pl.pl_name, "kepid": int(pl.kepid), "roman_prog": int(pl.roman_prog),
            "period_d": round(per_d, 4), "rade": round(float(pl.rade), 2), "st_rad": round(float(pl.st_rad), 2),
            "mag": round(float(pl.mag), 2), "t_hill_hr": round(t_hill_d * 24.0, 2),
            "n_sibs_masked": n_sibs, "n_transits_used": len(segs), "n_timed": n_timed,
            "fit_depth_ppm": round(dep_fit * 1e6, 1), "fit_dur_hr": round(dur_fit * 24.0, 2),
            "beta_red": res_real["beta_med"],
            "ttv_rms_min": ttv_rms_min, "ttv_p": round(ttv_p, 6) if np.isfinite(ttv_p) else np.nan,
            "tdv_rms_min": tdv_rms_min, "tdv_p": round(tdv_p, 6) if np.isfinite(tdv_p) else np.nan,
            "quad_lag_deg": quad_lag_deg, "ttv_tdv_pass": ttv_tdv_pass,
            "mm_95_mearth": mm_95_mearth,
            "real_dip_snr": res_real["best_dip_snr_red"], "real_dip_ppm": res_real["best_dip_depth_ppm"],
            "inv_dip_snr": res_inv["best_dip_snr_red"],
            "disp_dip_max_snr": max(disp_dip_snrs) if disp_dip_snrs else np.nan,
            "real_ose_dchi2": res_real["ose_dchi2"], "real_ose_odd": res_real["ose_dchi2_odd"], "real_ose_evn": res_real["ose_dchi2_evn"],
            "inv_ose_dchi2": res_inv["ose_dchi2"],
            "disp_ose_max_dchi2": max(disp_ose_dchi2) if disp_ose_dchi2 else np.nan,
            "dip_trigger": dip_trigger, "ose_trigger": ose_trigger,
            "dip_centroid_sig": dip_centroid_sig,
            "rm_50_re": rm_50, "rm_95_re": rm_95,
        })
        print(
            f"[{idx_pl:2d}/30] {pl.pl_name:14s} | nTr={len(segs):2d} | TTV={ttv_rms_min:5.1f}m(p={ttv_p:.1e}) | "
            f"Dip: real={res_real['best_dip_snr_red']:4.1f}, inv={res_inv['best_dip_snr_red']:4.1f}, disp={max(disp_dip_snrs) if disp_dip_snrs else -1:4.1f} | "
            f"OSE: real={res_real['ose_dchi2']:5.1f}, inv={res_inv['ose_dchi2']:5.1f}, disp={max(disp_ose_dchi2) if disp_ose_dchi2 else -1:5.1f} | "
            f"Trig=({dip_trigger},{ose_trigger},{ttv_tdv_pass}) | R50={rm_50}, R95={rm_95}, M95={mm_95_mearth}",
            flush=True,
        )

    pd.DataFrame(summary_rows).to_csv(OUT_DIR / "channelB_summary.csv", index=False)
    pd.DataFrame(all_timing_rows).to_csv(OUT_DIR / "channelB_timing.csv", index=False)
    pd.DataFrame(all_ctrl_rows).to_csv(OUT_DIR / "channelB_controls.csv", index=False)
    pd.DataFrame(all_inj_rows).to_csv(OUT_DIR / "channelB_injections.csv", index=False)
    print("\nSaved Channel B outputs ->", OUT_DIR)


if __name__ == "__main__":
    main()
