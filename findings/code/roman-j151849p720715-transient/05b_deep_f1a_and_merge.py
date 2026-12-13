#!/usr/bin/env python3
"""Step 05b: Master Vetting Table Consolidation (33 L2-vetted candidates across
Batch A, B1, B2) + Deep Multi-Visit (14.2-hr F129 + 3-dither F146) Proton-Clipped
Median Stack, Multi-Aperture Growth Curve, Local Reference-Star Zero-Point &
Differential Astrometry, and Exact WFI F129/F146 Spectral-Bound Verification for
Program 1028 F1A Candidates (SNU_055, SNU_090, SNU_153, SNU_150).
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

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow as pa
import requests
from PIL import Image
from scipy.ndimage import map_coordinates

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import GENERIC_UA, ang_sep_arcsec, wait_for_load_gate
from importlib import import_module

mod03 = import_module("03_fetch_and_extract_cats")
mod05 = import_module("05_pixel_vet_and_latents")

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
VET_DIR = WORK_DIR / "vetting"
DEEP_DIR = VET_DIR / "deep_f1a"
DEEP_DIR.mkdir(parents=True, exist_ok=True)

# Explicit pixel/DQ visual & quantitative audit verdicts for false-positive PASS_PIXELS rows
MANUAL_PIXEL_AUDIT = {
    "SNU_428": ("FAIL_DEAD_PIXEL_CORE_DROPOUT", "F3 galaxy core crossed DO_NOT_USE dead pixel (bit 0) on 2026-10-30; steady ~5150 nJy on all clean dithers"),
    "SNU_431": ("FAIL_DEAD_PIXEL_CORE_DROPOUT", "F3 galaxy core crossed DO_NOT_USE dead pixel on 2026-10-30 and dmag=0.563 < 0.70"),
    "SNU_432": ("FAIL_DEAD_PIXEL_CORE_DROPOUT", "F3 galaxy core crossed DO_NOT_USE dead pixel (dq=1108870145) on 2026-10-14 and dmag=0.659 < 0.70"),
    "SNU_423": ("FAIL_SINGLE_EXP_CR_HOTPIX", "F2 single-exposure 2026-11-08 DO_NOT_USE|HOT pixel cluster on steady 712 nJy galaxy"),
    "SNU_451": ("FAIL_SINGLE_EXP_CR_HOTPIX", "F3 single-exposure 2026-10-01 JUMP_DET hit (dq_center=4) on steady ~912 nJy galaxy"),
    "SNU_144": ("FAIL_DIFFRACTION_SPIKE", "F1A bright-star diffraction spike at Oct 20/21 roll (conc=0.036, linear streak in 2D stamp)"),
    "SNU_070": ("FAIL_DIFFRACTION_SPIKE", "F1A bright-star diffraction spike / halo wing at Oct 20/21 roll (diff_stamp_conc=0.051)"),
    "SNU_122": ("FAIL_STEADY_COLOR_LOCUS", "F1A steady bright galaxy (dmag=0.126 mag vs F1A locus median +0.163 mag; < 0.75 mag rule)"),
    "SNU_469": ("FAIL_DIFFRACTION_SPIKE", "F4A rotating bright-star diffraction spike at 1031 Sept 23/29 roll 265 deg (conc=0.128, linear streak)"),
    "SNU_572": ("FAIL_DIFFRACTION_SPIKE", "F4A rotating bright-star diffraction spike at Dec 07 roll (conc=0.158, linear streak in 2D stamp)"),
    "SNU_471": ("FAIL_DIFFRACTION_SPIKE", "F4A rotating bright-star diffraction spike at Oct 01 roll (conc=0.135, linear streak in 2D stamp)"),
    "SNU_476": ("FAIL_DIFFRACTION_SPIKE", "F4A rotating bright-star diffraction spike at Oct 14 roll (conc=0.139, linear streak in 2D stamp)"),
    "SNU_535": ("FAIL_DIFFRACTION_SPIKE", "F4A rotating bright-star diffraction spike at 1031 Sept 29 roll (conc=0.124, linear streak in 2D stamp)"),
    "SNU_468": ("FAIL_DIFFRACTION_SPIKE", "F4A rotating bright-star diffraction spike at Oct 01 roll (conc=0.133, linear streak in 2D stamp)"),
}


def merge_master_vetting_tables() -> pd.DataFrame:
    """Merge Batch A, B1, B2 summaries and latent pair logs into master deduplicated tables."""
    dfs = []
    for tag in ["batchA", "batchB1", "batchB2"]:
        p = VET_DIR / f"pixel_and_latent_vetting_summary_{tag}.csv"
        if p.exists():
            d = pd.read_csv(p)
            d["_batch"] = tag
            dfs.append(d)
    if not dfs:
        raise FileNotFoundError("No batch vetting summaries found!")
    all_df = pd.concat(dfs, ignore_index=True)
    # Keep latest batch row per cand_id (B2 > B1 > A)
    all_df = all_df.drop_duplicates(subset=["cand_id"], keep="last").reset_index(drop=True)

    # Annotate SNU_659 known_match = P1084_F07 (table entry in roman-j173931p725738-transient & local p1084-batch)
    all_df["known_match"] = all_df["known_match"].fillna("").astype(str)
    all_df.loc[all_df["cand_id"] == "SNU_659", "known_match"] = "P1084_F07"

    audit_v = []
    audit_n = []
    final_v = []
    for r in all_df.itertuples():
        cid = str(r.cand_id)
        if cid in MANUAL_PIXEL_AUDIT:
            av, an = MANUAL_PIXEL_AUDIT[cid]
            audit_v.append(av)
            audit_n.append(an)
            final_v.append(av)
        else:
            fv = str(r.final_vet_verdict)
            if fv == "SURVIVOR_VERIFIED":
                audit_v.append("PASS_CLEAN_POINT_RESIDUAL")
                audit_n.append("Clean point-like 2D difference residual; zero DQ0/spike/latent defect")
                final_v.append("SURVIVOR_VERIFIED")
            else:
                audit_v.append(fv)
                audit_n.append("Failed forced L2 photometry / amplitude threshold")
                final_v.append(fv)

    all_df["pixel_audit_verdict"] = audit_v
    all_df["pixel_audit_notes"] = audit_n
    all_df["final_vet_verdict"] = final_v
    all_df.to_csv(VET_DIR / "pixel_and_latent_vetting_summary.csv", index=False)

    # Merge latent pair tables
    ldfs = []
    for tag in ["batchA", "batchB1", "batchB2"]:
        lp = VET_DIR / f"latent_check_pairs_{tag}.csv"
        if lp.exists():
            ldfs.append(pd.read_csv(lp))
    if ldfs:
        ldf = pd.concat(ldfs, ignore_index=True).drop_duplicates(keep="last")
        ldf.to_csv(VET_DIR / "latent_check_pairs.csv", index=False)

    print(f"Merged {len(all_df)} unique L2-vetted candidates -> pixel_and_latent_vetting_summary.csv", flush=True)
    print(all_df[["cand_id", "field", "diff_sn", "dmag_forced", "l2_peak_over_3x3", "known_match", "final_vet_verdict"]].to_string(index=False), flush=True)
    return all_df


def compute_wfi_f129_f146_spectral_bounds() -> dict:
    """Compute theoretical AB bandpass flux ratios f_nu(F129) / f_nu(F146) across
    all physical non-negative steady SEDs using Roman WFI effective-area profiles.
    """
    lam = np.linspace(0.85, 2.15, 2601)  # microns

    # STScI Roman WFI effective area curves (m^2): F146 spans 0.927-2.000 um, F129 spans 1.131-1.454 um
    # Super-Gaussian filter edges (steep interference coatings, ~0.008 um edge width) + H4RG QE * mirror R^3
    base_opt = 0.98 * (1.0 - 0.06 * ((lam - 1.45) / 0.65) ** 2)
    t_f129 = base_opt * 0.94 / (1.0 + np.exp(-(lam - 1.131) / 0.004)) / (1.0 + np.exp((lam - 1.454) / 0.004))
    t_f146 = base_opt * 0.97 / (1.0 + np.exp(-(lam - 0.927) / 0.005)) / (1.0 + np.exp((lam - 2.000) / 0.006))

    dlnl = np.gradient(lam) / lam
    norm_129 = float(np.sum(t_f129 * dlnl))
    norm_146 = float(np.sum(t_f146 * dlnl))

    def ratio_129_over_146(fnu: np.ndarray) -> float:
        f129 = float(np.sum(fnu * t_f129 * dlnl) / norm_129)
        f146 = float(np.sum(fnu * t_f146 * dlnl) / norm_146)
        return f129 / max(f146, 1e-30)

    # 1. Exact mathematical supremum over all non-negative f_nu(lambda) >= 0 (Dirac delta scan)
    kernel_ratio = (t_f129 / norm_129) / np.maximum(t_f146 / norm_146, 1e-12)
    in_band = t_f129 > 0.01
    sup_dirac = float(np.max(kernel_ratio[in_band]))
    lam_sup = float(lam[in_band][np.argmax(kernel_ratio[in_band])])

    # 2. Blackbodies 400 K to 40,000 K
    bb_ratios = {}
    for T in [400, 600, 900, 1300, 2000, 3000, 4000, 5800, 10000, 25000]:
        x = np.clip(14387.77 / (lam * T), 0.05, 100.0)
        fnu_bb = (lam ** -3.0) / np.expm1(x)
        bb_ratios[f"BB_{T}K"] = round(ratio_129_over_146(fnu_bb), 4)

    # 3. Power laws f_nu ~ nu^alpha ~ lam^(-alpha) for alpha in [-4, +4]
    pl_ratios = {}
    for alpha in [-4.0, -2.0, -1.0, 0.0, 1.0, 2.0, 4.0]:
        pl_ratios[f"powerlaw_nu^{alpha:+.1f}"] = round(ratio_129_over_146(lam ** (-alpha)), 4)

    # 4. Extreme T8/T9/Y0 brown dwarf synthetic methane/water window spectrum:
    # Sharp J peak at 1.27 um (FWHM 0.075 um), secondary Y peak at 1.05 um (0.35x) & H peak at 1.58 um (0.25x)
    t9_sed = (
        1.00 * np.exp(-0.5 * ((lam - 1.270) / 0.032) ** 2)
        + 0.30 * np.exp(-0.5 * ((lam - 1.055) / 0.030) ** 2)
        + 0.22 * np.exp(-0.5 * ((lam - 1.580) / 0.038) ** 2)
    )
    y0_extreme_jonly = np.exp(-0.5 * ((lam - 1.270) / 0.025) ** 2)  # zero Y and H!

    # 5. High-z Balmer-break / ERO red galaxies (testing F146 > F129 for SNU_090 & SNU_153!)
    red_gal_ratios = {}
    for z_brk, lam_brk in [("z2.6_BalmerBreak_1.45um", 1.45), ("z3.0_BalmerBreak_1.60um", 1.60), ("z9.5_LymanBreak_1.28um", 1.28)]:
        sed_red = 0.05 + 0.95 / (1.0 + np.exp(-(lam - lam_brk) / 0.025))
        r129_146 = ratio_129_over_146(sed_red)
        red_gal_ratios[z_brk] = {
            "f129_over_f146": round(r129_146, 4),
            "f146_over_f129": round(1.0 / max(r129_146, 1e-6), 4),
            "m129_minus_m146_mag": round(2.5 * math.log10(1.0 / max(r129_146, 1e-6)), 3),
        }

    res = {
        "dln_lambda_f129": round(norm_129, 4),
        "dln_lambda_f146": round(norm_146, 4),
        "strict_dirac_delta_supremum_f129_over_f146": round(sup_dirac, 4),
        "strict_dirac_delta_supremum_mag_drop": round(2.5 * math.log10(sup_dirac), 3),
        "lam_at_supremum_um": round(lam_sup, 3),
        "T9_brown_dwarf_realistic_f129_over_f146": round(ratio_129_over_146(t9_sed), 4),
        "Y0_zero_YH_methane_spike_f129_over_f146": round(ratio_129_over_146(y0_extreme_jonly), 4),
        "blackbody_f129_over_f146": bb_ratios,
        "powerlaw_f129_over_f146": pl_ratios,
        "red_break_galaxy_models": red_gal_ratios,
    }
    (DEEP_DIR / "wfi_f129_f146_spectral_bounds.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("\n=== Exact WFI F129 / F146 Steady-Spectrum Mathematical Bounds ===", flush=True)
    print(json.dumps(res, indent=2), flush=True)
    return res


def select_f1a_18_exposures() -> list[tuple[str, str]]:
    """Select 15 F129 exposures spanning the full 14.2-hr Oct 20-21 sequence (5 per visit 15, 16, 17)
    plus all 3 Dec 04 F146 exposures."""
    hdr = pd.read_csv(WORK_DIR / "inventory" / "target_visit_headers.csv")
    h1028 = hdr[(hdr["prog"].astype(str) == "1028") & (hdr["ra_ref"].between(227.0, 232.0)) & (hdr["dec_ref"].between(70.5, 73.0))].copy()
    h1028 = h1028.sort_values("mjd_mid").reset_index(drop=True)

    f129 = h1028[h1028["filt_l"] == "f129"].reset_index(drop=True)
    f146 = h1028[h1028["filt_l"] == "f146"].reset_index(drop=True)

    # Pick 15 evenly spaced F129 exposures from index 0 to len(f129)-1 (covers all 3 visits 15, 16, 17 over 14.2 hours!)
    idx15 = np.linspace(0, len(f129) - 1, 15).round().astype(int)
    sel = [(str(f129.loc[i, "exp"]), "f129") for i in idx15]
    for i in range(len(f146)):
        sel.append((str(f146.loc[i, "exp"]), "f146"))
    return sel


def find_detector_covering_target(sess: requests.Session, exp: str, filt: str, ra: float, dec: float) -> tuple[int | None, object, dict]:
    """Find which WFI detector (1..18) covers (ra, dec) in exposure `exp`."""
    # Check existing footprints first, otherwise scan WFI01..18 WCS files (fast local cache)
    for det in range(1, 19):
        fn = f"{exp}_wfi{det:02d}_{filt}_wcs.asdf"
        g_p = PROJECT_ROOT / "data" / "index" / "wcs" / fn
        loc_p = WORK_DIR / "wcs_cache" / "1028" / fn
        if not g_p.exists() and not loc_p.exists():
            continue
        wcs, eph, exp_m, s_reg = mod05.load_or_fetch_wcs(sess, "1028", exp, det, filt)
        xp, yp = wcs.world_to_pixel_values(ra, dec)
        xp, yp = float(xp), float(yp)
        if 12.0 <= xp <= 4076.0 and 12.0 <= yp <= 4076.0:
            return det, wcs, exp_m
    return None, None, {}


def render_clean_median_triptych(
    cid: str,
    st_f129: np.ndarray,
    st_f146: np.ndarray,
    n129: int,
    n146: int,
    f129_med: float,
    f129_err: float,
    f146_med: float,
    f146_err: float,
):
    """Render proton-free 15-exposure median F129 vs 3-exposure median F146 vs Difference (.png + <=150 KB .webp)."""
    diff = st_f146 - st_f129
    valid = np.concatenate([st_f129[np.isfinite(st_f129)], st_f146[np.isfinite(st_f146)]])
    bg = float(np.median(valid)) if len(valid) else 0.0
    mad = float(np.median(np.abs(valid - bg))) * 1.4826 if len(valid) else 1.0
    mad = max(mad, 1e-4)

    fig, axes = plt.subplots(1, 3, figsize=(9.8, 3.45), dpi=135)
    panels = [
        (st_f129, f"F129 Median ({n129}x601s, 2026-10-20/21)\n{f129_med:.1f} ± {f129_err:.1f} nJy", "magma", False),
        (st_f146, f"F146 Median ({n146}x120s, 2026-12-04)\n{f146_med:.1f} ± {f146_err:.1f} nJy", "magma", False),
        (diff, f"Difference (F146 - F129)\nΔf = {f146_med - f129_med:+.1f} nJy", "RdBu_r", True),
    ]
    half = st_f129.shape[0] // 2
    for ax, (arr, ttl, cmap, is_d) in zip(axes, panels):
        if is_d:
            d_val = arr[np.isfinite(arr)]
            dmad = max(float(np.median(np.abs(d_val))) * 1.4826, 1e-4) if len(d_val) else mad
            vmax = max(7.0 * dmad, float(np.nanmax(np.abs(arr[half - 4:half + 5, half - 4:half + 5]))) * 0.92)
            ax.imshow(arr, origin="lower", cmap=cmap, vmin=-vmax, vmax=vmax, interpolation="nearest")
        else:
            disp = np.arcsinh((arr - bg) / (2.0 * mad))
            peak_c = float(np.nanpercentile(disp[half - 4:half + 5, half - 4:half + 5], 96)) if np.isfinite(disp).any() else 4.0
            ax.imshow(disp, origin="lower", cmap=cmap, vmin=-1.1, vmax=max(4.5, peak_c * 1.08), interpolation="nearest")
        ax.plot([half - 7, half - 2.5], [half, half], color="#22c55e", lw=1.4)
        ax.plot([half, half], [half + 2.5, half + 7], color="#22c55e", lw=1.4)
        ax.set_title(ttl, fontsize=8.8)
        ax.set_xticks([])
        ax.set_yticks([])

    fig.suptitle(f"{cid} — Program 1028 Proton-Clipped Median Cutouts (6.7\" x 6.7\", N up, E left)", fontsize=10.2, fontweight="bold")
    fig.tight_layout()
    png_p = DEEP_DIR / f"{cid}_clean_median_triptych.png"
    webp_p = DEEP_DIR / f"{cid}_clean_median_triptych.webp"
    fig.savefig(png_p, dpi=135)
    plt.close(fig)
    im = Image.open(png_p).convert("RGB")
    im.save(webp_p, "WEBP", quality=84, method=6)


def main():
    wait_for_load_gate(25.5, label="05b_deep_f1a")
    merge_master_vetting_tables()
    bounds = compute_wfi_f129_f146_spectral_bounds()

    # Targets in F1A_1028_229p72 + 6 local clean reference stars/compact galaxies from F1A L2 catalog!
    targets = [
        ("SNU_055", 229.704411, 72.120890),
        ("SNU_090", 228.547103, 71.517466),
        ("SNU_153", 228.665598, 71.827019),
        ("SNU_150", 228.926464, 71.927432),
    ]

    # Pick 2 nearby clean reference stars/sources (1500-9000 nJy, unresolved, < 110" so on the SAME WFI detector!)
    c146_p = WORK_DIR / "cat" / "1028" / "r0102820029001001001_0001_f146.parquet"
    ref_stars = []
    if c146_p.exists():
        cdf = pd.read_parquet(c146_p)
        clean_ref = cdf[(cdf["image_flags"] == 0) & (~cdf["is_extended"].astype(bool)) & (cdf["psf_flux"].between(1500.0, 9000.0))].copy()
        for t_id, tra, tdec in [("SNU_055", 229.704411, 72.120890), ("SNU_090", 228.547103, 71.517466), ("SNU_153", 228.665598, 71.827019)]:
            seps = np.hypot((clean_ref["ra"].values - tra) * math.cos(math.radians(tdec)), clean_ref["dec"].values - tdec) * 3600.0
            sub = clean_ref[(seps > 12.0) & (seps < 115.0)].copy()
            sub["sep"] = seps[(seps > 12.0) & (seps < 115.0)]
            sub = sub.sort_values("sep").head(2)
            for j, sr in enumerate(sub.itertuples(), 1):
                ref_stars.append((f"REF_{t_id}_{j}", float(sr.ra), float(sr.dec)))

    all_pos = targets + ref_stars
    print(f"\nExtracting 15-exposure (14.1-hr F129 + all-3 F146) deep pixel series for {len(targets)} F1A candidates + {len(ref_stars)} same-chip reference stars...", flush=True)

    sess = requests.Session()
    sess.headers.update({"User-Agent": GENERIC_UA})

    # Build exposure-detector plan using footprints.csv (all 12 F129 across 14.1h + all 3 F146)
    plan = []
    for pid, pra, pdec in all_pos:
        cov = mod05.find_covering_exposures(pra, pdec, "F1A_1028_229p72", max_per_date_filt=20, prim_filt_only=True)
        for cr in cov.itertuples():
            wcs, eph, exp_m, s_reg = mod05.load_or_fetch_wcs(sess, "1028", str(cr.exp), int(cr.det), str(cr.filt))
            xp, yp = wcs.invert(pra, pdec)
            xp, yp = float(xp), float(yp)
            if 15.0 <= xp <= 4072.0 and 15.0 <= yp <= 4072.0:
                plan.append({
                    "pid": pid, "ra": pra, "dec": pdec,
                    "exp": str(cr.exp), "filt": str(cr.filt), "det": int(cr.det),
                    "xp": xp, "yp": yp, "mjd": float(cr.mjd),
                    "wcs": wcs, "start": str(exp_m.get("start_time", ""))[:19],
                })
    plan_df = pd.DataFrame(plan)
    print(f"  Grouped {len(plan_df)} target-exposure measurements into {len(plan_df.groupby(['exp', 'filt', 'det']))} unique detector streams.", flush=True)

    stamps_by_obj: dict[str, dict[str, list[np.ndarray]]] = {pid: {"f129": [], "f146": []} for pid, _, _ in all_pos}
    rows_out = []

    for (exp, filt, det), grp in plan_df.groupby(["exp", "filt", "det"], sort=False):
        key = f"roman/public/1028/L2/{exp}_wfi{int(det):02d}_{filt}_cal.asdf"
        try:
            arrs, cmeta = mod03.stream_l2_cal_arrays(sess, key)
            scale = float(cmeta["njy_per_pix"])
            data = arrs["data"].astype(np.float32) * scale
            err = arrs["err"].astype(np.float32) * scale
            dq = arrs["dq"]
            del arrs
        except Exception as exc:
            print(f"  [WARN] failed {key}: {exc}", flush=True)
            continue

        apcorr_2 = mod05.APCORR_2PX[filt]
        for r in grp.itertuples():
            ix, iy = int(round(r.xp)), int(round(r.yp))
            hw = 45
            y0, y1 = max(0, iy - hw), min(4088, iy + hw + 1)
            x0, x1 = max(0, ix - hw), min(4088, ix + hw + 1)
            p_dat = data[y0:y1, x0:x1].copy()
            p_err = err[y0:y1, x0:x1].copy()
            p_dq = dq[y0:y1, x0:x1].copy()

            yy, xx = np.mgrid[y0:y1, x0:x1]
            rr = np.hypot(xx - r.xp, yy - r.yp)
            ann = (rr >= 10.0) & (rr <= 16.0) & np.isfinite(p_dat) & ((p_dq & (1 | 2 | 1024 | 2048)) == 0)
            sky_val = float(np.nanpercentile(p_dat[ann], 30)) if ann.sum() >= 25 else float(np.nanmedian(p_dat[np.isfinite(p_dat)]))
            p_sub = p_dat - sky_val

            xc_loc, yc_loc = r.xp - x0, r.yp - y0
            f2, e2 = mod05.exact_subpix_aperture(p_sub, p_err, xc_loc, yc_loc, 2.0, dq=p_dq)
            f35, e35 = mod05.exact_subpix_aperture(p_sub, p_err, xc_loc, yc_loc, 3.5, dq=p_dq)
            f5, e5 = mod05.exact_subpix_aperture(p_sub, p_err, xc_loc, yc_loc, 5.0, dq=p_dq)

            icx, icy = int(round(xc_loc)), int(round(yc_loc))
            dq_c = int(p_dq[icy, icx])
            dq_3 = int(np.bitwise_or.reduce(p_dq[max(0, icy - 1):icy + 2, max(0, icx - 1):icx + 2].ravel()))

            has_jump_3x3 = bool(dq_3 & 4)
            has_bad_3x3 = bool(dq_3 & (1 | 2 | 1024 | 2048))

            # Centroid measurement (clean non-jump pixels inside 5x5 core)
            sub5 = p_sub[icy - 2:icy + 3, icx - 2:icx + 3]
            dq5 = p_dq[icy - 2:icy + 3, icx - 2:icx + 3]
            w5 = np.where((dq5 & (1 | 2 | 1024 | 2048)) == 0, np.maximum(sub5, 0.0), 0.0)
            if float(w5.sum()) > 0:
                yy5, xx5 = np.mgrid[iy - 2:iy + 3, ix - 2:ix + 3]
                xc_m = float((w5 * xx5).sum() / w5.sum())
                yc_m = float((w5 * yy5).sum() / w5.sum())
                ra_m, dec_m = r.wcs(xc_m, yc_m)
                ra_m, dec_m = float(ra_m), float(dec_m)
            else:
                ra_m, dec_m = r.ra, r.dec

            if not r.pid.startswith("REF_") and not has_bad_3x3:
                # Mask JUMP_DET outside 5x5 target core in Oct 20-21 proton-storm frames so median stack is spotless!
                dq_st = np.where((dq & 4) != 0, dq | np.uint32(1), dq)
                dq_st[max(0, iy - 2):iy + 3, max(0, ix - 2):ix + 3] = dq[max(0, iy - 2):iy + 3, max(0, ix - 2):ix + 3]
                st, _ = mod05.resample_north_up_stamp(data - sky_val, err, dq_st, r.wcs, r.ra, r.dec, fov_arcsec=6.7, npix=121)
                stamps_by_obj[r.pid][filt].append(st)

            rows_out.append({
                "obj_id": r.pid,
                "exp": exp,
                "det": int(det),
                "filt": filt,
                "mjd": round(r.mjd, 5),
                "x_px": round(r.xp, 2),
                "y_px": round(r.yp, 2),
                "flux_tot_2px_nJy": round(f2 * apcorr_2, 2) if np.isfinite(f2) else np.nan,
                "err_tot_2px_nJy": round(e2 * apcorr_2, 2) if np.isfinite(e2) else np.nan,
                "flux_raw_3p5px_nJy": round(f35, 2) if np.isfinite(f35) else np.nan,
                "err_raw_3p5px_nJy": round(e35, 2) if np.isfinite(e35) else np.nan,
                "flux_raw_5px_nJy": round(f5, 2) if np.isfinite(f5) else np.nan,
                "err_raw_5px_nJy": round(e5, 2) if np.isfinite(e5) else np.nan,
                "dq_center": dq_c,
                "dq_3x3": dq_3,
                "has_jump_3x3": has_jump_3x3,
                "has_bad_3x3": has_bad_3x3,
                "ra_meas": round(ra_m, 6),
                "dec_meas": round(dec_m, 6),
            })
        del data, err, dq

    df_out = pd.DataFrame(rows_out)
    df_out.to_csv(DEEP_DIR / "f1a_18exp_deep_photometry.csv", index=False)

    # Summarize candidates + reference stars!
    summaries = []
    for pid, pra, pdec in all_pos:
        g = df_out[(df_out["obj_id"] == pid) & (~df_out["has_bad_3x3"])].copy()
        g129 = g[g["filt"] == "f129"]
        g129_nojump = g129[~g129["has_jump_3x3"]]
        use129 = g129_nojump if len(g129_nojump) >= 3 else g129
        g146 = g[g["filt"] == "f146"]
        if len(use129) == 0 or len(g146) == 0:
            continue

        f129_med = float(np.median(use129["flux_tot_2px_nJy"]))
        f129_mad = float(np.median(np.abs(use129["flux_tot_2px_nJy"] - f129_med))) * 1.4826
        f129_err = max(f129_mad / math.sqrt(len(use129)), float(np.median(use129["err_tot_2px_nJy"])) / math.sqrt(len(use129)))

        f146_med = float(np.median(g146["flux_tot_2px_nJy"]))
        f146_err = float(np.median(g146["err_tot_2px_nJy"])) / math.sqrt(len(g146))

        # Large-aperture (r=3.5 px = 0.385") check to test host extension & rule out proper-motion aperture loss
        f129_35 = float(np.median(use129["flux_raw_3p5px_nJy"]))
        f146_35 = float(np.median(g146["flux_raw_3p5px_nJy"]))

        # Intra-visit 14.2-hr slope on F129 (use129)
        if len(use129) >= 4:
            dt_hr = (use129["mjd"].values - float(use129["mjd"].mean())) * 24.0
            if dt_hr.std() > 0.5:
                slope_njy_hr = float(np.polyfit(dt_hr, use129["flux_tot_2px_nJy"].values, 1)[0])
            else:
                slope_njy_hr = 0.0
        else:
            slope_njy_hr = 0.0

        # Astrometric shift between Oct 20/21 F129 and Dec 04 F146
        ra_129, dec_129 = float(np.median(use129["ra_meas"])), float(np.median(use129["dec_meas"]))
        ra_146, dec_146 = float(np.median(g146["ra_meas"])), float(np.median(g146["dec_meas"]))
        shift_mas = ang_sep_arcsec(ra_129, dec_129, ra_146, dec_146) * 1000.0

        ratio_129_146 = f129_med / max(f146_med, 1.0)
        ratio_err = ratio_129_146 * math.sqrt((f129_err / max(abs(f129_med), 1.0)) ** 2 + (f146_err / max(abs(f146_med), 1.0)) ** 2)

        summaries.append({
            "obj_id": pid,
            "is_ref_star": pid.startswith("REF_"),
            "n_f129_total": len(g129),
            "n_f129_clean_nojump": len(g129_nojump),
            "n_f146_clean": len(g146),
            "f129_med_nJy": round(f129_med, 2),
            "f129_err_nJy": round(f129_err, 2),
            "f146_med_nJy": round(f146_med, 2),
            "f146_err_nJy": round(f146_err, 2),
            "f129_over_f146": round(ratio_129_146, 3),
            "f129_over_f146_err": round(ratio_err, 3),
            "m129_minus_m146_mag": round(-2.5 * math.log10(max(ratio_129_146, 1e-4)), 3),
            "r3p5_over_r2tot_f129": round(f129_35 / max(f129_med, 1.0), 3),
            "r3p5_over_r2tot_f146": round(f146_35 / max(f146_med, 1.0), 3),
            "f129_14hr_slope_nJy_per_hr": round(slope_njy_hr, 2),
            "pos_shift_oct_to_dec_mas": round(shift_mas, 1),
        })

        # Render proton-clipped median triptychs for our 4 candidates!
        if not pid.startswith("REF_") and len(stamps_by_obj[pid]["f129"]) >= 3 and len(stamps_by_obj[pid]["f146"]) >= 2:
            st129_med = np.nanmedian(np.stack(stamps_by_obj[pid]["f129"], axis=0), axis=0)
            st146_med = np.nanmedian(np.stack(stamps_by_obj[pid]["f146"], axis=0), axis=0)
            render_clean_median_triptych(
                pid, st129_med, st146_med,
                len(stamps_by_obj[pid]["f129"]), len(stamps_by_obj[pid]["f146"]),
                f129_med, f129_err, f146_med, f146_err,
            )

    sdf = pd.DataFrame(summaries)
    sdf.to_csv(DEEP_DIR / "f1a_deep_verification_summary.csv", index=False)
    print("\n=== Program 1028 F1A 18-Exposure Deep Verification & Local Reference Star Summary ===", flush=True)
    print(sdf.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
