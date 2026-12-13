#!/usr/bin/env python3
"""Joint Rubin/LSST (ANTARES + AMPEL) + Roman WFI Analysis, Supernova Template
Fitting (`sncosmo`), Host-Offset Measurement, Mandatory Release-Wide Persistence
Check (`latent_check_agy.py`), 58-Source Cross-Validation, and Publication-Grade
`.webp` Cutout & Figure Generation.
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

import argparse
import json
import math
import pathlib
import subprocess
import sys
import warnings
from typing import Any

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import sncosmo
from astropy.cosmology import FlatLambdaCDM
from antares_client import search as antares_search

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "work"
CODE_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "code"
HOP_CACHE = PROJECT_ROOT / "agy" / "common" / "hop_cache"

sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(CODE_DIR))

import latent_check_agy
import crossval_registry
from roman_wfi_lib import BADBITS, PIX_SCALE, ang_sep_arcsec
from importlib.machinery import SourceFileLoader

m03 = SourceFileLoader("m03", str(CODE_DIR / "03_roman_l2_photometry.py")).load_module()

COSMO = FlatLambdaCDM(H0=70.0, Om0=0.3)

PIVOT_UM = {
    "u": 0.367, "g": 0.483, "r": 0.622, "i": 0.755, "z": 0.869, "y": 0.971,
    "lsstu": 0.367, "lsstg": 0.483, "lsstr": 0.622, "lssti": 0.755, "lsstz": 0.869, "lssty": 0.971,
    "f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293,
    "f146": 1.464, "f158": 1.577, "f184": 1.842, "f213": 2.125,
}

# Ensure all Roman filters exist in sncosmo (f062 and f158 are built in; others can be queried or tophat-approximated if needed)
def _ensure_roman_bands():
    for b, lam_um, width_um in [
        ("f087", 0.869, 0.217), ("f106", 1.060, 0.265), ("f129", 1.293, 0.323),
        ("f184", 1.842, 0.317), ("f213", 2.125, 0.355),
    ]:
        try:
            sncosmo.get_bandpass(b)
        except Exception:
            w = np.linspace((lam_um - width_um / 2) * 1e4, (lam_um + width_um / 2) * 1e4, 20)
            t = np.ones_like(w)
            sncosmo.register(sncosmo.Bandpass(w, t, name=b), force=True)


def ab_to_njy(ab: float, ab_err: float) -> tuple[float, float]:
    f = 10.0 ** ((31.4 - ab) / 2.5)
    e = f * (ab_err / 1.085736)
    return f, e


def fetch_rubin_lc(cid: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Return per-alert Rubin photometry DataFrame (mjd, band, flux_nJy, err_nJy, ab, ab_err, ra, dec)
    and astrometric motion fit dictionary."""
    if cid.startswith("AMPEL_"):
        eid = cid.replace("AMPEL_", "")
        lcs = json.loads((HOP_CACHE / "ampel_roman_lightcurves.json").read_text(encoding="utf-8"))
        rec = lcs.get(eid, {})
        rows = []
        for p in rec.get("photometry") or []:
            if not isinstance(p, dict):
                continue
            jd = p.get("time")
            b = str(p.get("band") or p.get("filter") or "").replace("lsst", "")
            fl = p.get("flux")
            fe = p.get("fluxerr") if p.get("fluxerr") is not None else p.get("flux_err")
            mg = p.get("mag")
            me = p.get("magerr") if p.get("magerr") is not None else p.get("mag_err")
            if jd is None or not b:
                continue
            mjd = float(jd) - 2400000.5
            if fl is not None and fe is not None:
                f_njy, e_njy = float(fl), float(fe)
                ab = 31.4 - 2.5 * math.log10(f_njy) if f_njy > 0 else np.nan
                ab_err = 1.0857 * e_njy / f_njy if f_njy > 0 else np.nan
            elif mg is not None and me is not None:
                ab, ab_err = float(mg), float(me)
                f_njy, e_njy = ab_to_njy(ab, ab_err)
            else:
                continue
            rows.append({
                "mjd": mjd, "band": b, "flux_nJy": f_njy, "err_nJy": e_njy,
                "ab": ab, "ab_err": ab_err, "ra": float(rec.get("ra_deg", np.nan)), "dec": float(rec.get("dec_deg", np.nan)),
            })
        df = pd.DataFrame(rows).sort_values("mjd").reset_index(drop=True) if rows else pd.DataFrame()
        return df, {"source": "AMPEL_Hopskotch", "n_alerts": len(df)}

    # ANTARES locus (or positive control mapped to ANTARES locus ID)
    ctrl_map = {
        "CTRL_PR544_J095945": "ANT2026nc8lwrugn3d5",
        "CTRL_PR551_J100103": "ANT2026chzz11be4krv",
        "CTRL_AT2026akgk": "ANT2026l8hh7eueodl2",
        "CTRL_AT2026amau": "ANT202626j6gxsl3yxr",
    }
    lid = ctrl_map.get(cid, cid)
    loc = antares_search.get_by_id(lid)
    if loc is None:
        return pd.DataFrame(), {"source": "ANTARES", "error": "not_found"}
    lc = loc.lightcurve
    rows = []
    for r in lc.itertuples():
        mjd = getattr(r, "ant_mjd", np.nan)
        b = str(getattr(r, "ant_passband", "") or "").strip().lower()
        mg = getattr(r, "ant_mag", np.nan)
        me = getattr(r, "ant_magerr", np.nan)
        ra = getattr(r, "ant_ra", np.nan)
        dec = getattr(r, "ant_dec", np.nan)
        if not (np.isfinite(mjd) and np.isfinite(mg) and np.isfinite(me) and me > 0 and b in ("u", "g", "r", "i", "z", "y")):
            continue
        f_njy, e_njy = ab_to_njy(float(mg), float(me))
        rows.append({
            "mjd": float(mjd), "band": b, "flux_nJy": f_njy, "err_nJy": e_njy,
            "ab": float(mg), "ab_err": float(me), "ra": float(ra), "dec": float(dec),
        })
    df = pd.DataFrame(rows).sort_values("mjd").reset_index(drop=True) if rows else pd.DataFrame()
    motion: dict[str, Any] = {"source": "ANTARES", "locus_id": lid, "n_alerts": len(df)}
    if len(df) >= 3:
        m = df["ra"].notna() & df["dec"].notna()
        sub = df[m]
        if len(sub) >= 3 and (sub["mjd"].max() - sub["mjd"].min()) > 0.1:
            t_hr = (sub["mjd"].values - sub["mjd"].values[0]) * 24.0
            ra0, dec0 = float(np.median(sub["ra"])), float(np.median(sub["dec"]))
            cosd = math.cos(math.radians(dec0))
            dE = (sub["ra"].values - ra0) * cosd * 3600.0
            dN = (sub["dec"].values - dec0) * 3600.0
            # Linear regression with formal slope errors
            cE, covE = np.polyfit(t_hr, dE, 1, cov=True)
            cN, covN = np.polyfit(t_hr, dN, 1, cov=True)
            vE, eE = float(cE[0]), float(np.sqrt(max(covE[0, 0], 0.0)))
            vN, eN = float(cN[0]), float(np.sqrt(max(covN[0, 0], 0.0)))
            speed = math.hypot(vE, vN)
            speed_err = math.hypot(eE, eN)
            motion.update({
                "span_days": round(float(sub["mjd"].max() - sub["mjd"].min()), 3),
                "ra_med": round(ra0, 6),
                "dec_med": round(dec0, 6),
                "vE_arcsec_hr": round(vE, 5),
                "eE_arcsec_hr": round(eE, 5),
                "vN_arcsec_hr": round(vN, 5),
                "eN_arcsec_hr": round(eN, 5),
                "speed_arcsec_hr": round(speed, 5),
                "speed_2sig_upper_arcsec_hr": round(speed + 2.0 * speed_err, 5),
                "rms_E_arcsec": round(float(np.std(dE)), 4),
                "rms_N_arcsec": round(float(np.std(dN)), 4),
            })
    return df, motion


def nightly_rubin_summary(df: pd.DataFrame) -> pd.DataFrame:
    if not len(df):
        return pd.DataFrame()
    d = df.copy()
    d["mjd_day"] = np.floor(d["mjd"]).astype(int)
    rows = []
    for (day, band), g in d.groupby(["mjd_day", "band"]):
        # Clip extreme >5-sigma outlier alerts
        med_f = float(np.median(g["flux_nJy"]))
        mad_f = float(1.4826 * np.median(np.abs(g["flux_nJy"] - med_f)))
        if len(g) >= 4 and mad_f > 0:
            g = g[np.abs(g["flux_nJy"] - med_f) < max(5.0 * mad_f, 3.0 * g["err_nJy"].median())]
        w = 1.0 / (g["err_nJy"] ** 2)
        f = float((g["flux_nJy"] * w).sum() / w.sum())
        e = float(w.sum() ** -0.5)
        # Add 3% systematic floor for realistic template fitting
        e_sys = math.hypot(e, 0.03 * max(f, 0.0))
        ab = 31.4 - 2.5 * math.log10(f) if f > 0 else np.nan
        ab_e = 1.0857 * e / f if f > 0 else np.nan
        rows.append({
            "mjd": round(float(g["mjd"].mean()), 4),
            "mjd_day": int(day),
            "band": band,
            "n_pts": len(g),
            "flux_nJy": round(f, 2),
            "err_nJy": round(e, 2),
            "err_sys_nJy": round(e_sys, 2),
            "ab": round(ab, 3) if np.isfinite(ab) else np.nan,
            "ab_err": round(ab_e, 3) if np.isfinite(ab_e) else np.nan,
        })
    return pd.DataFrame(rows).sort_values(["mjd", "band"]).reset_index(drop=True)


def fit_sncosmo_templates(
    rubin_nightly: pd.DataFrame,
    roman_rows: pd.DataFrame,
    z_grid: list[float] | None = None,
) -> list[dict[str, Any]]:
    """Fit joint Rubin + Roman transient fluxes with sncosmo SN templates across classes."""
    _ensure_roman_bands()
    # Assemble combined data table in sncosmo flux units (zp=31.4 AB -> nJy!)
    pts = []
    if len(rubin_nightly):
        for r in rubin_nightly.itertuples():
            pts.append((float(r.mjd), f"lsst{r.band}", float(r.flux_nJy), max(float(r.err_sys_nJy), 30.0)))
    for r in roman_rows.itertuples():
        # Use gained flux dflux_nJy if multi-epoch (to remove host galaxy light!), else flux02_nJy
        if pd.notna(r.dflux_nJy) and str(r.ref_epoch) != "":
            if str(r.epoch) == str(r.ref_epoch):
                # Pre-event / reference baseline: 0 +/- err (constrains explosion time!)
                pts.append((float(r.mjd), str(r.filt), 0.0, max(float(r.err02_nJy), 25.0)))
            else:
                pts.append((float(r.mjd), str(r.filt), float(r.dflux_nJy), max(math.hypot(float(r.derr_nJy), 0.04 * abs(float(r.dflux_nJy))), 25.0)))
        else:
            pts.append((float(r.mjd), str(r.filt), float(r.flux02_nJy), max(math.hypot(float(r.err02_nJy), 0.04 * abs(float(r.flux02_nJy))), 25.0)))
    if len(pts) < 3:
        return []
    mjd_arr = np.array([p[0] for p in pts])
    band_arr = [p[1] for p in pts]
    flux_arr = np.array([p[2] for p in pts])
    err_arr = np.array([p[3] for p in pts])

    t_mid = float(np.median(mjd_arr[flux_arr > 2.0 * err_arr])) if (flux_arr > 2.0 * err_arr).any() else float(np.median(mjd_arr))
    if z_grid is None:
        z_grid = [0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1.10, 1.25]

    models = [
        ("Type_Ia_hsiao", "hsiao"),
        ("Type_IIP_nugent", "nugent-sn2p"),
        ("Type_IIn_nugent", "nugent-sn2n"),
        ("Type_Ibc_nugent", "nugent-sn1bc"),
    ]

    results = []
    for label, src_name in models:
        try:
            model = sncosmo.Model(source=src_name)
        except Exception:
            continue
        best = None
        for z in z_grid:
            model.set(z=z)
            # Check wavelength overlap for all points
            valid_idx = []
            for i, b in enumerate(band_arr):
                bp = sncosmo.get_bandpass(b)
                if bp.minwave() >= model.minwave() and bp.maxwave() <= model.maxwave():
                    valid_idx.append(i)
            if len(valid_idx) < 3:
                continue
            m_v = mjd_arr[valid_idx]
            b_v = [band_arr[i] for i in valid_idx]
            f_v = flux_arr[valid_idx]
            e_v = err_arr[valid_idx]

            # Grid search over t0 (peak MJD) in [t_mid - 45, t_mid + 30] in 3-day steps
            t0_best, chi2_best, amp_best = None, 1e18, 1.0
            for t0 in np.arange(t_mid - 45.0, t_mid + 31.0, 3.0):
                model.set(t0=float(t0), amplitude=1.0)
                try:
                    mod_f = np.array([model.bandflux(b, t, zp=31.4, zpsys="ab") for b, t in zip(b_v, m_v)])
                except Exception:
                    continue
                if not np.all(np.isfinite(mod_f)) or np.sum(mod_f > 0) < 2:
                    continue
                w = 1.0 / (e_v ** 2)
                denom = float(np.sum(w * mod_f * mod_f))
                if denom <= 0:
                    continue
                amp = max(float(np.sum(w * f_v * mod_f)) / denom, 1e-12)
                chi2 = float(np.sum(w * (f_v - amp * mod_f) ** 2))
                if chi2 < chi2_best:
                    chi2_best, t0_best, amp_best = chi2, float(t0), amp
            if t0_best is None:
                continue
            # Compute peak rest-frame B absolute magnitude M_B
            model.set(t0=t0_best, amplitude=amp_best)
            try:
                m_b_app = model.source_peakmag("bessellb", "ab")
                dl_pc = COSMO.luminosity_distance(z).to("pc").value
                mu = 5.0 * math.log10(dl_pc / 10.0)
                M_B = m_b_app - mu
            except Exception:
                M_B = np.nan
            dof = max(len(valid_idx) - 2, 1)
            rec = {
                "model": label,
                "z": round(float(z), 3),
                "t0_mjd": round(t0_best, 2),
                "phase_at_61382_rest_d": round((61382.12 - t0_best) / (1.0 + z), 1),
                "amplitude": amp_best,
                "M_B_peak": round(float(M_B), 2) if np.isfinite(M_B) else np.nan,
                "chi2": round(chi2_best, 2),
                "n_pts": len(valid_idx),
                "dof": dof,
                "red_chi2": round(chi2_best / dof, 2),
            }
            if best is None or rec["red_chi2"] < best["red_chi2"]:
                best = rec
        if best is not None:
            results.append(best)
    results.sort(key=lambda r: r["red_chi2"])
    return results


def build_cutouts_and_measure_host(
    cid: str,
    exp_df: pd.DataFrame,
    cut_root: pathlib.Path,
    out_img_dir: pathlib.Path,
) -> dict[str, Any]:
    """Generate north-up/east-left before, active, and difference `.webp` cutouts (<=150 KB)
    for each filter of `cid`, and measure nearest host-galaxy offset in the pre-event stack."""
    out_img_dir.mkdir(parents=True, exist_ok=True)
    sub = exp_df[exp_df["id"] == cid].copy()
    info: dict[str, Any] = {"id": cid, "cutouts": [], "host_check": {}}

    for filt, g in sub.groupby("filt"):
        epochs = sorted(g["epoch"].unique())
        stacks = {}
        for ep in epochs:
            ims = []
            for r in g[g["epoch"] == ep].itertuples():
                npz_p = cut_root / cid / f"{r.name}.npz"
                if not npz_p.exists():
                    continue
                with np.load(str(npz_p)) as z:
                    d_arr = z["data"]
                    q_arr = z["dq"]
                    xy = z["xy"]
                    x0y0 = z["x0y0"]
                    J = z["J"]
                # Exclude exposures with bad core pixel
                if int(r.ncore_ap02) > 0:
                    continue
                nu = m03.resample_north_up(d_arr, q_arr, (float(xy[0] - x0y0[0]), float(xy[1] - x0y0[1])), J, size=61, scale=0.11)
                nu = nu - float(r.bkg)
                ims.append(nu)
            if ims:
                stacks[ep] = np.median(np.stack(ims, axis=0), axis=0)
        if not stacks:
            continue

        # Robust display stretch shared across all epochs of this filter
        epochs = sorted(stacks.keys())
        ref_ep = epochs[0]
        act_ep = epochs[-1]
        ref_im = stacks[ref_ep]
        s_mad = float(1.4826 * np.median(np.abs(ref_im - np.median(ref_im))))
        if not np.isfinite(s_mad) or s_mad <= 0:
            s_mad = 5.0
        vmin, vmax = -2.5 * s_mad, 15.0 * s_mad

        for ep in epochs:
            if ep not in stacks:
                continue
            wp = out_img_dir / f"{cid}_{filt}_{ep}.webp"
            m03.save_cutout_webp(stacks[ep], wp, vmin, vmax, out_px=366, crosshair=True)
            info["cutouts"].append({"filt": filt, "epoch": ep, "path": str(wp), "kb": round(wp.stat().st_size / 1024.0, 1)})

        if len(epochs) >= 2 and act_ep in stacks and ref_ep in stacks:
            # Build combined reference from all earlier epochs before active epoch if 3 epochs!
            early_ims = [stacks[e] for e in epochs[:-1] if e in stacks]
            ref_comb = np.mean(np.stack(early_ims, axis=0), axis=0)
            diff = stacks[act_ep] - ref_comb
            s_diff = float(1.4826 * np.median(np.abs(diff - np.median(diff)))) or s_mad
            wp_d = out_img_dir / f"{cid}_{filt}_diff.webp"
            m03.save_cutout_webp(diff, wp_d, -2.5 * s_diff, 15.0 * s_diff, out_px=366, crosshair=True)
            info["cutouts"].append({"filt": filt, "epoch": "diff", "path": str(wp_d), "kb": round(wp_d.stat().st_size / 1024.0, 1)})

            # Measure diff centroid & nearest host peak in pre-event ref_comb (within 3.0" = 27 px)
            c = 30
            yy, xx = np.mgrid[0:61, 0:61]
            rad_px = np.hypot(xx - c, yy - c)
            # Peak in pre-event stack within 27 px (3.0")
            m_host = rad_px <= 27.0
            sub_ref = np.where(m_host, ref_comb, -1e9)
            hy, hx = np.unravel_index(int(np.argmax(sub_ref)), sub_ref.shape)
            h_sn = float(ref_comb[hy, hx] / s_mad)
            h_off_as = float(math.hypot(hx - c, hy - c) * 0.11)
            # Also peak in diff within 5 px of center
            m_diff = rad_px <= 5.0
            sub_d = np.where(m_diff, diff, -1e9)
            dy, dx = np.unravel_index(int(np.argmax(sub_d)), sub_d.shape)
            d_sn = float(diff[dy, dx] / s_diff)
            d_off_as = float(math.hypot(dx - c, dy - c) * 0.11)
            info["host_check"][filt] = {
                "ref_peak_sn": round(h_sn, 1),
                "ref_peak_offset_arcsec": round(h_off_as, 2),
                "ref_peak_dE_arcsec": round(-(hx - c) * 0.11, 2),
                "ref_peak_dN_arcsec": round((hy - c) * 0.11, 2),
                "diff_peak_sn": round(d_sn, 1),
                "diff_peak_offset_arcsec": round(d_off_as, 2),
            }
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--l2-dir", default=str(WORK_DIR / "l2_phot"))
    ap.add_argument("--out-dir", default=str(WORK_DIR / "vetting"))
    ap.add_argument("--run-crossval", action="store_true")
    a = ap.parse_args()

    l2_dir = pathlib.Path(a.l2_dir)
    out_dir = pathlib.Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    sum_df = pd.read_csv(l2_dir / "forced_summary.csv", dtype={"id": str, "prog": str})
    exp_df = pd.read_csv(l2_dir / "forced_exposures.csv", dtype={"id": str, "prog": str})

    # Apply pre-registered Roman detection cuts R1!
    cand_eval = []
    for cid, g in sum_df.groupby("id"):
        role = str(g["role"].iloc[0])
        progs = ",".join(sorted(set(g["prog"].astype(str))))
        n_epochs = int(g["epoch"].nunique())
        n_filts = int(g["filt"].nunique())
        max_sn = float(g["sn02"].max())
        max_dsn = float(g["dsn"].abs().max()) if g["dsn"].notna().any() else np.nan
        # R1 evaluation
        if n_epochs >= 2:
            # Rising/fading transient: |dSN| >= 5.0 in >= 1 filter, OR (max_sn >= 5.0 and max_dsn >= 3.0 across >=2 filters)
            n_filt_dsn5 = int((g.groupby("filt")["dsn"].apply(lambda s: s.abs().max()) >= 5.0).sum())
            n_filt_dsn3 = int((g.groupby("filt")["dsn"].apply(lambda s: s.abs().max()) >= 3.0).sum())
            pass_r1 = (n_filt_dsn5 >= 1) or (max_sn >= 5.0 and n_filt_dsn3 >= 2)
        else:
            n_filt_sn5 = int((g["sn02"] >= 5.0).sum())
            pass_r1 = (n_filt_sn5 >= 2)
        # Get Dec 8 (or latest) F062 and F158 fluxes
        latest_ep = sorted(g["epoch"].unique())[-1]
        g_lat = g[g["epoch"] == latest_ep]
        f062_row = g_lat[g_lat["filt"] == "f062"]
        f158_row = g_lat[g_lat["filt"] == "f158"]
        cand_eval.append({
            "id": cid,
            "role": role,
            "progs": progs,
            "n_epochs": n_epochs,
            "n_filts": n_filts,
            "max_sn": round(max_sn, 2),
            "max_dsn": round(max_dsn, 2) if np.isfinite(max_dsn) else np.nan,
            "latest_epoch": latest_ep,
            "f062_flux": float(f062_row["flux02_nJy"].iloc[0]) if len(f062_row) else np.nan,
            "f062_dflux": float(f062_row["dflux_nJy"].iloc[0]) if len(f062_row) else np.nan,
            "f062_dsn": float(f062_row["dsn"].iloc[0]) if len(f062_row) else np.nan,
            "f158_flux": float(f158_row["flux02_nJy"].iloc[0]) if len(f158_row) else np.nan,
            "f158_dflux": float(f158_row["dflux_nJy"].iloc[0]) if len(f158_row) else np.nan,
            "f158_dsn": float(f158_row["dsn"].iloc[0]) if len(f158_row) else np.nan,
            "pass_R1": pass_r1,
        })
    eval_df = pd.DataFrame(cand_eval).sort_values(["role", "pass_R1", "max_dsn", "max_sn"], ascending=[True, False, False, False]).reset_index(drop=True)
    eval_df.to_csv(out_dir / "r1_candidate_evaluation.csv", index=False)
    print("=== PRE-REGISTERED ROMAN R1 EVALUATION ===", flush=True)
    print(eval_df.to_string(index=False), flush=True)

    # Check blind positive controls recovery!
    ctrls = eval_df[eval_df["role"] == "positive_control"]
    print(f"\nBlind positive controls passing R1: {int(ctrls['pass_R1'].sum())} / {len(ctrls)}", flush=True)

    survivors = eval_df[eval_df["pass_R1"] & (eval_df["role"] != "positive_control")]["id"].tolist()
    # Also include ANT2026wgixv2wxsofz for offset diagnostic (jumped +651 nJy / 8.7sigma in 0.4" aperture!)
    if "ANT2026wgixv2wxsofz" in set(eval_df["id"]) and "ANT2026wgixv2wxsofz" not in survivors:
        survivors.append("ANT2026wgixv2wxsofz")
    print(f"Novel candidates passing R1 (+0.4\" diagnostic): {len(survivors)} -> {survivors}", flush=True)

    # Run MANDATORY release-wide latent_check_agy.py on EVERY detection exposure of ALL survivors + positive controls!
    to_check = survivors + ctrls["id"].tolist()
    lat_rows = []
    for cid in to_check:
        g_e = exp_df[(exp_df["id"] == cid) & (exp_df["SN_ap02"] >= 3.0)]
        if not len(g_e):
            g_e = exp_df[exp_df["id"] == cid]
        for r in g_e.itertuples():
            lat_rows.append({
                "id": cid, "prog": r.prog, "exp": r.exp, "det": int(r.det),
                "filt": r.filt, "x": float(r.x), "y": float(r.y), "flux_nJy": float(r.F_ap02),
            })
    if lat_rows:
        lat_in = pd.DataFrame(lat_rows)
        lat_in.to_csv(out_dir / "latent_input.csv", index=False)
        if (out_dir / "latent_summary.csv").exists() and (out_dir / "latent_pairs.csv").exists():
            print(f"\n=== REUSING EXISTING LATENT CHECK ({out_dir / 'latent_summary.csv'}) ===", flush=True)
            lsum_df = pd.read_csv(out_dir / "latent_summary.csv")
            print(lsum_df.to_string(index=False), flush=True)
        else:
            print(f"\n=== RUNNING MANDATORY RELEASE-WIDE LATENT CHECK ({len(lat_in)} detection exposures) ===", flush=True)
            pairs_df, lsum_df = latent_check_agy.check_detections(lat_in)
            pairs_df.to_csv(out_dir / "latent_pairs.csv", index=False)
            lsum_df.to_csv(out_dir / "latent_summary.csv", index=False)
            print(lsum_df.to_string(index=False), flush=True)

    # For each novel survivor (plus positive controls): fetch Rubin LC, fit sncosmo, build cutouts & host check!
    detailed = {}
    for cid in to_check:
        print(f"\n--- Detailed Rubin+Roman Analysis: {cid} ---", flush=True)
        rub_df, motion = fetch_rubin_lc(cid)
        rub_n = nightly_rubin_summary(rub_df)
        if len(rub_df):
            rub_df.to_csv(out_dir / f"rubin_alerts_{cid}.csv", index=False)
            rub_n.to_csv(out_dir / f"rubin_nightly_{cid}.csv", index=False)
        rom_sub = sum_df[sum_df["id"] == cid].copy()
        sn_fits = fit_sncosmo_templates(rub_n, rom_sub)
        cut_info = build_cutouts_and_measure_host(cid, exp_df, l2_dir / "cutouts", out_dir / "cutouts_webp")
        detailed[cid] = {
            "role": str(rom_sub["role"].iloc[0]),
            "ra": round(float(exp_df[exp_df["id"] == cid]["ra"].iloc[0]), 6),
            "dec": round(float(exp_df[exp_df["id"] == cid]["dec"].iloc[0]), 6),
            "rubin_motion": motion,
            "n_rubin_alerts": len(rub_df),
            "n_rubin_nightly": len(rub_n),
            "sn_fits": sn_fits,
            "host_check": cut_info["host_check"],
            "n_cutouts_webp": len(cut_info["cutouts"]),
        }
        print(f"  Rubin alerts={len(rub_df)}, motion={motion.get('speed_2sig_upper_arcsec_hr', 'n/a')}\"/hr (2sig), host_check={cut_info['host_check']}", flush=True)
        if sn_fits:
            b0 = sn_fits[0]
            print(f"  Best sncosmo fit: {b0['model']} z={b0['z']} t0={b0['t0_mjd']} M_B={b0['M_B_peak']} chi2/dof={b0['chi2']}/{b0['dof']} ({b0['red_chi2']})", flush=True)

    (out_dir / "detailed_rubin_roman_analysis.json").write_text(json.dumps(detailed, indent=2), encoding="utf-8")

    # Optional 58-source cross-validation on novel survivors!
    if a.run_crossval and survivors:
        print(f"\n=== RUNNING 58-SOURCE CROSS-VALIDATION ON {len(survivors)} NOVEL SURVIVORS ===", flush=True)
        pos_list = []
        for cid in survivors:
            sub_e = exp_df[exp_df["id"] == cid]
            ra = float(sub_e["ra"].iloc[0])
            dec = float(sub_e["dec"].iloc[0])
            utc_s = "2026-12-08T03:00:00" if str(sub_e["prog"].iloc[0]) == "1049" else "2026-10-25T05:00:00"
            pos_list.append((cid, ra, dec, utc_s))
        cv_df = crossval_registry.crossval_positions(pos_list, out_dir / "crossval_58", radius_arcsec=10.0, run_coverage_py=True)
        print(f"Cross-validation complete -> {out_dir / 'crossval_58' / 'crossval_summary.csv'}", flush=True)


if __name__ == "__main__":
    main()
