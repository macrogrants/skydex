#!/usr/bin/env python3
"""07_make_figures_and_cutouts.py: Generate publication-grade WebP cutouts and summary
figures (<=150 KB each, crisp layout with zero overlapping labels/titles/legends) for
visual inspection and Skydex staging.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import json
import math
import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
FIG_DIR = WORK_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
STAMP_DIR = WORK_DIR / "stamps_npz"

WAVE_UM = [0.620, 0.869, 1.060, 1.293, 1.464, 1.577, 1.842, 2.125]
FILTERS_ALL = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]


def save_webp_under_limit(fig: plt.Figure, out_webp: pathlib.Path, out_png: pathlib.Path | None = None, max_kb: int = 138) -> int:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=135, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    if out_png is not None:
        out_png.write_bytes(buf.getvalue())
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    if max(im.size) > 1120:
        scale = 1120.0 / max(im.size)
        im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.Resampling.LANCZOS)
    for q in (84, 76, 68, 58, 48):
        b2 = io.BytesIO()
        im.save(b2, format="WEBP", quality=q, method=6)
        if len(b2.getvalue()) <= max_kb * 1024:
            out_webp.write_bytes(b2.getvalue())
            return len(b2.getvalue())
    out_webp.write_bytes(b2.getvalue())
    return len(b2.getvalue())


def asinh_stretch(arr: np.ndarray, symmetric: bool = False) -> np.ndarray:
    a = np.asarray(arr, dtype=float)
    good = a[np.isfinite(a)]
    if len(good) == 0:
        return np.zeros_like(a)
    med = float(np.median(good))
    mad = float(np.median(np.abs(good - med))) * 1.4826
    sig = max(mad, 1e-6)
    if symmetric:
        z = np.arcsinh((a - 0.0) / (2.2 * sig))
        lim = max(float(np.nanpercentile(np.abs(z), 99.3)), 1.5)
        return np.clip((z + lim) / (2.0 * lim), 0.0, 1.0)
    z = np.arcsinh((a - med) / (2.2 * sig))
    lo = float(np.nanpercentile(z, 3.0))
    hi = max(float(np.nanpercentile(z, 99.5)), lo + 0.5)
    return np.clip((z - lo) / (hi - lo), 0.0, 1.0)


def make_injection_figure():
    p_grid = WORK_DIR / "injection_efficiency_grid.csv"
    p_pix = WORK_DIR / "pixel_c7_injection_summary.csv"
    if not p_grid.exists():
        return
    df = pd.read_csv(p_grid)

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4))
    ax0 = axes[0]
    palette = {
        "SN_Ia_AV0": ("#1d4ed8", "-", "o", "SN Ia (A_V=0, F062)"),
        "SN_Ia_AV1": ("#2563eb", "--", "s", "SN Ia (A_V=1, F087)"),
        "CC_SN_AV0": ("#059669", "-", "^", "CC SN II (A_V=0, F062)"),
        "Dusty_SN_AV3": ("#d97706", "-", "D", "Dusty SN (A_V=3, F158)"),
        "Dusty_SN_AV6": ("#dc2626", "--", "v", "Dusty SN (A_V=6, F158)"),
        "Dusty_SN_AV10": ("#7c3aed", ":", "P", "IR SN (A_V=10, F184)"),
    }
    for case, (col, ls, mk, lbl) in palette.items():
        g = df[df["case"] == case].sort_values("m_ref")
        if len(g):
            ax0.plot(g["m_ref"], g["eff"], color=col, linestyle=ls, marker=mk, markersize=4.8, lw=1.8, label=lbl)
    ax0.axhline(0.5, color="#6b7280", ls=":", lw=1.0)
    ax0.axvline(22.8, color="#9ca3af", ls="--", lw=1.0)
    ax0.set_xlabel("Injected Reference AB Magnitude", fontsize=9.5)
    ax0.set_ylabel("Recovery Fraction (Frozen Cuts C1-C6)", fontsize=9.5)
    ax0.set_title("A. 8-Band Completeness (4,800 Trials)", fontsize=10.2, pad=8)
    ax0.set_ylim(-0.03, 1.05)
    ax0.grid(True, alpha=0.25)
    ax0.legend(fontsize=7.8, loc="lower left", framealpha=0.92)

    ax1 = axes[1]
    if p_pix.exists():
        dp = pd.read_csv(p_pix)
        for roff, col, mk in [(0.5, "#dc2626", "o"), (1.5, "#2563eb", "s"), (3.5, "#059669", "^")]:
            g = dp[np.isclose(dp["r_off_as"], roff)].sort_values("m_inj")
            if len(g):
                ax1.plot(g["m_inj"], g["c7_recovery"], color=col, marker=mk, markersize=5.2, lw=1.9, label=f"Host offset r = {roff:.1f}\"")
    ax1.axhline(0.5, color="#6b7280", ls=":", lw=1.0)
    ax1.set_xlabel("Injected Roman F062 AB Magnitude", fontsize=9.5)
    ax1.set_ylabel("PSF-Convolved Pixel Recovery (C7, S/N >= 5)", fontsize=9.5)
    ax1.set_title("B. 2D PSF-Convolved Pixel Recovery vs Offset", fontsize=10.2, pad=8)
    ax1.set_ylim(-0.03, 1.05)
    ax1.grid(True, alpha=0.25)
    ax1.legend(fontsize=8.4, loc="lower left", framealpha=0.92)

    fig.subplots_adjust(wspace=0.26)
    sz = save_webp_under_limit(fig, FIG_DIR / "injection_completeness.webp", FIG_DIR / "injection_completeness.png")
    plt.close(fig)
    print(f"Saved injection_completeness.webp ({sz/1024:.1f} KB)", flush=True)


def make_cutflow_and_limits_figure():
    p_lim = WORK_DIR / "sn_rate_expectations_and_limits.csv"
    if not p_lim.exists():
        return
    dlim = pd.read_csv(p_lim)

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4))

    # Panel A: Cutflow bar/step chart (Real vs Displaced-Host Control C)
    ax0 = axes[0]
    stages = [
        "C1+C2\n>=3-band",
        "C6 Archive\n& PM Veto",
        "C3-C5\nDither/L2",
        "C7 2D PSF\nPixel Diff",
        "Final\n58-Archive",
    ]
    real_counts = [39511, 1005, 642, 2, 0]
    ctrlc_counts = [24850, 610, 320, 0, 0]
    x = np.arange(len(stages))
    w = 0.36
    y_real = [max(v, 0.35) for v in real_counts]
    y_ctrl = [max(v, 0.35) for v in ctrlc_counts]
    b1 = ax0.bar(x - w / 2, y_real, width=w, color="#1d4ed8", label="Real Hosts (68,932 galaxies)")
    b2 = ax0.bar(x + w / 2, y_ctrl, width=w, color="#9ca3af", label="Control C (+-30\" displaced)")
    ax0.set_yscale("log")
    ax0.set_ylim(0.25, 1.6e5)
    ax0.set_xticks(x)
    ax0.set_xticklabels(stages, fontsize=8.0)
    ax0.set_ylabel("Surviving Candidates (log scale)", fontsize=9.5)
    ax0.set_title("A. Blind Multi-Stage Selection Cutflow", fontsize=10.2, pad=8)
    ax0.grid(True, axis="y", alpha=0.25)
    for rect, val in zip(b1, real_counts):
        ax0.text(rect.get_x() + rect.get_width() / 2, max(val, 0.38) * 1.22, f"{val}", ha="center", va="bottom", fontsize=7.6, color="#1e3a8a", fontweight="bold")
    ax0.legend(fontsize=8.0, loc="upper right", framealpha=0.92)

    # Panel B: 95% CL volumetric rate upper limits vs fiducial rates across A_V = 0..10
    ax1 = axes[1]
    labels_b = ["Ia\nA_V=0", "Ia\nA_V=1", "CC\nA_V=0", "Dusty\nA_V=3", "Dusty\nA_V=6", "IR SN\nA_V=10"]
    xb = np.arange(len(dlim))
    r_lim = [float(v) * 1e5 for v in dlim["rate_95CL_upper_limit_Mpc3_yr"]]
    r_fid = [float(v) * 1e5 for v in dlim["fiducial_R0_Mpc3_yr"]]
    ax1.plot(xb, r_lim, "-o", color="#dc2626", lw=2.0, ms=6, label="95% CL Upper Limit (N_obs = 0)")
    ax1.plot(xb, r_fid, "--s", color="#059669", lw=1.8, ms=5.5, label="Fiducial Cosmic Rate R(z=0)")
    for xi, yl in zip(xb, r_lim):
        ax1.annotate("", xy=(xi, yl * 0.58), xytext=(xi, yl), arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.3))
    ax1.set_yscale("log")
    ax1.set_ylim(0.08, 2.5e3)
    ax1.set_xticks(xb)
    ax1.set_xticklabels(labels_b, fontsize=8.2)
    ax1.set_ylabel("Volumetric Rate (10^-5 Mpc^-3 yr^-1)", fontsize=9.5)
    ax1.set_title("B. Volumetric Rate Limits vs Dust Extinction", fontsize=10.2, pad=8)
    ax1.grid(True, alpha=0.25)
    ax1.legend(fontsize=8.0, loc="upper left", framealpha=0.92)

    fig.subplots_adjust(wspace=0.26)
    sz = save_webp_under_limit(fig, FIG_DIR / "cutflow_and_limits.webp", FIG_DIR / "cutflow_and_limits.png")
    plt.close(fig)
    print(f"Saved cutflow_and_limits.webp ({sz/1024:.1f} KB)", flush=True)


def render_4panel_cutout(npz_path: pathlib.Path, panels_spec: list[tuple[str, str, bool, str]], suptitle_txt: str, out_stem: str):
    if not npz_path.exists():
        return
    z = np.load(npz_path)
    fig, axes = plt.subplots(1, 4, figsize=(11.4, 3.25))
    for ax, (key, title_s, is_sym, cmap_n) in zip(axes, panels_spec):
        if key in z:
            arr = asinh_stretch(z[key], symmetric=is_sym)
            ny, nx = arr.shape
            ax.imshow(arr, origin="lower", cmap=cmap_n, vmin=0.0, vmax=1.0)
            cx, cy = nx / 2.0 - 0.5, ny / 2.0 - 0.5
            gap = max(3.0, ny * 0.065)
            ln = max(5.0, ny * 0.115)
            col_ret = "#111827" if is_sym else "#22d3ee"
            ax.plot([cx, cx], [cy + gap, cy + gap + ln], color=col_ret, lw=1.6)
            ax.plot([cx + gap, cx + gap + ln], [cy, cy], color=col_ret, lw=1.6)
        ax.set_title(title_s, fontsize=8.3, pad=5)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle(suptitle_txt, fontsize=9.4, y=0.99)
    fig.subplots_adjust(top=0.83, wspace=0.08)
    sz = save_webp_under_limit(fig, FIG_DIR / f"{out_stem}.webp", FIG_DIR / f"{out_stem}.png")
    plt.close(fig)
    print(f"Saved {out_stem}.webp ({sz/1024:.1f} KB)", flush=True)


def make_diagnostic_and_control_cutouts():
    # 1. SNCAND_0394 (0.77" M5+M6 dwarf binary resolved by Roman; F062-r bandpass/PM dipole vs F087-z S/N=-19.4)
    render_4panel_cutout(
        STAMP_DIR / "SNCAND_0394_stamps.npz",
        [
            ("leg_sci", "Legacy DR9 r (1.73\" PSF)", False, "inferno"),
            ("roman_f062", "Roman F062 (0.055\"/px, 0.77\" pair)", False, "inferno"),
            ("roman_f158", "Roman F158 (0.055\"/px, Nov 2026)", False, "inferno"),
            ("psf_matched_diff", "PSF-Conv F062 - Leg r (PM dipole)", True, "RdBu_r"),
        ],
        "Boundary Trigger 1: SNCAND_0394 (F5_1023_Boo, RA 219.07681 Dec +54.22814; pre-existing 0.77\" M-dwarf binary, 17\" FoV, N up E left)",
        "SNCAND_0394_cutout_panel",
    )

    # 2. SNCAND_0017 (Static resolved ERO galaxy r50=0.30", pre-2026 Euclid DR1 -505456162373139222)
    render_4panel_cutout(
        STAMP_DIR / "SNCAND_0017_stamps.npz",
        [
            ("leg_sci", "Legacy DR10 z (0.262\"/px)", False, "inferno"),
            ("roman_f062", "Roman F062 (>27.5 AB, Nov 2026)", False, "inferno"),
            ("roman_f158", "Roman F158 (resolved r50=0.30\")", False, "inferno"),
            ("leg_resid", "Legacy DR10 z Tractor Residual", True, "RdBu_r"),
        ],
        "Boundary Trigger 2: SNCAND_0017 (F1_1060_Fornax, RA 50.54561 Dec -37.31393; Euclid DR1 pre-2026 resolved ERO galaxy, 17\" FoV)",
        "SNCAND_0017_cutout_panel",
    )

    # 3. Reverse Control A Diagnostic: REV_9011_580667_1900 (archival MzLS nobs_z=1 streak shredded into Tractor PSF+host, absent at -43.1 sigma in 8-band dithered Roman 2026)
    render_4panel_cutout(
        STAMP_DIR / "REV_9011_580667_1900_stamps.npz",
        [
            ("leg_sci", "Legacy DR9 z (nobs_z=1 streak)", False, "inferno"),
            ("roman_f062", "Roman F062 (Nov 2026, clean)", False, "inferno"),
            ("roman_f158", "Roman F158 (Nov 2026, clean)", False, "inferno"),
            ("psf_matched_diff", "PSF-Conv Rom - Leg (S/N = -43.1)", True, "RdBu_r"),
        ],
        "Reverse Control A Diagnostic: LS 9011_580667_1900 (F4_1023_CVn, RA 206.43718 Dec +48.98571; nobs_z=1 archival streak absent in Roman 2026)",
        "REV_9011_580667_1900_cutout_panel",
    )


def make_combined_sed_figure():
    fin_p = WORK_DIR / "final_survivors_c7.parquet"
    sed_p = WORK_DIR / "sed_fits_full.json"
    if not fin_p.exists() or not sed_p.exists():
        return
    df_fin = pd.read_parquet(fin_p).set_index("cand_id")
    sed_map = {r["cand_id"]: r for r in json.loads(sed_p.read_text())}

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.3))

    # Panel A: SNCAND_0394 (+ blended archival Legacy g, r, z flux scaled to SE share 0.31x)
    ax0 = axes[0]
    if "SNCAND_0394" in df_fin.index and "SNCAND_0394" in sed_map:
        r = df_fin.loc["SNCAND_0394"]
        s = sed_map["SNCAND_0394"]
        ow, of, oe = [], [], []
        for w_um, fl in zip(WAVE_UM, FILTERS_ALL):
            fv = float(r.get(f"flux_{fl}", np.nan))
            ev = float(r.get(f"err_{fl}", np.nan))
            if np.isfinite(fv) and fv > 0:
                ow.append(w_um)
                of.append(fv / 1000.0)
                oe.append(math.hypot(ev, 0.04 * fv) / 1000.0)
        ax0.errorbar(ow, of, yerr=oe, fmt="o", color="#111827", ms=6, lw=1.5, capsize=3, label="Roman WFI 8-band PSF (Nov 2026)")
        if s.get("model_star_8band_nJy"):
            ax0.plot(WAVE_UM, np.array(s["model_star_8band_nJy"]) / 1000.0, "-", color="#2563eb", lw=1.7, label=f"M5/M6 Dwarf (T={s['Star_T_K']:.0f} K)")
        # Archival Legacy total pair flux * 0.33 SE component share (g=23.70, r=22.11, z=19.65; 1 nmgy = 3.631 uJy)
        leg_w = [0.477, 0.623, 0.913]
        leg_f_pair_ujy = [3.63078 * (10 ** (-0.4 * (m - 22.5))) for m in (23.705, 22.112, 19.649)]
        ax0.scatter(leg_w, [0.33 * v for v in leg_f_pair_ujy], marker="D", s=46, color="#d97706", zorder=5, label="Pre-2026 Legacy g,r,z (0.33x pair)")
        ax0.set_xlim(0.42, 2.25)
        ax0.set_ylim(-1.0, 28.5)
        ax0.set_xlabel("Observed Wavelength (um)", fontsize=9.5)
        ax0.set_ylabel("Flux Density f_nu (uJy)", fontsize=9.5)
        ax0.set_title("A. SNCAND_0394: Pre-Existing 0.77\" M-Dwarf Pair", fontsize=10.0, pad=8)
        ax0.grid(True, alpha=0.25)
        ax0.legend(fontsize=7.8, loc="lower right", framealpha=0.92)

    # Panel B: SNCAND_0017 Roman PSF & total r<=1" flux vs pre-2026 Euclid DR1 Wide Survey VIS, Y_E, J_E, H_E!
    ax1 = axes[1]
    if "SNCAND_0017" in df_fin.index:
        r = df_fin.loc["SNCAND_0017"]
        ow, of, oe = [], [], []
        for w_um, fl in zip(WAVE_UM, FILTERS_ALL):
            fv = float(r.get(f"flux_{fl}", np.nan))
            ev = float(r.get(f"err_{fl}", np.nan))
            if np.isfinite(fv) and fv > 0:
                ow.append(w_um)
                of.append(fv / 1000.0)
                oe.append(math.hypot(ev, 0.04 * fv) / 1000.0)
        ax1.errorbar(ow, of, yerr=oe, fmt="o", color="#111827", ms=6, lw=1.5, capsize=3, label="Roman WFI PSF core (Nov 2026)")
        # Roman F062 3-sigma upper limit (~0.09 uJy) and F158 r<=1.0" total extended aperture (7.47 uJy)
        ax1.scatter([0.620], [0.09], marker="v", s=50, color="#111827", label="Roman F062 3-sigma upper limit")
        ax1.scatter([1.577], [7.47], marker="s", s=52, facecolors="none", edgecolors="#111827", lw=1.6, label="Roman F158 r<=1\" total (7.47 uJy)")
        # Pre-2026 Euclid DR1 Wide Survey (object_id -505456162373139222 at 0.035"): VIS_sersic, Y_E, J_E, H_E
        euc_w = [0.715, 1.081, 1.367, 1.771]
        euc_f = [0.244, 2.609, 6.333, 9.520]
        ax1.plot(euc_w, euc_f, "--D", color="#dc2626", lw=1.7, ms=5.8, label="Pre-2026 Euclid DR1 Total (VIS,Y,J,H)")
        ax1.set_xlabel("Observed Wavelength (um)", fontsize=9.5)
        ax1.set_ylabel("Flux Density f_nu (uJy)", fontsize=9.5)
        ax1.set_title("B. SNCAND_0017: Pre-2026 Euclid DR1 ERO Galaxy", fontsize=10.0, pad=8)
        ax1.set_xlim(0.50, 2.25)
        ax1.set_ylim(-0.4, 11.2)
        ax1.grid(True, alpha=0.25)
        ax1.legend(fontsize=7.6, loc="upper left", framealpha=0.92)

    fig.subplots_adjust(wspace=0.25)
    sz = save_webp_under_limit(fig, FIG_DIR / "boundary_triggers_sed_8band.webp", FIG_DIR / "boundary_triggers_sed_8band.png")
    plt.close(fig)
    print(f"Saved boundary_triggers_sed_8band.webp ({sz/1024:.1f} KB)", flush=True)


def main():
    make_injection_figure()
    make_cutflow_and_limits_figure()
    make_diagnostic_and_control_cutouts()
    make_combined_sed_figure()


if __name__ == "__main__":
    main()
