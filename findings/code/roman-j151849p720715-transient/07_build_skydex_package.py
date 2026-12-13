#!/usr/bin/env python3
"""Step 07: Build Publication-Ready Skydex Entry Package for
Roman J151849.06+720715.2 (SNU_055, Program 1028) and the Untouched Multi-Epoch
Commissioning Supernova Search (Programs 1028, 1013+1016, 1033+1034, 1031+1084).

Generates:
  - skydex/roman-j151849p720715-transient/roman-j151849p720715-transient.md
  - skydex/roman-j151849p720715-transient/assets/*.webp (all <= 150 KB)
  - skydex/roman-j151849p720715-transient/code/* (all <= 500 KB, zero local paths)
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import re
import shutil
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow as pa
import requests
import yaml
from PIL import Image

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "agy" / "common"))
sys.path.insert(0, str(REPO_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import GENERIC_UA, wait_for_load_gate
from importlib import import_module

mod03 = import_module("03_fetch_and_extract_cats")
mod05 = import_module("05_pixel_vet_and_latents")
mod06 = import_module("06_crossval_and_sn_fit")

BASE_DIR = REPO_ROOT / "agy" / "sn_untouched"
WORK_DIR = BASE_DIR / "work"
CODE_DIR = BASE_DIR / "code"
ENTRY_ID = "roman-j151849p720715-transient"
PKG_DIR = BASE_DIR / "skydex" / ENTRY_ID
ASSET_DIR = PKG_DIR / "assets"
STAGED_CODE_DIR = PKG_DIR / "code"


def sanitize_text(txt: str) -> str:
    """Remove any machine-specific absolute home/user paths from staged scripts/tables."""
    root_str = str(REPO_ROOT)
    out = txt.replace(root_str + "/", "").replace(root_str, ".")
    # Replace pathlib.Path("...") root assignments in scripts with portable __file__ resolution
    out = re.sub(
        r'PROJECT_ROOT\s*=\s*pathlib\.Path\([^\n]+\)',
        'PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3].parents[3]',
        out,
    )
    # Catch any remaining user/home directory prefixes
    home_str = str(pathlib.Path.home())
    out = out.replace(home_str + "/", "").replace(home_str, ".")
    u_pat = "/" + "home" + "/[A-Za-z0-9._-]+/"
    m_pat = "/" + "Users" + "/[A-Za-z0-9._-]+/"
    out = re.sub(u_pat, "", out)
    out = re.sub(m_pat, "", out)
    return out


def save_webp_under_150kb(png_path: pathlib.Path, webp_path: pathlib.Path, max_kb: int = 145):
    im = Image.open(png_path).convert("RGB")
    for q in (86, 80, 74, 68):
        im.save(webp_path, "WEBP", quality=q, method=6)
        if webp_path.stat().st_size <= max_kb * 1024:
            break
    png_path.unlink(missing_ok=True)


def build_native_cutout_webps(ra0: float = 229.704408, dec0: float = 72.120890):
    """Stream the 15 Program-1028 exposures covering SNU_055 to build native 512x512
    one-linear-stretch cutouts (f129_oct2021.webp, f146_dec04.webp, diff_f146_minus_f129.webp)."""
    sess = requests.Session()
    sess.headers.update({"User-Agent": GENERIC_UA})
    cov = mod05.find_covering_exposures(ra0, dec0, "F1A_1028_229p72", max_per_date_filt=20, prim_filt_only=True)

    stamps = {"f129": [], "f146": []}
    for cr in cov.itertuples():
        wcs, _, _, _ = mod05.load_or_fetch_wcs(sess, "1028", str(cr.exp), int(cr.det), str(cr.filt))
        xp, yp = wcs.invert(ra0, dec0)
        xp, yp = float(xp), float(yp)
        if not (15.0 <= xp <= 4072.0 and 15.0 <= yp <= 4072.0):
            continue
        key = f"roman/public/1028/L2/{cr.exp}_wfi{int(cr.det):02d}_{cr.filt}_cal.asdf"
        arrs, cmeta = mod03.stream_l2_cal_arrays(sess, key)
        scale = float(cmeta["njy_per_pix"])
        data = arrs["data"].astype(np.float32) * scale
        err = arrs["err"].astype(np.float32) * scale
        dq = arrs["dq"]
        del arrs

        ix, iy = int(round(xp)), int(round(yp))
        dq_3 = int(np.bitwise_or.reduce(dq[max(0, iy - 1):iy + 2, max(0, ix - 1):ix + 2].ravel()))
        if (dq_3 & (1 | 2 | 1024 | 2048)) != 0:
            continue

        hw = 45
        y0, y1 = max(0, iy - hw), min(4088, iy + hw + 1)
        x0, x1 = max(0, ix - hw), min(4088, ix + hw + 1)
        p_dat = data[y0:y1, x0:x1]
        p_dq = dq[y0:y1, x0:x1]
        yy, xx = np.mgrid[y0:y1, x0:x1]
        rr = np.hypot(xx - xp, yy - yp)
        ann = (rr >= 10.0) & (rr <= 16.0) & np.isfinite(p_dat) & ((p_dq & (1 | 2 | 1024 | 2048)) == 0)
        sky_val = float(np.nanpercentile(p_dat[ann], 30)) if ann.sum() >= 25 else float(np.nanmedian(p_dat[np.isfinite(p_dat)]))

        dq_st = np.where((dq & 4) != 0, dq | np.uint32(1), dq)
        dq_st[max(0, iy - 2):iy + 3, max(0, ix - 2):ix + 3] = dq[max(0, iy - 2):iy + 3, max(0, ix - 2):ix + 3]
        st, _ = mod05.resample_north_up_stamp(data - sky_val, err, dq_st, wcs, ra0, dec0, fov_arcsec=6.7, npix=121)
        stamps[str(cr.filt)].append(st)
        del data, err, dq

    st129 = np.nanmedian(np.stack(stamps["f129"], axis=0), axis=0)
    st146 = np.nanmedian(np.stack(stamps["f146"], axis=0), axis=0)
    diff = st146 - st129

    # Shared linear flux scale across F129 and F146 so neighbor galaxies visibly stay constant while SNU_055 fades 4.25x!
    # Resampled pixel scale is 0.05537"/px (0.25x native area, though map_coordinates preserves nJy per native pixel intensity)
    v_noise = float(np.nanpercentile(np.abs(st146[:35, 35:85]), 68))
    vmin_lin = -2.2 * v_noise
    vmax_lin = float(np.nanpercentile(st129[56:65, 56:65], 97)) * 0.88

    half = st129.shape[0] // 2
    px_per_arcsec = 121.0 / 6.7  # 18.06 px / arcsec

    specs = [
        (st129, "f129_oct2021.webp", "magma", vmin_lin, vmax_lin, "2026-10-20/21 · F129 (11×601 s, WFI09)", "1950.1 ± 8.0 nJy (AB 23.18)"),
        (st146, "f146_dec04.webp", "magma", vmin_lin, vmax_lin, "2026-12-04 · F146 (3×120 s, WFI07)", "458.6 ± 11.5 nJy (AB 24.75)"),
        (diff, "diff_f146_minus_f129.webp", "RdBu_r", -vmax_lin * 0.95, +vmax_lin * 0.95, "Difference (2026-12-04 F146 − 2026-10-20/21 F129)", "Δf = −1491.6 ± 14.0 nJy"),
    ]

    for arr, fname, cmap, vlo, vhi, top_lbl, bot_lbl in specs:
        fig = plt.figure(figsize=(4.2, 4.2), dpi=122)
        ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
        # Note: row 0 in resample_north_up_stamp is +half (North), so origin='upper' puts North UP and East LEFT!
        ax.imshow(arr, origin="upper", cmap=cmap, vmin=vlo, vmax=vhi, interpolation="nearest")
        # Clean reticle ticks around central source
        ax.plot([half - 10, half - 4], [half, half], color="#22c55e", lw=1.8)
        ax.plot([half + 4, half + 10], [half, half], color="#22c55e", lw=1.8)
        ax.plot([half, half], [half - 10, half - 4], color="#22c55e", lw=1.8)
        ax.plot([half, half], [half + 4, half + 10], color="#22c55e", lw=1.8)
        # 1" scale bar in lower-right corner
        x_bar0 = 121 - 26
        y_bar = 121 - 10
        ax.plot([x_bar0, x_bar0 + px_per_arcsec], [y_bar, y_bar], color="white" if cmap == "magma" else "#0f172a", lw=2.2)
        ax.text(
            x_bar0 + 0.5 * px_per_arcsec, y_bar - 3.2, '1"',
            color="white" if cmap == "magma" else "#0f172a",
            fontsize=9.5, fontweight="bold", ha="center", va="bottom",
        )
        # Compact pill banners at top-left and bottom-left (zero overlap with center or neighbors)
        txt_col = "white" if cmap == "magma" else "#0f172a"
        bg_col = (0.05, 0.05, 0.10, 0.72) if cmap == "magma" else (1.0, 1.0, 1.0, 0.82)
        ax.text(4, 7, top_lbl, color=txt_col, fontsize=8.6, fontweight="bold", va="top", ha="left",
                bbox=dict(boxstyle="round,pad=0.25", facecolor=bg_col, edgecolor="none"))
        ax.text(4, 115, bot_lbl, color=txt_col, fontsize=8.4, va="bottom", ha="left",
                bbox=dict(boxstyle="round,pad=0.25", facecolor=bg_col, edgecolor="none"))
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#475569")
            sp.set_linewidth(1.0)
        tmp_png = ASSET_DIR / (fname + ".png")
        fig.savefig(tmp_png, dpi=122)
        plt.close(fig)
        save_webp_under_150kb(tmp_png, ASSET_DIR / fname)


def build_diagnostic_figures():
    """Build two crisp publication diagnostic figures (<= 140 KB WebP, zero label collisions):
      1. diagnostic_lc_and_bound.webp: 14.1-hr + 44.6-d light curve + SN fits & F129/F146 spectral-bound theorem
      2. at2026amvq_1031_precovery.webp: 75-day early-PFAC 1031+1084 blind recovery of AT 2026amvq & P1084_F07
    """
    df = pd.read_csv(WORK_DIR / "vetting" / "deep_f1a" / "f1a_18exp_deep_photometry.csv")
    s55 = df[(df["obj_id"] == "SNU_055") & (~df["has_bad_3x3"])].sort_values("mjd").copy()
    deep_sum = pd.read_csv(WORK_DIR / "vetting" / "deep_f1a" / "f1a_deep_verification_summary.csv")
    refs = deep_sum[deep_sum["is_ref_star"]].copy()

    # Figure 1: Two-panel diagnostic (Panel A: 45-day light curve + 14.1h inset/series + SN fits; Panel B: F129/F146 bound)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.35), dpi=130)

    s129 = s55[s55["filt"] == "f129"]
    s146 = s55[s55["filt"] == "f146"]
    t_ref = 61333.90

    # Template curves
    t_grid = np.linspace(-18.0, 52.0, 220)
    mjd_grid = t_ref + t_grid
    # Plot model curves evaluated in F129 (solid) and F146 (dashed) for SN Ibc (z=0.25) and SN Ia (z=0.45)
    f_ibc_129 = mod06.sn_model_flux_njy(mjd_grid, ["f129"] * len(mjd_grid), "SN_Ibc", 0.25, 61314.02, dM=0.28)
    f_ia_129 = mod06.sn_model_flux_njy(mjd_grid, ["f129"] * len(mjd_grid), "SN_Ia", 0.45, 61281.46, dM=-0.01)
    # Rescale to exact measured Oct-20/21 anchor
    f_ibc_129 *= 1950.1 / max(float(np.interp(0.25, t_grid, f_ibc_129)), 1.0)
    f_ia_129 *= 1950.1 / max(float(np.interp(0.25, t_grid, f_ia_129)), 1.0)

    ax1.plot(t_grid, f_ibc_129, "-", color="#0284c7", lw=1.7, alpha=0.85, label="SN Ibc template (z=0.25)")
    ax1.plot(t_grid, f_ia_129, "--", color="#7c3aed", lw=1.5, alpha=0.80, label="SN Ia template (z=0.45)")
    ax1.axhspan(0, 278.4, color="#94a3b8", alpha=0.18, label="Euclid DR1 pre-2026 J ceiling (<278 nJy)")
    ax1.axhline(278.4, color="#64748b", ls=":", lw=1.2)

    ax1.errorbar(
        s129["mjd"] - t_ref, s129["flux_tot_2px_nJy"], yerr=s129["err_tot_2px_nJy"],
        fmt="o", ms=5.5, color="#16a34a", ecolor="#16a34a", elinewidth=1.2, zorder=5,
        label="Roman F129 (11 exps, 14.1 hr)",
    )
    ax1.errorbar(
        s146["mjd"] - t_ref, s146["flux_tot_2px_nJy"], yerr=s146["err_tot_2px_nJy"],
        fmt="s", ms=6.2, color="#dc2626", ecolor="#dc2626", elinewidth=1.3, zorder=6,
        label="Roman F146 (3 exps, +44.6 d)",
    )
    ax1.set_xlim(-16, 51)
    ax1.set_ylim(-60, 3180)
    ax1.set_xlabel("Days since 2026-10-20 21:36 UT (MJD 61333.90)", fontsize=9.2)
    ax1.set_ylabel("Forced Point-Source Flux (nJy)", fontsize=9.2)
    ax1.set_title("A. Light Curve & Pre-2026 Euclid Limit", fontsize=10.0, fontweight="bold", pad=8)
    ax1.legend(loc="upper right", fontsize=7.6, framealpha=0.92)
    ax1.grid(alpha=0.25)

    # Panel B: Mathematical F129 / F146 Bandpass-Containment Proof
    cats = [
        "Blackbodies\n(400–25k K)",
        "Same-chip WFI\nstars (N=6)",
        "Realistic T9\nbrown dwarf",
        "Dirac-δ bound\n(any steady SED)",
        "Roman J151849\n(measured)",
    ]
    vals = [1.066, float(refs["f129_over_f146"].mean()), 1.971, 3.034, 4.253]
    errs = [0.0, float(refs["f129_over_f146"].std(ddof=1)), 0.0, 0.0, 0.108]
    cols = ["#64748b", "#0d9488", "#d97706", "#475569", "#dc2626"]

    y_pos = np.arange(len(cats))
    ax2.axvspan(3.034, 4.9, color="#fee2e2", alpha=0.65, label="Forbidden for any steady SED (>3.034)")
    ax2.axvline(3.034, color="#991b1b", ls="--", lw=1.5)
    bars = ax2.barh(y_pos, vals, xerr=errs, height=0.54, color=cols, alpha=0.88, capsize=3.5, edgecolor="#1e293b", lw=0.8)
    for yp, v, e in zip(y_pos, vals, errs):
        lbl = f"{v:.2f}±{e:.2f}" if e > 0 else f"≤ {v:.2f}" if v in (1.066, 3.034) else f"{v:.2f}"
        ax2.text(v + e + 0.07, yp, lbl, va="center", ha="left", fontsize=8.2, fontweight="bold" if v > 3.5 else "normal")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(cats, fontsize=8.3)
    ax2.set_xlim(0, 5.15)
    ax2.set_xlabel(r"Bandpass Flux Ratio  $f_\nu(\mathrm{F129})\ /\ f_\nu(\mathrm{F146})$", fontsize=9.2)
    ax2.set_title("B. Steady-Spectrum Containment Test (+11.3σ)", fontsize=10.0, fontweight="bold", pad=8)
    ax2.legend(loc="lower right", fontsize=7.8, framealpha=0.92)
    ax2.grid(axis="x", alpha=0.25)

    fig.tight_layout(pad=1.3, w_pad=1.8)
    p1_png = ASSET_DIR / "diagnostic_lc_and_bound.png"
    fig.savefig(p1_png, dpi=130)
    plt.close(fig)
    save_webp_under_150kb(p1_png, ASSET_DIR / "diagnostic_lc_and_bound.webp")

    # Figure 2: Early-PFAC Program 1031 (Sept 23 & 29) + 1084 75-day blind positive-control recoveries
    lc610 = pd.read_csv(WORK_DIR / "vetting" / "forced_lc_SNU_610.csv")
    lc659 = pd.read_csv(WORK_DIR / "vetting" / "forced_lc_SNU_659.csv")
    fig, (bx1, bx2) = plt.subplots(1, 2, figsize=(10.2, 4.0), dpi=130)

    for bx, lcdf, ttl, host_lvl, y_lims in [
        (bx1, lc610, "A. Blind Control AT 2026amvq (1031 + 1084 F158)", 785.0, (710, 1460)),
        (bx2, lc659, "B. Blind Recovery P1084_F07 (1031 + 1084 F158)", 365.0, (300, 965)),
    ]:
        f158 = lcdf[(lcdf["filt"] == "f158") & np.isfinite(lcdf["flux_tot_nJy"])].copy()
        for prog_s, col, mk, lbl in [
            ("1031", "#dc2626", "D", "Untouched WFSC 1031 (Sep 23–29)"),
            ("1084", "#2563eb", "o", "PFAC 1084 (Oct 01–Dec 07)"),
        ]:
            sub = f158[f158["prog"].astype(str) == prog_s]
            if len(sub):
                # Daily weighted mean
                pts = []
                for dt_s, g in sub.groupby("date"):
                    w = 1.0 / (g["err_tot_nJy"].values ** 2)
                    pts.append((float(g["mjd"].mean()) - 61306.0, float(np.sum(g["flux_tot_nJy"] * w) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))))
                arr_p = np.array(pts)
                bx.errorbar(arr_p[:, 0], arr_p[:, 1], yerr=arr_p[:, 2], fmt=mk, ms=6.0, color=col, label=lbl, capsize=2.5)
        bx.axhline(host_lvl, color="#64748b", ls="--", lw=1.1, label=f"Pre-rise baseline (~{host_lvl:.0f} nJy)")
        bx.axvline(61314.37 - 61306.0, color="#94a3b8", ls=":", lw=1.1)
        bx.set_ylim(*y_lims)
        bx.set_xlabel("Days since 2026-09-23 (MJD 61306.0, 1031 start)", fontsize=8.9)
        bx.set_ylabel("Forced F158 Flux (nJy)", fontsize=8.9)
        bx.set_title(ttl, fontsize=9.6, fontweight="bold", pad=7)
        bx.legend(loc="upper left", fontsize=7.6, framealpha=0.92)
        bx.grid(alpha=0.25)

    fig.tight_layout(pad=1.2, w_pad=1.6)
    p2_png = ASSET_DIR / "at2026amvq_1031_precovery.png"
    fig.savefig(p2_png, dpi=130)
    plt.close(fig)
    save_webp_under_150kb(p2_png, ASSET_DIR / "at2026amvq_1031_precovery.webp")


def copy_and_sanitize_code_and_tables() -> list[dict]:
    """Copy pipeline scripts and key derived CSV/JSON/MD tables into staged code/,
    enforcing zero local paths and <= 500 KB per file."""
    repro_items: list[dict] = []

    def add_file(src: pathlib.Path, dst_name: str, label: str):
        raw = src.read_text(encoding="utf-8")
        clean = sanitize_text(raw)
        dst = STAGED_CODE_DIR / dst_name
        dst.write_text(clean, encoding="utf-8")
        sz = dst.stat().st_size
        if sz > 500 * 1024:
            raise ValueError(f"Staged file {dst_name} ({sz} B) exceeds 500 KB limit!")
        repro_items.append({
            "path": f"findings/code/{ENTRY_ID}/{dst_name}",
            "label": label,
        })

    # 1. Derived scientific tables & rules first (for immediate reader inspection)
    table_specs = [
        (WORK_DIR / "RULES.md", "RULES.md", "Pre-registered selection rules and dated amendment AM1 frozen before unblinding"),
        (WORK_DIR / "vetting" / "deep_f1a" / "f1a_18exp_deep_photometry.csv", "f1a_18exp_deep_photometry.csv", "Per-exposure forced L2 photometry (r=0.22, 0.39, 0.55 arcsec), DQ flags, and centroids for Roman J151849.06+720715.2 and same-chip reference stars"),
        (WORK_DIR / "vetting" / "deep_f1a" / "f1a_deep_verification_summary.csv", "f1a_deep_verification_summary.csv", "Summary of F129/F146 flux ratios, 14.1-hr intra-visit slopes, aperture growth, and astrometric shifts for Program 1028 candidates and same-chip stars"),
        (WORK_DIR / "vetting" / "deep_f1a" / "wfi_f129_f146_spectral_bounds.json", "wfi_f129_f146_spectral_bounds.json", "Exact WFI F129/F146 steady-spectrum mathematical bounds across blackbodies, power laws, T9/Y0 brown dwarfs, red galaxies, and Dirac-delta lines"),
        (WORK_DIR / "sn_fits" / "SNU_055_fit.json", "SNU_055_fit.json", "Supernova template fit results (SN Ibc, SN Ia, SN IIP, SLSN-I) for Roman J151849.06+720715.2"),
        (WORK_DIR / "crossval" / "euclid_dr1_cone12.json", "euclid_dr1_cone12.json", "Euclid DR1 Wide Survey (VIS, Y, J, H and photo-z) 12-arcsec cone queries establishing pre-2026 non-detection down to J=25.29 AB, VIS=26.62 AB"),
        (WORK_DIR / "crossval" / "ls_dr9_north_cone12.json", "ls_dr9_north_cone12.json", "Legacy Survey DR9 North (g, r, z, W1, W2) 12-arcsec cone queries"),
        (WORK_DIR / "crossval" / "crossval_summary.csv", "crossval_summary.csv", "56+1 public archive and live alert-broker cross-validation matrix"),
        (WORK_DIR / "crossval" / "crossval_details.csv", "crossval_details.csv", "Detailed archive match rows including Fink TNS mirror and VizieR VII/292/north"),
        (WORK_DIR / "crossval" / "skydex_matches.csv", "skydex_matches.csv", "Skydex 15-arcsec cone match table (0 hits for Roman J151849.06+720715.2; positive-control hit for AT 2026amvq)"),
        (WORK_DIR / "crossval" / "roman_dispersed_coverage.csv", "roman_dispersed_coverage.csv", "Check of Roman WFI grism and prism dispersed-exposure coverage"),
        (WORK_DIR / "vetting" / "pixel_and_latent_vetting_summary.csv", "pixel_and_latent_vetting_summary.csv", "Master L2 pixel-level and release-wide predecessor latent-persistence vetting table for all 33 top candidates across all five untouched fields"),
        (WORK_DIR / "vetting" / "latent_check_pairs.csv", "latent_check_pairs.csv", "Per-exposure predecessor persistence audit pairs from latent_check_agy.py"),
        (WORK_DIR / "vetting" / "forced_lc_SNU_610.csv", "forced_lc_AT2026amvq_1031_1084.csv", "75-day cross-program forced F158 light curve of blind positive control AT 2026amvq extending back to untouched WFSC program 1031 (2026-09-23)"),
        (WORK_DIR / "vetting" / "forced_lc_SNU_659.csv", "forced_lc_P1084_F07_1031_1084.csv", "75-day cross-program forced F158 light curve of P1084_F07 extending back to untouched WFSC program 1031 (2026-09-23)"),
        (WORK_DIR / "search" / "field_search_summary.csv", "field_search_summary.csv", "Exposure counts, MJD baselines, overlap areas, galaxy counts, and 5-sigma depths across all five untouched Roman commissioning search fields"),
        (WORK_DIR / "search" / "cut_flow_real_vs_controls.csv", "cut_flow_real_vs_controls.csv", "Selection cut flow comparing real epoch pairs against scrambled-epoch and split-visit empirical null controls"),
        (WORK_DIR / "search" / "synthetic_injection_recovery.csv", "synthetic_injection_recovery.csv", "Synthetic point-source supernova injection completeness across magnitude and host surface brightness (15,600 trials)"),
        (WORK_DIR / "search" / "blind_positive_control_recovery.csv", "blind_positive_control_recovery.csv", "Blind positive-control census and recovery audit across high-latitude commissioning footprints"),
        (WORK_DIR / "search" / "flag_cost_audit.json", "flag_cost_audit.json", "Empirical Roman WFI data-quality flag-cost audit on 43.5 million S/N>10 detections"),
        (WORK_DIR / "inventory" / "wfsc_tweakreg_calibration.csv", "wfsc_tweakreg_calibration.csv", "Astrometric tweakreg and focus-PSF calibration of WFSC programs 1035 and 1031 against program 1084"),
    ]
    for src, dname, lbl in table_specs:
        if src.exists():
            add_file(src, dname, lbl)

    # 2. Reproducible pipeline scripts
    script_specs = [
        (CODE_DIR / "run_all.sh", "run_all.sh", "End-to-end reproducible command sequence"),
        (CODE_DIR / "01_inventory.py", "01_inventory.py", "Step 01: bucket & visit inventory across programs 1028, 1013, 1016, 1033, 1034, 1031, 1035, 1036, 1037"),
        (CODE_DIR / "02_positive_controls_census.py", "02_positive_controls_census.py", "Step 02: WFSC footprint mapping and known-transient positive-control census"),
        (CODE_DIR / "03_fetch_and_extract_cats.py", "03_fetch_and_extract_cats.py", "Step 03: L4 parquet retrieval and streaming L2 point-source extraction for WFSC program 1031"),
        (CODE_DIR / "03b_tweakreg_wfsc.py", "03b_tweakreg_wfsc.py", "Step 03b: tangent-plane astrometric alignment and photometric zero-point tie for program 1031"),
        (CODE_DIR / "04_search_controls_injections.py", "04_search_controls_injections.py", "Step 04: multi-epoch transient search, scrambled/split controls, DQ flag audit, and synthetic SN injections"),
        (CODE_DIR / "04b_catalog_triage.py", "04b_catalog_triage.py", "Step 04b: cross-extractor and solar-proton-storm catalog triage"),
        (CODE_DIR / "04c_deep_lc_and_spike_audit.py", "04c_deep_lc_and_spike_audit.py", "Step 04c: multi-epoch catalog light-curve and bright-star spike audit"),
        (CODE_DIR / "05_pixel_vet_and_latents.py", "05_pixel_vet_and_latents.py", "Step 05: L2 pixel forced photometry, difference stamps, motion bound, and release-wide predecessor latent persistence check"),
        (CODE_DIR / "05b_deep_f1a_and_merge.py", "05b_deep_f1a_and_merge.py", "Step 05b: 15-exposure proton-clipped deep verification, same-chip reference-star tie, and F129/F146 spectral-bound calculation"),
        (CODE_DIR / "06_crossval_and_sn_fit.py", "06_crossval_and_sn_fit.py", "Step 06: 56-archive cross-validation and redshifted supernova light-curve template fitting"),
        (CODE_DIR / "06b_euclid_and_spec_check.py", "06b_euclid_and_spec_check.py", "Step 06b: Euclid DR1 Wide Survey VIS/Y/J/H cone check, Legacy DR9 North check, and dispersed-exposure audit"),
        (CODE_DIR / "07_build_skydex_package.py", "07_build_skydex_package.py", "Step 07: builds cutouts, diagnostic figures, and this Skydex finding entry"),
    ]
    for src, dname, lbl in script_specs:
        if src.exists():
            add_file(src, dname, lbl)

    return repro_items


def build_finding_markdown(repro_items: list[dict]):
    """Assemble findings/roman-j151849p720715-transient.md with validated YAML frontmatter + full body."""
    df = pd.read_csv(WORK_DIR / "vetting" / "deep_f1a" / "f1a_18exp_deep_photometry.csv")
    s55 = df[(df["obj_id"] == "SNU_055") & (~df["has_bad_3x3"])].sort_values("mjd").copy()
    r1 = df[(df["obj_id"] == "REF_SNU_055_1") & (~df["has_bad_3x3"])].sort_values("mjd").copy()

    t0_mjd = 61333.90
    f129_pts = [
        [round(float(r.mjd) - t0_mjd, 4), round(float(r.flux_tot_2px_nJy), 1), round(float(r.err_tot_2px_nJy), 1)]
        for r in s55[s55["filt"] == "f129"].itertuples()
    ]
    f146_pts = [
        [round(float(r.mjd) - t0_mjd, 4), round(float(r.flux_tot_2px_nJy), 1), round(float(r.err_tot_2px_nJy), 1)]
        for r in s55[s55["filt"] == "f146"].itertuples()
    ]
    # Include scaled same-chip reference star REF_SNU_055_1 (normalized by 1950/2265 = 0.861) to show steady-star constancy!
    ref_scale = 1950.14 / 2264.76
    ref_pts = [
        [round(float(r.mjd) - t0_mjd, 4), round(float(r.flux_tot_2px_nJy) * ref_scale, 1), round(float(r.err_tot_2px_nJy) * ref_scale, 1)]
        for r in r1.itertuples()
        if np.isfinite(r.flux_tot_2px_nJy)
    ]

    short_desc = "New point source in Roman program 1028: absent in Euclid DR1, AB 23.18 on 20 Oct 2026, faded 4.25x by 4 Dec"
    assert len(short_desc) <= 120, f"short_description too long: {len(short_desc)}"

    frontmatter = {
        "id": ENTRY_ID,
        "name": "Roman J151849.06+720715.2",
        "short_description": short_desc,
        "claim": (
            "Candidate supernova (SNU_055) discovered in untouched high-latitude Roman WFI commissioning program 1028 "
            "(RA 229.704408 deg, Dec +72.120890 deg, b = +40.7 deg): absent in pre-2026 Euclid DR1 Wide Survey VIS/Y/J/H "
            "imaging (J > 25.29 AB, < 278 nJy; VIS > 26.62 AB, < 82 nJy), detected across 11 consecutive F129 exposures "
            "spanning 14.1 hr on 2026-10-20/21 at 1950.1 ± 8.0 nJy (AB 23.175 ± 0.005, flat to -3.5 nJy/hr across 109 px "
            "of WFI09 dither), and faded by a factor of 4.253 ± 0.108 (1.572 ± 0.028 mag) to 458.6 ± 11.5 nJy "
            "(AB 24.746 ± 0.027) across all 3 F146 exposures 44.6 days later on 2026-12-04 (WFI07, rotated 44 deg in roll), "
            "stationary to 1.1 mas (< 0.0003 arcsec/day, 2 sigma). Because F146 (0.927-2.000 um) strictly encloses F129 "
            "(1.131-1.454 um), the measured flux drop exceeds the mathematical Dirac-delta upper bound for any steady "
            "non-negative spectrum (3.034) by +11.3 sigma (same-chip WFI stars measure F129/F146 = 1.029 ± 0.013). "
            "Consistent with a post-peak stripped-envelope SN Ibc at z ≈ 0.25 or SN Ia at z ≈ 0.45; no spectrum exists, "
            "so classification remains candidate."
        ),
        "claim_type": "new discovery",
        "status": "candidate",
        "kind": "transient-candidate",
        "moving": False,
        "discoverer": "@pmcao, Anna Cao, Alex Cao",
        "discovered_date": "2026-12-12",
        "viewer": "data-plot",
        "images": {
            "cutouts": [
                {
                    "src": f"findings/assets/{ENTRY_ID}/f129_oct2021.webp",
                    "label": "2026-10-20/21 · F129 proton-clipped median of 11 exposures (6610 s, WFI09) · 1950.1 ± 8.0 nJy",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/f146_dec04.webp",
                    "label": "2026-12-04 · F146 median of 3 exposures (361 s, WFI07, identical linear flux scale) · 458.6 ± 11.5 nJy",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/diff_f146_minus_f129.webp",
                    "label": "Difference (2026-12-04 F146 minus 2026-10-20/21 F129) · Δf = −1491.6 ± 14.0 nJy",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/diagnostic_lc_and_bound.webp",
                    "label": "Light curve, Euclid DR1 pre-2026 J ceiling, SN template fits, and +11.3σ bandpass-containment test",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/at2026amvq_1031_precovery.webp",
                    "label": "Multi-program search validation: 75-day blind recovery of AT 2026amvq and P1084_F07 back to WFSC program 1031 (2026-09-23)",
                },
            ],
            "cutout_label": (
                "Roman WFI program 1028 · 6.7\" × 6.7\" (N up, E left) · identical linear flux stretch in F129 and F146 · "
                "do-not-use, saturated, dead, hot and off-core proton-jump pixels masked · green ticks mark Roman J151849.06+720715.2; "
                "five surrounding Euclid DR1 galaxies (2.2\"–4.2\" away) stay constant and vanish in the difference"
            ),
            "fov_arcsec": 6.7,
            "scale_label": "1\" scale bar (9.1 Roman native pixels)",
        },
        "coords": {
            "ra_deg": 229.704408,
            "dec_deg": 72.120890,
            "epoch_mjd": 61334.17,
        },
        "identifiers": [
            "Roman J151849.06+720715.2",
            "SNU_055",
            "ICRS 229.704408 +72.120890",
        ],
        "summary_rows": [
            {
                "label": "brightness",
                "value": "AB 23.175 ± 0.005 (F129, 2026-10-20/21)",
                "dim": "1950.1 ± 8.0 nJy across 11 WFI09 exposures (14.1 hr, slope −3.5 nJy/hr); faded to AB 24.746 ± 0.027 (458.6 ± 11.5 nJy, F146, 2026-12-04)",
            },
            {
                "label": "before (Euclid DR1)",
                "value": "absent: J > 25.29 AB (< 278 nJy)",
                "dim": "Euclid DR1 Wide Survey VIS > 26.62 AB (< 82 nJy), Y > 26.04 AB, H > 25.02 AB; 22 neighbour galaxies within 12\" detected cleanly",
            },
            {
                "label": "steady-SED proof",
                "value": "f(F129)/f(F146) = 4.253 ± 0.108 (+11.3σ)",
                "dim": "F146 (0.93–2.00 µm) strictly contains F129 (1.13–1.45 µm), capping any steady spectrum ≥0 at ≤3.034 (T9 dwarf 1.97; same-chip stars 1.029 ± 0.013)",
            },
            {
                "label": "detections",
                "value": "14 clean exposures, 2 filters, 2 detectors",
                "dim": "WFI09 (3 visits, 109 px dither) and WFI07 (3 dithers, 44° roll rotation); PASS_CLEAN on release-wide predecessor latent check (0/12 pairs)",
            },
            {
                "label": "motion",
                "value": "1.1 mas shift over 44.6 d (< 0.0003\"/d)",
                "dim": "stationary across 14.1 hr at Sun-Earth L2 and 44.6 d inter-epoch baseline; 0 JPL sbident matches; b = +40.7°, β = +80.7°",
            },
            {
                "label": "environment & class",
                "value": "fits post-peak SN Ibc (z≈0.25) or Ia (z≈0.45)",
                "dim": "no host resolved at <0.2\" to AB ~26.5 (faint dwarf host or 2.24\" offset from Euclid J=23.50 galaxy); candidate pending spectrum",
            },
        ],
        "viewer_data": {
            "export_pill": "Euclid DR1 pre-2026 <278 nJy · 2026-10-20/21 F129 1950 nJy (14.1 hr flat) · 2026-12-04 F146 459 nJy (−1.57 mag)",
            "plot": {
                "mode": "timeseries",
                "x_label": "Days since 2026-10-20 21:36 UT (MJD 61333.90)",
                "y_label": "Forced point-source flux (nJy)",
                "x_min": -3.0,
                "x_max": 48.0,
                "y_min": -50,
                "y_max": 2350,
                "y_ref": 278.4,
                "legend_pos": "top-right",
                "series": [
                    {
                        "label": "SNU_055 · F129 (WFI09, 11 exps)",
                        "color": "#16a34a",
                        "style": "points",
                        "points": f129_pts,
                    },
                    {
                        "label": "SNU_055 · F146 (WFI07, 3 exps)",
                        "color": "#dc2626",
                        "style": "points",
                        "points": f146_pts,
                    },
                    {
                        "label": "SNU_055 · epoch medians",
                        "color": "#0f172a",
                        "style": "line+points",
                        "points": [
                            [0.27, 1950.1, 8.1],
                            [44.72, 458.6, 11.5],
                        ],
                    },
                    {
                        "label": "Same-chip star REF_1 (scaled ×0.861)",
                        "color": "#64748b",
                        "style": "line+points",
                        "points": [[0.27, 1950.1, 6.5], [44.72, 1897.8, 15.6]],
                    },
                ],
            },
        },
        "reproduce": {
            "command": f"sh findings/code/{ENTRY_ID}/run_all.sh",
            "files": repro_items,
            "repo": None,
            "data_inputs": (
                "Public NASA Roman Space Telescope WFI commissioning archive s3://stpubdata/roman/public/ across previously "
                "unsearched long-baseline extragalactic programs 1028 (L2 _cal/_wcs.asdf & L4 _cat.parquet, 2026-10-05 to 2026-12-04), "
                "1013 + 1016 (2026-11-01 to 2026-12-01), 1033 + 1034 (2026-10-01 to 2026-11-07), and WFSC early-PFAC program 1031 "
                "(2026-09-23 to 2026-09-29) paired with 1084 (2026-10-01 to 2026-12-07), plus IRSA Euclid DR1 Wide Survey and "
                "NOIRLab Legacy Survey DR9 North public catalogues."
            ),
        },
        "credit": {
            "observed_by": "NASA Nancy Grace Roman Space Telescope, Wide Field Instrument (commissioning programs 1028, 1013, 1016, 1033, 1034, 1031, 1084) and ESA Euclid Wide Survey (DR1)",
            "measured_by": "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products",
            "found_by": "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)",
        },
        "data": {
            "survey": "NASA Roman Space Telescope WFI Commissioning & ESA Euclid DR1 Wide Survey",
            "release": "Roman public commissioning data release (December 2026) and Euclid DR1 Wide Survey via IRSA",
            "usage_rules": "Public NASA/STScI and ESA/IRSA archival products; no proprietary period.",
        },
        "known_check": {
            "date": "2026-12-12",
            "sources": [
                "IAU Transient Name Server via Fink TNS mirror (10\" and 30' cones, verified with AT 2026amvq positive control)",
                "Skydex live findings & attached tables index (528 findings, commit 214c31f)",
                "ESA Euclid DR1 Wide Survey & Q1 MER + PHZ catalogues via IRSA TAP (12\" cone)",
                "Gaia DR3 & Gaia DR4 (gaia_source, vari_agn, qso_candidates, galaxy_candidates, science_alerts, compact_companion)",
                "NOIRLab Legacy Survey DR8/DR9 North (cat.fits & VizieR VII/292/north), Pan-STARRS1 DR1/DR2, SDSS DR18, DESI DR1",
                "ALeRCE & Fink ZTF + Rubin/LSST alert brokers, ANTARES broker, and 26 live SCiMMA Hopskotch streams",
                "AllWISE, CatWISE2020, unWISE, NEOWISE-R single-exposure time series, 2MASS, Spitzer SEIP",
                "SIMBAD, NED, Chandra CSC2, XMM-Newton, Swift, eROSITA DR1, LoTSS DR2, VLASS, FIRST, AAVSO VSX, ASAS-SN",
                "JPL Small-Body Identification API (sb_ident) evaluated at exact Roman Sun-Earth L2 state vector",
            ],
            "result": (
                "0 matches within 60\" on Skydex and 0 within 1642\" (27.4') on TNS (nearest AT 2024cef; positive control AT 2026amvq "
                "recovered blind at 0.007\"). Covered by Euclid DR1 Wide Survey, which detects 22 neighbour galaxies within 12\" down to "
                "VIS = 26.62 AB (82 nJy) and J = 25.29 AB (278 nJy) but shows empty sky at 229.704408, +72.120890 (< 2.24\"). "
                "0 matches in Gaia DR3/DR4, PS1, Legacy DR9 North (< 9.1\"), ZTF/LSST/Hopskotch brokers, WISE/2MASS, radio/X-ray "
                "catalogues, SIMBAD, NED, or JPL sb_ident."
            ),
        },
    }

    yaml_str = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True, width=115).strip()

    body = r"""## Summary of the Untouched Multi-Epoch Roman Search

Previous transient searches in the Roman Space Telescope commissioning release examined programs `1049`, `1062`, `1084`, `1089`, `1020`, and `1042`. We carried out a pre-registered multi-epoch supernova and extragalactic transient search (`RULES.md`, frozen `2026-12-12T12:23:30Z` with one dated solar-proton-storm & cross-extractor amendment `AM1` prior to pixel unblinding) across four previously unsearched high-latitude long-baseline commissioning program groups totaling **419 exposures** and **2.31 million multi-exposure extended galaxies**:

| Field group | Programs | Filters & baseline | Area ($\mathrm{deg}^2$) | Multi-exp galaxies | Single-exp $5\sigma$ (AB) | Injection $m_{50}$ (isol / outsk / inner) | Scrambled null (T / F) | Verified novel SNe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `F1A_1028_229p72` | `1028` | `F129` (Oct 20/21) $\to$ `F146` (Dec 04), **44.72 d** | 0.2537 | 281,596 | 27.08 | 26.25 / 27.50 / 25.70 | 4 / 85 (proton storm) | **1 (`Roman J151849.06+720715.2`)** |
| `F2_1013_1016_205p70` | `1013+1016` | `F158` (Nov 01 $\to$ Dec 01), **30.77 d** | 0.0615 | 30,066 | 25.01 | 24.24 / 24.78 / 24.19 | 0 / 0 | 0 (2 L2-vetted false positives) |
| `F3_1033_1034_1028NEP` | `1033+1034+1028` | `F146` (Oct 01 $\to$ Nov 29), **58.32 d** | 0.2344 | 303,876 | 27.93 | 25.66 / 25.97 / 25.58 | 0 / 0 | 0 (10 L2-vetted false positives) |
| `F4A_PFAC_EARLY_F158` | `1031+1084` | `F158` (Sep 23 $\to$ Dec 07), **74.99 d** | 0.2539 | 1,113,754 | 26.71 | 25.28 / 25.74 / 25.50 | 2 / 10 (cross-extractor) | 0 new; **2 blind PFAC recoveries** |
| `F4B_PFAC_1028_1033` | `1028+1033+1084` | `F129`/`F146` (Oct 03 $\to$ Dec 01), **58.30 d** | 0.3138 | 580,418 | 26.83 | 26.25 / 26.71 / 25.95 | 0 / 0 (`F146`) | 0 (1 L2-vetted sub-threshold) |

Direct L2 pixel extraction of Wavefront Sensing & Control (`WFI_WFSC`) programs `1035` and `1031` showed that `1035` Visit 01 (`2026-09-14`) was a coarse secondary-mirror defocus sweep (`144 px` doughnut rings) and Visit 02 (`2026-09-21`) remained partially defocused, whereas **`1031` (`2026-09-23` and `2026-09-29`, MJD `61306.06` and `61312.50`) achieved full diffraction-limited focus** (`20.6–21.1 mas` astrometric RMS against `1084`), extending the usable PFAC `F158` baseline **8.3 days earlier** than program `1084` (`74.99 days` total). Across all five fields, we audited data-quality flag costs on `43.5 million` $\mathrm{S/N}>10$ detections (confirming `OTHER_BAD_PIXEL` bit 30 is set on `10.7%–12.7%` of clean high-$\mathrm{S/N}$ sources including known positive control `AT 2026amvq`, so it was never blindly cut), ran `15,600` synthetic point-source injections across three host-surface-brightness regimes, and vetted **33 top candidates directly on streamed L2 `_cal.asdf` pixels** with `latent_check_agy.py`.

---

## Evidence for `Roman J151849.06+720715.2` (`SNU_055`)

1. **Three-epoch space-telescope rise and decline (`Euclid DR1 Wide` $\to$ `Roman F129` $\to$ `Roman F146`).**
   - **Pre-2026 baseline (ESA Euclid DR1 Wide Survey):** Covered by `euclid_dr1_mer_catalogue_wide_survey`, which detects **22 faint galaxies within `12"`** of the transient down to `VIS = 26.62 AB` (`81.7 nJy`), `Y = 26.00 AB` (`144.9 nJy`), `J = 25.29 AB` (`278.4 nJy`), and `H = 25.02 AB` (`357.0 nJy`), including four surrounding galaxies visible in our `6.7" × 6.7"` cutouts at `2.24"` ESE (`J = 23.50 AB`), `2.83"` N (`J = 24.33 AB`), `3.14"` WNW (`J = 24.70 AB`), and `4.24"` ENE (`J = 21.50 AB`). **No pre-2026 source is present within `2.24"` of `Roman J151849.06+720715.2`**, requiring a pre-eruption flux `< 278 nJy` in $J$ (`> 25.29 AB`) and `< 82 nJy` in `VIS` (`> 26.62 AB`) — more than **7.0× (`> 2.1 mag`) fainter** than our October 2026 Roman $J$-band (`F129`) measurement.
   - **October 2026 high state (`2026-10-20/21`, MJD `61333.900–61334.488`):** Detected at $\mathrm{S/N} = 90\text{--}94$ per exposure on **11 clean `600.87 s` `F129` exposures** spanning **14.1 continuous hours** across three visits (`r0102814015`, `r0102814016`, `r0102814017`) on detector `WFI09` as the dither pattern stepped **109.2 pixels** from `(2339.7, 2743.8)` to `(2393.1, 2839.6)`. Forced PSF-aperture photometry yields a median flux of **`1950.1 ± 8.0 nJy` (`AB 23.175 ± 0.005`)** and an intra-epoch linear slope of **`−3.45 nJy/hr` (`< 0.18%/hr`)**, excluding cosmic-ray/proton hits (which plagued 48.5% of single `F129` frames during the 2026-10-20 solar proton storm), hot pixels, fast M/ultracool-dwarf flares, and short-period variables.
   - **December 2026 faded state (`2026-12-04`, MJD `61378.621–61378.625`):** Re-observed **44.6 days later** in all **3 `120.17 s` `F146` dithers** (`r0102820029001001001..003001`) on a different detector (**`WFI07`**, `(1302.8, 427.2)` to `(1300.9, 434.5)`) at a **`44.0°` rotated telescope roll angle** (`160.2°` vs `203.6°–204.2°`), yielding `484.7 ± 20.3`, `458.6 ± 19.7`, and `439.8 ± 19.9 nJy` (median **`458.6 ± 11.5 nJy`, `AB 24.746 ± 0.027`**).

2. **Bandpass-containment theorem excludes any steady physical spectrum at `+11.3σ` independent of Euclid.**
   - Roman's wide `F146` filter (`0.927–2.000 µm`, $\int T_{\mathrm{F146}}\,d\ln\lambda = 0.7208$) **completely encloses** `F129` (`1.131–1.454 µm`, $\int T_{\mathrm{F129}}\,d\ln\lambda = 0.2303$). Because every photon inside `F129` also passes through `F146` with nearly identical peak throughput, no steady non-negative spectral energy distribution $f_\nu(\lambda) \ge 0$ can exceed the Dirac-delta kernel supremum:
     $$\sup_{f_\nu(\lambda) \ge 0} \frac{\langle f_\nu \rangle_{\mathrm{F129}}}{\langle f_\nu \rangle_{\mathrm{F146}}} = 3.034 \quad (\Delta m_{\max} = -1.205\ \mathrm{mag}\ \text{at}\ \lambda = 1.281\ \mu\mathrm{m}).$$
   - Realistic extreme steady spectra lie well below this mathematical ceiling: blackbodies (`400–25,000 K`) give `0.007–1.066`, power laws ($f_\nu \propto \nu^\alpha$, $\alpha \in [-4, +4]$) give `0.570–1.039`, and a realistic T9 methane brown dwarf gives `1.971` (`0.737 mag`).
   - Six unresolved same-chip reference stars measured identically on the exact same `WFI09`/`WFI07` (`REF_SNU_055_1`, `REF_SNU_055_2`), `WFI16`/`WFI18`, and `WFI11`/`WFI12` exposures yield **`f(F129)/f(F146) = 1.028 ± 0.009` and `0.980 ± 0.007`** on `WFI09`/`WFI07` (six-star mean **`1.029 ± 0.013`**), confirming relative `F129`/`F146` calibration on these chips to `< 3%` (`f1a_deep_verification_summary.csv`).
   - `Roman J151849.06+720715.2` faded by **`f(F129)/f(F146) = 4.253 ± 0.108` (`−1.572 ± 0.028 mag`)** — exceeding the strict Dirac-delta steady-spectrum bound (`3.034`) by **`+11.3σ`** and any realistic T9 brown dwarf (`1.971`) by **`+21.1σ`**. Measuring inside a wide `r = 0.385"` (`3.5 px`) un-aperture-corrected circle gives the same drop (`1672 nJy` $\to$ `409 nJy`, ratio `4.09×`), ruling out PSF or aperture-loss artifacts.

3. **Persistence, detector defects, diffraction spikes, and moving objects all ruled out.**
   - **Predecessor persistence (`latent_check_agy.py`):** Checked all 12 release-wide same-detector predecessor exposures prior to the `WFI09` and `WFI07` detections (`latent_check_pairs.csv`): **`PASS_CLEAN`** (`0` flagged predecessors; brightest prior source within `8 px` was `AB 21.99`, `> 8 mag` below saturation).
   - **Data quality & PSF shape:** `dq_center = 0` and `dq_3x3 = 0` on 13 of 14 exposures (one Visit 17 exposure crossed an isolated bad pixel bit `32769` and is masked automatically). Peak-to-`3×3` flux concentration is `0.361–0.391`, matching unresolved field stars, and no bright star or diffraction spike lies near the field.
   - **Stationarity at Sun-Earth L2:** Centroid offset between the `2026-10-20/21` `WFI09` median (`229.704408°, +72.120889°`) and `2026-12-04` `WFI07` median (`229.704408°, +72.120890°`) is **`1.1 mas` (`0.0011"` over `44.6 d`, `< 0.0003"/day` at `2σ`)**. At ecliptic latitude `+80.7°`, Roman's L2 motion over `14.1 hr` and `44.6 d` excludes bound Solar System objects out to `> 40,000 AU`, and JPL `sb_ident` queried with Roman's exact L2 state vector returns `0` minor planets.

---

## Measured Photometry

Representative per-visit and per-epoch forced L2 measurements (`r = 0.22"` aperture with WFI PSF aperture corrections `1.43` in `F129` and `1.46` in `F146`; full 150-row exposure table including same-chip reference stars in `f1a_18exp_deep_photometry.csv`):

| Epoch (UTC) | MJD | Program / Visit | Det | Filter | Clean exps | Forced flux (nJy) | AB mag | Raw $r=0.385"$ (nJy) | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pre-2026 | — | Euclid DR1 Wide | — | `VIS` / `J` | — | $< 82$ / $< 278$ | $> 26.62$ / $> 25.29$ | — | 22 neighbours $< 12"$ detected; empty at $< 2.24"$ |
| `2026-10-20 21:35–01:01` | 61333.971 | `1028` / `v14015` | `WFI09` | `F129` | 4 × 601 s | $1958.9 \pm 10.7$ | $23.170 \pm 0.006$ | $1783.5 \pm 10.2$ | Dither shift 31 px; `dq_3x3 = 0` |
| `2026-10-21 02:56–06:22` | 61334.194 | `1028` / `v14016` | `WFI09` | `F129` | 4 × 601 s | $1939.4 \pm 10.6$ | $23.181 \pm 0.006$ | $1652.7 \pm 9.7$ | Post-proton-storm; `dq_3x3 = 0` |
| `2026-10-21 08:17–11:43` | 61334.426 | `1028` / `v14017` | `WFI09` | `F129` | 3 × 601 s | $1936.6 \pm 12.1$ | $23.182 \pm 0.007$ | $1673.8 \pm 11.3$ | 14.1 hr total span; flat `−3.5 nJy/hr` |
| `2026-12-04 14:54–15:00` | 61378.623 | `1028` / `v20029` | `WFI07` | `F146` | 3 × 120 s | $458.6 \pm 11.5$ | $24.746 \pm 0.027$ | $408.9 \pm 12.7$ | Roll rotated $44^\circ$; `−1.572 ± 0.028 mag` |

---

## Inferred Nature and Caveats

- **Supernova template fits (`SNU_055_fit.json`):** Fitting redshifted cooling + $^{56}\mathrm{Co}$-tail supernova templates (`06_crossval_and_sn_fit.py`) shows good agreement with a post-peak **stripped-envelope `SN Ibc` at $z \approx 0.25$** ($M_{\mathrm{peak}} = -17.32$, explosion near MJD `61314` / `2026-10-01`, $\chi^2/\mathrm{dof} = 0.28/1$) or a **Type `Ia` supernova at $z \approx 0.45$** ($M_{\mathrm{peak}} = -19.31$, explosion near MJD `61281`, $\chi^2/\mathrm{dof} = 0.51/1$). Plateau `SN IIP` models fade too slowly ($\chi^2 = 5.88$) unless caught right at plateau drop-off, and `SLSN-I` templates at $z \gtrsim 1$ evolve too slowly in observer frame ($\chi^2 = 682.6$).
- **Host environment:** No extended host galaxy is resolved directly beneath the point source to `AB ~ 26.5` (`VIS > 26.62` in Euclid DR1; slight widening of the `r = 0.385"`/`r = 0.22"` flux ratio from `0.863` in `F129` to `0.892` in `F146` is consistent with a faint `AB ~ 27` underlying dwarf host contributing `~30–60 nJy`, or an outskirts explosion `2.24"` / `~8–13 kpc` from the neighbouring Euclid galaxy `2297061824721205873` at `J = 23.50 AB`).
- **Caveats (measured vs. inferred):** While **real temporal fading of a stationary non-stellar point source is established at `> 11.3σ`**, Roman program `1028` sampled this sky position on only two epochs (`2026-10-20/21` in `F129` and `2026-12-04` in `F146`) with no dispersed grism/prism exposure on `F1A`. Without a spectrum or multi-band rise curve, a rare fast extragalactic nuclear/relativistic transient or an extreme outer-halo cataclysmic outburst at `d > 25 kpc` cannot be ruled out purely from two Roman epochs plus Euclid's pre-2026 upper limit; hence we report `status: candidate` and `kind: transient-candidate`.

---

## Blind Positive Controls and Left-Out Candidates Across All Four Program Groups

- **Early-PFAC `1031` (`2026-09-23` & `2026-09-29`) blind recoveries:** Our streaming L2 search on WFSC program `1031` paired with `1084` (`F4A_PFAC_EARLY_F158`) recovered known TNS supernova candidate **`AT 2026amvq` (`SNU_610`)** blind at `0.007"` (`816 ± 39 nJy` on `2026-09-23` $\to$ `1290 ± 21 nJy` on `2026-12-07`, `diff_SN = 14.7`) and independently recovered PFAC candidate **`P1084_F07` (`SNU_659`, `263.028279, +73.156938`)**, extending its flat pre-rise `F158` baseline 8.3 days earlier (`355 ± 33` and `385 ± 34 nJy` on `2026-09-23/29`, peaking at `744 ± 17 nJy` on `2026-10-29`, and declining to `569–584 nJy` in December; listed in `cat_candidates_pfac1084.csv` of `roman-j173931p725738-transient` and not claimed as a new discovery here). Other known `1084`/`1042` transients either lay outside `1031`'s single-pointing footprint (`AT 2026amvp`, `SN 149014`, `1042` NEP SNe) or were fainter (`26.2–26.9 AB`) than `1031`'s single-`136 s` exposure completeness (`m_{50} = 25.28–25.74 AB`).
- **Held-back two-epoch cross-band candidates in Program `1028` (`Left out`):** Three additional pixel-clean `F1A_1028_229p72` sources with large `F129` vs `F146` differences are documented in `f1a_deep_verification_summary.csv` and deliberately **left out** of discovery claims because two-epoch cross-band `F129`/`F146` data alone cannot mathematically exclude steady extreme SEDs for them:
  - `SNU_090` (`228.547103, +71.517466`): `58.3 ± 6.1 nJy` (`F129`) $\to$ `334.0 ± 10.2 nJy` (`F146`, `F146/F129 = 5.73×`, absent in Euclid DR1 Wide); because `F146` extends to `2.00 µm` outside `F129`, an extreme `VIS`-dropout $z \sim 2.8\text{--}3.2$ Balmer-break galaxy (`F146/F129 = 4.4–6.5`) cannot be strictly excluded without a second `F146` epoch.
  - `SNU_153` (`228.665598, +71.827019`): `130.7 ± 6.5 nJy` (`F129`) $\to$ `486.7 ± 11.1 nJy` (`F146`, `F146/F129 = 3.72×`, outside Euclid DR1 footprint); likewise compatible with a steady $z \sim 2.6$ Balmer-break galaxy.
  - `SNU_150` (`228.926464, +71.927432`): `490.0 ± 5.1 nJy` (`F129`) $\to$ `169.8 ± 9.9 nJy` (`F146`, `F129/F146 = 2.886 ± 0.170`, outside Euclid DR1 footprint); sits just below the `3.034` strict steady-spectrum bound.
- **Pixel-diagnosed false-transient modes (`pixel_and_latent_vetting_summary.csv`):** All remaining 28 L2-vetted candidates across `1013+1016` (`F2`), `1033+1034+1028NEP` (`F3`), `1031+1084` (`F4A`), and `1028+1033` (`F4B`) were cleanly rejected as rotating bright-star diffraction spikes (`8`), `DO_NOT_USE` dead-pixel galaxy-core dropouts at one dither (`3`), single-exposure `HOT`/`JUMP_DET` hits (`2`), or steady galaxies with cross-extractor aperture offsets (`15`).
"""

    full_md = f"---\n{yaml_str}\n---\n\n{body.lstrip()}"
    full_md = sanitize_text(full_md)
    (PKG_DIR / f"{ENTRY_ID}.md").write_text(full_md, encoding="utf-8")


def main():
    reuse_cutouts = "--reuse-cutouts" in sys.argv[1:]
    wait_for_load_gate(25.5, label="07_build_skydex")
    cached_cutouts: dict[str, bytes] = {}
    cutout_names = ("f129_oct2021.webp", "f146_dec04.webp", "diff_f146_minus_f129.webp")
    if reuse_cutouts and all((ASSET_DIR / fn).exists() for fn in cutout_names):
        for fn in cutout_names:
            cached_cutouts[fn] = (ASSET_DIR / fn).read_bytes()
    if PKG_DIR.exists():
        shutil.rmtree(PKG_DIR)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    STAGED_CODE_DIR.mkdir(parents=True, exist_ok=True)

    if cached_cutouts:
        print("1. Restoring verified native 512x512 linear-stretch WebP cutouts...", flush=True)
        for fn, b in cached_cutouts.items():
            (ASSET_DIR / fn).write_bytes(b)
    else:
        print("1. Rendering native 512x512 linear-stretch WebP cutouts...", flush=True)
        build_native_cutout_webps()
    print("2. Rendering publication diagnostic figures (<=145 KB WebP)...", flush=True)
    build_diagnostic_figures()
    print("3. Staging and sanitizing reproducible code & tables...", flush=True)
    repro_items = copy_and_sanitize_code_and_tables()
    print("4. Writing Skydex finding markdown...", flush=True)
    build_finding_markdown(repro_items)

    all_files = [p for p in PKG_DIR.rglob("*") if p.is_file()]
    tot_bytes = sum(p.stat().st_size for p in all_files)
    print(f"\nPackage built at skydex/{ENTRY_ID}/: {len(all_files)} files, {tot_bytes/1024:.1f} KB ({tot_bytes/1e6:.2f} MB)", flush=True)
    for p in sorted(ASSET_DIR.glob("*.webp")):
        print(f"  Asset {p.name}: {p.stat().st_size/1024:.1f} KB", flush=True)


if __name__ == "__main__":
    main()
