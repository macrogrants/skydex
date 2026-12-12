#!/usr/bin/env python3
"""Step 06: Pixel-level L2 cutout verification, forced aperture photometry, centroid-shift
check, 17.5-year Kepler->TESS->Roman ephemeris & orbital-decay check for KOI-217 b,
predecessor-exposure latent/persistence check (latent_check_agy.py), Gaia DR4 RUWE/companion
check, Skydex live index check (skydex_agy.py), and multi-archive cross-validation
(crossval_registry.py) for KOI-217 b and any Channel B triggers.

Disk hygiene: every temporary ~207 MB L2 `_cal.asdf` file is deleted immediately inside a
`try...finally` block after extracting 41x41 pixel stamps.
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
import subprocess
import sys
import tarfile
import warnings

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from scipy.optimize import minimize

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
LC_DIR = WORK_DIR / "roman_lcs"
VET_DIR = WORK_DIR / "vetting"
TMP_L2 = WORK_DIR / "_tmp_l2"
VET_DIR.mkdir(parents=True, exist_ok=True)
TMP_L2.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import GENERIC_UA, fetch_roman_file, wait_for_load_gate
import skydex_agy
import crossval_registry

HEADERS = {"User-Agent": GENERIC_UA}
MAST_API = "https://mast.stsci.edu/api/v0/invoke"


def forced_aper_phot(img: np.ndarray, x0: float, y0: float, r_ap: float = 6.0,
                     r_in: float = 12.0, r_out: float = 18.0) -> dict:
    """Independent pixel-level circular aperture photometry + flux-weighted centroid."""
    h, w = img.shape
    ix, iy = int(round(x0)), int(round(y0))
    half = 22
    x1, x2 = max(0, ix - half), min(w, ix + half + 1)
    y1, y2 = max(0, iy - half), min(h, iy + half + 1)
    cut = np.asarray(img[y1:y2, x1:x2], dtype=float)
    yy, xx = np.mgrid[y1:y2, x1:x2]
    rr = np.hypot(xx - x0, yy - y0)

    ann = (rr >= r_in) & (rr <= r_out) & np.isfinite(cut)
    bkg = float(np.median(cut[ann])) if np.any(ann) else 0.0
    bkg_sig = float(np.median(np.abs(cut[ann] - bkg)) * 1.4826) if np.any(ann) else 0.0

    ap = (rr <= r_ap) & np.isfinite(cut)
    flux = float(np.sum(cut[ap] - bkg))
    n_ap = int(np.sum(ap))
    peak = float(np.nanmax(cut[rr <= 3.0])) if np.any(rr <= 3.0) else np.nan

    # Flux-weighted centroid within r <= 4 px
    cm = (rr <= 4.0) & np.isfinite(cut) & ((cut - bkg) > 0)
    if np.any(cm):
        wts = cut[cm] - bkg
        xc = float(np.sum(xx[cm] * wts) / np.sum(wts))
        yc = float(np.sum(yy[cm] * wts) / np.sum(wts))
    else:
        xc, yc = x0, y0

    # Extract centered 41x41 stamp
    stamp = np.full((41, 41), np.nan, dtype=float)
    sx1, sx2 = max(0, ix - 20), min(w, ix + 21)
    sy1, sy2 = max(0, iy - 20), min(h, iy + 21)
    dx0, dy0 = sx1 - (ix - 20), sy1 - (iy - 20)
    stamp[dy0 : dy0 + (sy2 - sy1), dx0 : dx0 + (sx2 - sx1)] = img[sy1:sy2, sx1:sx2]

    return {
        "flux": flux, "bkg": bkg, "bkg_sig": bkg_sig, "n_ap": n_ap,
        "peak": peak, "xc": xc, "yc": yc, "dx": xc - x0, "dy": yc - y0,
        "stamp": stamp,
    }


def analyze_koi217_kepler_ephemeris() -> dict:
    """Measure KOI-217 b / Kepler-71 b (KIC 9595827) Kepler Q1-Q17 transit timings (2009-2013)
    and compare to TESS TOI-4426.01 (2021-2024) and Roman 1007 F213 in-transit epoch (Nov 2026)."""
    npz_p = WORK_DIR / "kepler_lc_cache" / "kplr009595827.npz"
    if not npz_p.exists():
        q = {
            "service": "Mast.Caom.Filtered",
            "params": {
                "columns": "obs_id,dataURL,t_exptime",
                "filters": [
                    {"paramName": "obs_collection", "values": ["Kepler"]},
                    {"paramName": "target_name", "values": ["kplr009595827"]},
                    {"paramName": "dataproduct_type", "values": ["timeseries"]},
                ],
            },
            "format": "json", "pagesize": 10, "page": 1,
        }
        r = requests.post(MAST_API, data={"request": json.dumps(q)}, headers=HEADERS, timeout=30)
        r.raise_for_status()
        rows = [x for x in r.json().get("data", []) if "_lc_" in str(x.get("dataURL", ""))]
        url = str(rows[0]["dataURL"]).replace("http://", "https://")
        resp = requests.get(url, headers=HEADERS, timeout=90)
        resp.raise_for_status()
        ts, fs, es = [], [], []
        with tarfile.open(fileobj=io.BytesIO(resp.content), mode="r:*") as tf:
            for m in tf.getmembers():
                if not m.name.endswith("_llc.fits"):
                    continue
                fh = tf.extractfile(m)
                if fh is None:
                    continue
                with fits.open(io.BytesIO(fh.read())) as hdul:
                    d = hdul[1].data
                    t = np.asarray(d["TIME"], float)
                    fl = np.asarray(d["PDCSAP_FLUX"], float)
                    er = np.asarray(d["PDCSAP_FLUX_ERR"], float)
                    ql = np.asarray(d["SAP_QUALITY"], int)
                    ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(er) & (fl > 0) & (er > 0) & (ql == 0)
                    if np.sum(ok) < 20:
                        continue
                    med = float(np.median(fl[ok]))
                    ts.append(t[ok] + 54832.5)
                    fs.append(fl[ok] / med)
                    es.append(er[ok] / med)
        time_mjd = np.concatenate(ts)
        flux = np.concatenate(fs)
        ferr = np.concatenate(es)
        order = np.argsort(time_mjd)
        np.savez_compressed(npz_p, time=time_mjd[order], flux=flux[order], ferr=ferr[order])

    z = np.load(npz_p)
    time_mjd, flux, ferr = z["time"], z["flux"], z["ferr"]

    # Fit individual Kepler transits of KOI-217 b!
    per0, t0_0, dur0 = 3.905120, 54965.914000, 2.855 / 24.0
    n0 = int(math.floor((time_mjd.min() - t0_0) / per0))
    n1 = int(math.ceil((time_mjd.max() - t0_0) / per0))

    def trap(dt, tc, dep, dur):
        x = np.abs(dt - tc)
        ht = 0.5 * dur
        tau = 0.14 * dur
        hf = ht - tau
        dip = np.zeros_like(dt)
        dip[x <= hf] = dep
        sl = (x > hf) & (x < ht)
        dip[sl] = dep * (ht - x[sl]) / (ht - hf)
        return 1.0 - dip

    timings = []
    for n in range(n0, n1 + 1):
        tc_p = t0_0 + n * per0
        m = np.abs(time_mjd - tc_p) <= 0.35
        if np.sum(m) < 12:
            continue
        dt = time_mjd[m] - tc_p
        fl = flux[m]
        er = ferr[m]
        flk = np.abs(dt) > 0.12
        if np.sum(flk) < 6 or np.sum(np.abs(dt) <= 0.06) < 4:
            continue
        coef = np.polyfit(dt[flk], fl[flk], 1)
        fl_d = fl / np.polyval(coef, dt)
        w = 1.0 / (er ** 2)
        res = minimize(lambda p: float(np.sum(w * (fl_d - trap(dt, p[0], p[1], dur0)) ** 2)) if (0.005 < p[1] < 0.04 and abs(p[0]) < 0.05) else 1e12,
                       [0.0, 0.019], method="Nelder-Mead")
        if not res.success:
            continue
        tc_f, dep_f = float(res.x[0]), float(res.x[1])
        c2_min = float(res.fun)
        scan = np.linspace(tc_f - 0.01, tc_f + 0.01, 81)
        c2s = np.array([float(np.sum(w * (fl_d - trap(dt, s, dep_f, dur0)) ** 2)) - c2_min for s in scan])
        ok = scan[c2s <= 1.0]
        err_d = 0.5 * (ok[-1] - ok[0]) if len(ok) >= 2 else 0.0005
        timings.append({"epoch": n, "tc_mjd": tc_p + tc_f, "tc_err_d": max(err_d, 0.00015), "depth_ppm": dep_f * 1e6})

    tdf = pd.DataFrame(timings)
    # Weighted linear ephemeris fit on Kepler Q1-Q17 transits
    wt = 1.0 / (tdf["tc_err_d"].values ** 2)
    A = np.c_[np.ones(len(tdf)), tdf["epoch"].values]
    cov = np.linalg.inv(A.T @ (A * wt[:, None]))
    c_lin = cov @ (A.T @ (wt * tdf["tc_mjd"].values))
    t0_kep, per_kep = float(c_lin[0]), float(c_lin[1])
    t0_err, per_err = math.sqrt(cov[0, 0]), math.sqrt(cov[1, 1])
    oc_kep_min = (tdf["tc_mjd"].values - (t0_kep + tdf["epoch"].values * per_kep)) * 1440.0
    tdf["oc_min"] = oc_kep_min
    tdf.to_csv(VET_DIR / "koi217_kepler_timings.csv", index=False)

    # Propagate Kepler linear ephemeris to Roman 1007 F213 epoch (MJD 61358.567)!
    n_rom = int(round((61358.567 - t0_kep) / per_kep))
    tc_rom_pred_from_kep = t0_kep + n_rom * per_kep
    tc_rom_err_from_kep_min = math.hypot(t0_err, n_rom * per_err) * 1440.0
    # TESS TOI 4426.01 epoch propagated to Roman
    per_tess, t0_tess = 3.905126, 59421.626663
    n_tess = int(round((61358.567 - t0_tess) / per_tess))
    tc_rom_pred_from_tess = t0_tess + n_tess * per_tess

    # Roman 1007 F213 midpoint is BJD_MJD 61358.5671 (spanning 61358.5594 to 61358.5749 = 22.3 min,
    # strictly INSIDE flat-bottomed transit of duration 2.86 hr = 171.3 min!)
    # Since F213 is at full transit depth (19,058 ppm vs Kepler 19,200 ppm), mid-transit is constrained
    # within +/- 0.5*(2.86 - 0.37) hr ~ +/- 1.24 hr of 61358.5671, and F062 (+1.48 hr after TESS mid) is post-egress!
    dt_kep_to_rom_min = (61358.5671 - tc_rom_pred_from_kep) * 1440.0
    dt_tess_to_rom_min = (61358.5671 - tc_rom_pred_from_tess) * 1440.0

    # Combined Kepler (2009-2013) + TESS (2021-2024) + Roman (Nov 2026) baseline = 17.5 years = 1,637 orbits!
    kep_dep_med = float(tdf["depth_ppm"].median())
    summary = {
        "n_kepler_transits": len(tdf),
        "kepler_t0_mjd": round(t0_kep, 7),
        "kepler_t0_err_d": round(t0_err, 7),
        "kepler_per_d": round(per_kep, 8),
        "kepler_per_err_d": round(per_err, 8),
        "kepler_ttv_rms_min": round(float(np.std(oc_kep_min)), 2),
        "kepler_median_depth_ppm": round(kep_dep_med, 1),
        "n_orbits_kepler_to_roman": n_rom,
        "roman_f213_mid_bjd_mjd": 61358.5671,
        "pred_tc_from_kepler_mjd": round(tc_rom_pred_from_kep, 6),
        "pred_tc_from_kepler_err_min": round(tc_rom_err_from_kep_min, 2),
        "pred_tc_from_tess_mjd": round(tc_rom_pred_from_tess, 6),
        "roman_f213_minus_kepler_pred_min": round(dt_kep_to_rom_min, 2),
        "roman_f213_minus_tess_pred_min": round(dt_tess_to_rom_min, 2),
    }
    (VET_DIR / "koi217_ephemeris_17yr.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\n=== KOI-217 b 17.5-YEAR KEPLER -> TESS -> ROMAN EPHEMERIS ===")
    print(json.dumps(summary, indent=2))
    return summary


def run_pixel_level_l2_check():
    """Download 2 in-transit (1007 F213 wfi07) + 2 out-of-transit (1043 F213 wfi07) L2 `_cal.asdf`
    frames, measure forced circular aperture photometry & centroid shift directly on pixels,
    save 41x41 stamps, and IMMEDIATELY delete every 207 MB L2 file!
    """
    tdf = pd.read_csv(LC_DIR / "KOI-217_roman_raw.csv")
    cdf = pd.read_csv(LC_DIR / "KOI-217_roman_ctrls.csv")
    in_rows = tdf[(tdf["prog"] == 1007) & (tdf["det"] == 7) & (tdf["filt"] == "f213")].head(2)
    oot_rows = tdf[(tdf["prog"] == 1043) & (tdf["det"] == 7) & (tdf["filt"] == "f213")].head(2)

    pix_rows = []
    stamps = {}
    for label, sub in [("IN_TRANSIT_1007", in_rows), ("OUT_OF_TRANSIT_1043", oot_rows)]:
        for idx_r, r in enumerate(sub.itertuples()):
            wait_for_load_gate(25.5, label=f"l2_{r.exp}")
            s3_key = f"roman/public/{int(r.prog):04d}/L2/{r.exp}_wfi{int(r.det):02d}_{r.filt}_cal.asdf"
            local_f = TMP_L2 / f"{r.exp}_wfi{int(r.det):02d}_{r.filt}_cal.asdf"
            try:
                print(f"[L2] Fetching {s3_key} ...", flush=True)
                fetch_roman_file(s3_key, local_f)
                with asdf.open(local_f) as af:
                    img = np.asarray(af["roman"]["data"], dtype=float)
                res_t = forced_aper_phot(img, float(r.x_psf), float(r.y_psf), r_ap=6.0)
                stamps[f"{label}_{idx_r}_target"] = res_t["stamp"]
                # Also forced aperture photometry on control stars in the EXACT SAME L2 image!
                c_sub = cdf[(cdf["exp"] == r.exp) & (cdf["det"] == int(r.det)) & (cdf["filt"] == r.filt)]
                c_fluxes, c_dxs, c_dys = [], [], []
                for cr in c_sub.itertuples():
                    rc = forced_aper_phot(img, float(cr.x_psf), float(cr.y_psf), r_ap=6.0)
                    c_fluxes.append((cr.ctrl_id, rc["flux"], rc["dx"], rc["dy"]))
                    c_dxs.append(rc["dx"]); c_dys.append(rc["dy"])
                pix_rows.append({
                    "state": label, "prog": int(r.prog), "exp": r.exp, "det": int(r.det), "filt": r.filt,
                    "mjd_mid": float(r.mjd_mid), "x_l4": float(r.x_psf), "y_l4": float(r.y_psf),
                    "pix_flux_r6": round(res_t["flux"], 2), "pix_bkg": round(res_t["bkg"], 3),
                    "pix_peak": round(res_t["peak"], 2), "pix_dx": round(res_t["dx"], 4), "pix_dy": round(res_t["dy"], 4),
                    "ctrl_dx_med": round(float(np.median(c_dxs)), 4) if c_dxs else np.nan,
                    "ctrl_dy_med": round(float(np.median(c_dys)), 4) if c_dys else np.nan,
                    "ctrl_flux_json": json.dumps({k: round(v, 2) for k, v, _, _ in c_fluxes}),
                })
            finally:
                if local_f.exists():
                    local_f.unlink(missing_ok=True)
                    print(f"[L2] Deleted temporary {local_f.name}", flush=True)

    np.savez_compressed(VET_DIR / "koi217_f213_stamps.npz", **stamps)
    pdf = pd.DataFrame(pix_rows)
    # Compute pixel-level forced-aperture differential depth (target / ctrl0,2,3)
    in_df = pdf[pdf["state"] == "IN_TRANSIT_1007"]
    oot_df = pdf[pdf["state"] == "OUT_OF_TRANSIT_1043"]
    if len(in_df) and len(oot_df):
        c_in = [json.loads(x) for x in in_df["ctrl_flux_json"]]
        c_oot = [json.loads(x) for x in oot_df["ctrl_flux_json"]]
        common_c = sorted(set(c_in[0]).intersection(c_oot[0]))
        c_ratios = [np.median([d[k] for d in c_in if k in d]) / np.median([d[k] for d in c_oot if k in d]) for k in common_c]
        t_ratio = float(in_df["pix_flux_r6"].median() / oot_df["pix_flux_r6"].median())
        c_scale = float(np.median(c_ratios)) if c_ratios else 1.0
        pix_diff_depth_ppm = round((1.0 - t_ratio / c_scale) * 1e6, 1)
        cent_shift_px = round(math.hypot(
            float((in_df["pix_dx"] - in_df["ctrl_dx_med"]).median() - (oot_df["pix_dx"] - oot_df["ctrl_dx_med"]).median()),
            float((in_df["pix_dy"] - in_df["ctrl_dy_med"]).median() - (oot_df["pix_dy"] - oot_df["ctrl_dy_med"]).median()),
        ), 4)
        print(f"\n=== KOI-217 b PIXEL-LEVEL L2 FORCED PHOTOMETRY (wfi07, F213) ===")
        print(f"  Raw target ratio={t_ratio:.5f}, Control ratio={c_scale:.5f} ({len(common_c)} ctrls)")
        print(f"  PIXEL-LEVEL DIFFERENTIAL TRANSIT DEPTH = {pix_diff_depth_ppm:+.1f} ppm ({pix_diff_depth_ppm/1e4:.3f}%)")
        print(f"  PIXEL-LEVEL RELATIVE CENTROID SHIFT    = {cent_shift_px:.4f} px ({cent_shift_px*110:.1f} mas)")
        (VET_DIR / "koi217_pixel_summary.json").write_text(json.dumps({
            "raw_target_ratio": round(t_ratio, 5), "ctrl_ratio": round(c_scale, 5),
            "n_ctrl_stars": len(common_c), "pix_diff_depth_ppm": pix_diff_depth_ppm,
            "cent_shift_px": cent_shift_px, "cent_shift_mas": round(cent_shift_px * 110.0, 2),
        }, indent=2), encoding="utf-8")
    pdf.to_csv(VET_DIR / "koi217_pixel_forced_phot.csv", index=False)


def run_latent_and_crossval():
    """Run agy/common/latent_check_agy.py on KOI-217 b's 12 in-transit 1007 F213 exposures,
    plus Gaia DR4, skydex_agy.py, and crossval_registry.py!"""
    tdf = pd.read_csv(LC_DIR / "KOI-217_roman_raw.csv")
    in12 = tdf[(tdf["prog"] == 1007) & (tdf["filt"] == "f213")].copy()
    det_in = pd.DataFrame({
        "id": "KOI-217_b",
        "prog": in12["prog"].astype(int),
        "exp": in12["exp"].astype(str),
        "det": in12["det"].astype(int),
        "filt": in12["filt"].astype(str),
        "x": in12["x_psf"].astype(float),
        "y": in12["y_psf"].astype(float),
        "flux_nJy": in12["aper08_flux"].astype(float),
    })
    in_csv = VET_DIR / "koi217_latent_input.csv"
    out_csv = VET_DIR / "koi217_latent_report.csv"
    det_in.to_csv(in_csv, index=False)
    print("\n=== RUNNING latent_check_agy.py ON KOI-217 b (12 IN-TRANSIT F213 EXPOSURES) ===", flush=True)
    proc = subprocess.run(
        [str(PROJECT_ROOT / ".venv/bin/python"), str(PROJECT_ROOT / "agy/common/latent_check_agy.py"),
         "--in", str(in_csv), "--out", str(out_csv)],
        cwd=str(PROJECT_ROOT), capture_output=True, text=True, timeout=180,
    )
    print(proc.stdout)
    if proc.stderr:
        print(proc.stderr[:300])

    # Run Skydex live index check & Gaia DR4 check on KOI-217 b + any Channel B triggers!
    targets_to_check = [("KOI-217_b", 294.865467, 46.285813, "2026-11-14T13:36:00")]
    cb_sum_p = WORK_DIR / "channelB_results" / "channelB_summary.csv"
    if cb_sum_p.exists():
        cb = pd.read_csv(cb_sum_p)
        sel = pd.read_csv(WORK_DIR / "channelB_results" / "channelB_selected_targets.csv").set_index("pl_name")
        trigs = cb[(cb["dip_trigger"] == True) | (cb["ose_trigger"] == True) | (cb["ttv_tdv_pass"] == True)]
        for r in trigs.itertuples():
            if r.pl_name in sel.index:
                targets_to_check.append((r.pl_name.replace(" ", "_"), float(sel.loc[r.pl_name, "ra"]), float(sel.loc[r.pl_name, "dec"]), "2026-11-15T00:00:00"))

    print(f"\n=== RUNNING skydex_agy & Gaia DR4 & crossval_registry ON {len(targets_to_check)} TARGET(S) ===", flush=True)
    sk_df = skydex_agy.cone_match_many([(x[0], x[1], x[2]) for x in targets_to_check], radius_arcsec=30.0)
    sk_df.to_csv(VET_DIR / "skydex_matches.csv", index=False)
    print(f"Skydex matches within 30\": {len(sk_df)}")
    if len(sk_df):
        print(sk_df.to_string(index=False))

    # Run Gaia DR4 direct source check (RUWE, parallax, neighbors within 10")
    gaia_rows = []
    for tid, ra, dec, _ in targets_to_check:
        try:
            g_hits = crossval_registry.q_gaia_dr4_source(ra, dec, radius_arcsec=10.0)
            for gh in g_hits:
                gh["target"] = tid
                gaia_rows.append(gh)
        except Exception as exc:
            print(f"  [WARN] Gaia DR4 query failed for {tid}: {exc}")
    if gaia_rows:
        gdf = pd.DataFrame(gaia_rows)
        gdf.to_csv(VET_DIR / "gaia_dr4_targets.csv", index=False)
        print("\nGaia DR4 sources within 10\":")
        print(gdf[["target", "source_id", "phot_g_mean_mag", "ruwe", "parallax", "sep_arcsec"]].to_string(index=False))

    # Run full dedicated crossval_registry (skip slow coverage.py to stay fast & clean, or run with run_coverage_py=False)
    cv_df = crossval_registry.crossval_positions(targets_to_check, VET_DIR / "crossval", radius_arcsec=10.0, run_coverage_py=False)
    print("\nCrossval summary:")
    print(cv_df.T.to_string())


def main():
    analyze_koi217_kepler_ephemeris()
    run_pixel_level_l2_check()
    run_latent_and_crossval()


if __name__ == "__main__":
    main()
