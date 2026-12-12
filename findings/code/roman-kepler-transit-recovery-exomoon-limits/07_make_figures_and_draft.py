#!/usr/bin/env python3
"""Step 07: Generate publication-grade .webp figures (<= 150 KB each) and build the
complete, sanitized Skydex draft package in:
  agy/exomoons_roman/skydex/roman-kepler-transit-recovery-exomoon-limits/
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
import re
import shutil
import warnings

warnings.simplefilter("ignore")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
BASE_DIR = PROJECT_ROOT / "agy" / "exomoons_roman"
WORK_DIR = BASE_DIR / "work"
CODE_DIR = BASE_DIR / "code"
ENTRY_ID = "roman-kepler-transit-recovery-exomoon-limits"
DRAFT_DIR = BASE_DIR / "skydex" / ENTRY_ID
ASSETS_DIR = DRAFT_DIR / "assets"
STAGED_CODE = DRAFT_DIR / "code"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
STAGED_CODE.mkdir(parents=True, exist_ok=True)


def save_webp(fig: plt.Figure, out_path: pathlib.Path, dpi: int = 150, max_kb: int = 145) -> int:
    """Render matplotlib figure to WebP strictly <= max_kb KB."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    for q in (88, 80, 72, 62, 50):
        b2 = io.BytesIO()
        im.save(b2, format="WEBP", quality=q, method=6)
        data = b2.getvalue()
        if len(data) <= max_kb * 1024:
            out_path.write_bytes(data)
            return len(data)
    # Downscale slightly if still > max_kb
    im = im.resize((int(im.width * 0.8), int(im.height * 0.8)), Image.Resampling.LANCZOS)
    b2 = io.BytesIO()
    im.save(b2, format="WEBP", quality=75, method=6)
    data = b2.getvalue()
    out_path.write_bytes(data)
    return len(data)


def make_figure_1_koi217():
    """Figure 1: KOI-217 b Roman F213 (2.13 um) transit recovery vs Kepler optical transit,
    multi-band 1007 OOT controls, and L2 pixel-level cutouts."""
    lc = pd.read_csv(WORK_DIR / "channelA_results" / "KOI-217_b_clean_lc.csv")
    mb = pd.read_csv(WORK_DIR / "channelA_results" / "channelA_multiband.csv")
    eph = json.loads((WORK_DIR / "vetting" / "koi217_ephemeris_17yr.json").read_text())
    pix = json.loads((WORK_DIR / "vetting" / "koi217_pixel_summary.json").read_text())
    stamps = np.load(WORK_DIR / "vetting" / "koi217_f213_stamps.npz")
    kz = np.load(WORK_DIR / "kepler_lc_cache" / "kplr009595827.npz")

    # Phase relative to Kepler linear ephemeris propagated to Nov 2026
    per_k = eph["kepler_per_d"]
    t0_k = eph["kepler_t0_mjd"]

    # Kepler phase-folded curve (binned in 5-min bins around transit)
    k_dt_hr = (((kz["time"] - t0_k + 0.5 * per_k) % per_k) - 0.5 * per_k) * 24.0
    km = np.abs(k_dt_hr) <= 4.0
    k_dt_s, k_fl_s = k_dt_hr[km], kz["flux"][km]
    bins = np.linspace(-3.5, 3.5, 85)
    bx, by = [], []
    for i in range(len(bins) - 1):
        m = (k_dt_s >= bins[i]) & (k_dt_s < bins[i + 1])
        if np.sum(m) >= 5:
            bx.append(0.5 * (bins[i] + bins[i + 1]))
            by.append(np.median(k_fl_s[m]))

    # Roman F213 points phased to TESS TOI-4426.01 (and showing Kepler offset)
    f213 = lc[lc["filt"] == "f213"].copy()
    f213["dt_hr_kep"] = (((f213["bjd_mjd"].values - t0_k + 0.5 * per_k) % per_k) - 0.5 * per_k) * 24.0
    # Show zoomed transit window [-4, +4] hr + full OOT baseline points wrapped into [-3.5, +3.5] or plotted separately
    fig = plt.figure(figsize=(12.6, 4.5))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.45, 1.05, 1.0], wspace=0.45)

    # Panel A: Phase-folded F213 transit + Kepler optical reference
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(bx, by, color="#94a3b8", lw=2.0, label="Kepler Q1-Q17 optical (1.922%)", zorder=2)
    oot = f213[f213["prog"] == 1043]
    # Plot 1043 OOT points folded around transit (points within +/- 3.5 hr, plus summary OOT band)
    oot_near = oot[oot["dt_hr_kep"].abs() <= 3.5]
    ax1.axhline(1.0, color="#cbd5e1", ls="--", lw=1.0, zorder=1)
    ax1.axhspan(1.0 - 0.0052, 1.0 + 0.0052, color="#e2e8f0", alpha=0.45, label="Roman 1043 F213 OOT MAD (0.52%, n=80)")
    if len(oot_near):
        ax1.errorbar(oot_near["dt_hr_kep"], oot_near["flux_norm"], yerr=oot_near["flux_err"],
                     fmt="o", ms=3.5, color="#64748b", alpha=0.65, lw=0.7, label="Roman 1043 F213 near-transit")
    det_cols = {7: "#dc2626", 4: "#2563eb", 1: "#16a34a"}
    for det_id in (7, 4, 1):
        sub = f213[(f213["prog"] == 1007) & (f213["det"] == det_id)]
        ax1.errorbar(sub["dt_hr_kep"], sub["flux_norm"], yerr=sub["flux_err"],
                     fmt="s", ms=5.5, color=det_cols[det_id], lw=1.1, zorder=5,
                     label=f"Roman 1007 F213 wfi{det_id:02d} (n={len(sub)})")
    ax1.set_xlim(-3.5, 3.5)
    ax1.set_ylim(0.946, 1.018)
    ax1.set_xlabel("Time from Kepler linear mid-transit (hours)")
    ax1.set_ylabel("Relative flux (same-filter calibrated)")
    ax1.set_title("A. KOI-217 b F213 (2.13 µm) Transit", fontsize=10.5)
    ax1.legend(fontsize=6.9, loc="lower left", frameon=True, framealpha=0.92)
    ax1.grid(alpha=0.22)

    # Panel B: Multi-band 1007 vs 1043 In-Transit vs OOT Controls
    ax2 = fig.add_subplot(gs[0, 1])
    order_f = ["f213", "f184", "f158", "f129", "f106"]
    mb_s = mb.set_index("filt").reindex(order_f).reset_index()
    x_pos = np.arange(len(mb_s))
    colors = ["#dc2626" if m == "IN_TRANSIT" else "#3b82f6" for m in mb_s["mode"]]
    ax2.axhline(0.0, color="#64748b", ls="--", lw=1.0)
    ax2.axhline(19224.0, color="#16a34a", ls=":", lw=1.4, label="Kepler optical depth (19,224 ppm)")
    ax2.errorbar(x_pos, mb_s["depth_ppm"], yerr=mb_s["depth_err_ppm"], fmt="none", ecolor="#1e293b", capsize=3.5, lw=1.2)
    ax2.scatter(x_pos, mb_s["depth_ppm"], c=colors, s=55, zorder=5)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(["F213\n(in-tr)", "F184\n(OOT)", "F158\n(OOT)", "F129\n(OOT)", "F106\n(OOT)"], fontsize=8)
    ax2.set_ylabel("1007 vs 1043 depth (ppm)")
    ax2.set_title("B. In-Transit vs OOT Controls", fontsize=10.5)
    ax2.set_ylim(-20000, 26000)
    ax2.annotate("19,058 ± 1,396 ppm\n(13.7σ white / 6.3σ red)", xy=(0, 19058), xytext=(0.55, 11000),
                 fontsize=7.3, fontweight="bold", color="#b91c1c",
                 arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=0.9))
    ax2.legend(fontsize=7.0, loc="lower right")
    ax2.grid(alpha=0.22)

    # Panel C: L2 Pixel-level F213 stamps (IN-TRANSIT 1007 vs OOT 1043 on wfi07)
    ax3 = fig.add_subplot(gs[0, 2])
    s_in = stamps["IN_TRANSIT_1007_0_target"]
    s_oot = stamps["OUT_OF_TRANSIT_1043_0_target"]
    # Side-by-side composite 21x21 stamps with 2px white divider
    c_in = s_in[10:31, 10:31]
    c_oot = s_oot[10:31, 10:31]
    vmax = np.nanpercentile(np.concatenate([c_in.ravel(), c_oot.ravel()]), 99.5)
    vmin = np.nanpercentile(np.concatenate([c_in.ravel(), c_oot.ravel()]), 10)
    comp = np.hstack([np.log10(np.maximum(c_in - vmin + 10.0, 10.0)),
                      np.full((21, 2), np.nan),
                      np.log10(np.maximum(c_oot - vmin + 10.0, 10.0))])
    ax3.imshow(comp, origin="lower", cmap="inferno")
    # Draw r=6 px aperture circles
    th = np.linspace(0, 2 * math.pi, 100)
    ax3.plot(10 + 6 * np.cos(th), 10 + 6 * np.sin(th), color="#38bdf8", lw=1.1, ls="--")
    ax3.plot(33 + 6 * np.cos(th), 10 + 6 * np.sin(th), color="#38bdf8", lw=1.1, ls="--")
    ax3.text(10, 18.8, "1007 IN-TR\n(wfi07 F213)", color="white", ha="center", va="top", fontsize=7.5, fontweight="bold")
    ax3.text(33, 18.8, "1043 OOT\n(wfi07 F213)", color="white", ha="center", va="top", fontsize=7.5, fontweight="bold")
    ax3.set_xticks([]); ax3.set_yticks([])
    ax3.set_title(f"C. L2 Pixel Check (2.3\"×2.3\" each)")
    ax3.set_xlabel(f"Forced r=6px depth: {pix['pix_diff_depth_ppm']/1e4:.3f}%\nCentroid shift: {pix['cent_shift_px']:.4f} px ({pix['cent_shift_mas']:.1f} mas)", fontsize=8)

    sz = save_webp(fig, ASSETS_DIR / "koi217_roman_f213_transit.webp")
    print(f"Saved koi217_roman_f213_transit.webp ({sz/1024:.1f} KB)")


def make_figure_2_ephemeris():
    """Figure 2: 17.5-year (2009-2026, 1,637 orbits) Kepler -> TESS -> Roman O-C diagram for KOI-217 b."""
    tdf = pd.read_csv(WORK_DIR / "vetting" / "koi217_kepler_timings.csv")
    eph = json.loads((WORK_DIR / "vetting" / "koi217_ephemeris_17yr.json").read_text())

    per_k = eph["kepler_per_d"]
    t0_k = eph["kepler_t0_mjd"]
    # TESS TOI 4426.01 epoch
    t_tess = 59421.626663
    n_tess = int(round((t_tess - t0_k) / per_k))
    oc_tess = (t_tess - (t0_k + n_tess * per_k)) * 1440.0

    # Roman 1007 F213 window (Nov 2026, N=1637): full transit depth constrains mid-time within
    # [t_f213_end - 0.5*T14, t_f213_start + 0.5*T14] around t_f213_mid (+37.5 min from Kepler pred)
    # More tightly, full flat-bottomed depth constrains |t_f213_mid - Tc| <= 65 min -> Tc in [-27.5, +102.5] min
    n_rom = eph["n_orbits_kepler_to_roman"]
    oc_rom_mid = eph["roman_f213_minus_kepler_pred_min"]

    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    # Linear ephemeris uncertainty cone (3 sigma)
    ep_grid = np.linspace(-20, 1700, 300)
    sig_grid = np.hypot(eph["kepler_t0_err_d"], ep_grid * eph["kepler_per_err_d"]) * 1440.0
    ax.fill_between(ep_grid, -3 * sig_grid, 3 * sig_grid, color="#93c5fd", alpha=0.35, label="Kepler linear ephemeris ±3σ cone")
    ax.axhline(0.0, color="#2563eb", lw=1.2, ls="--")

    # Plot Kepler Q1-Q17 transits
    ax.errorbar(tdf["epoch"], tdf["oc_min"], yerr=tdf["tc_err_d"] * 1440.0,
                fmt="o", ms=2.6, color="#334155", alpha=0.55, elinewidth=0.6,
                label=f"Kepler Q1-Q17 (n={len(tdf)}, RMS={eph['kepler_ttv_rms_min']:.2f} min)")
    # Plot TESS TOI-4426.01 reference epoch
    ax.errorbar([n_tess], [oc_tess], yerr=[5.0], fmt="D", ms=6.5, color="#f59e0b", zorder=6,
                label=f"TESS TOI-4426.01 (2021, O-C={oc_tess:+.1f} min)")
    # Plot Roman Nov 2026 F213 in-transit epoch & flat-bottomed constraint interval
    ax.errorbar([n_rom], [oc_rom_mid], yerr=[[65.0], [65.0]], fmt="s", ms=7.5, color="#dc2626", capsize=4.5, lw=1.8, zorder=7,
                label=f"Roman 1007 F213 (Nov 2026, N={n_rom}: full transit at {oc_rom_mid:+.1f} min)")

    # Show hypothetical rapid orbital decay curve (dP/dt = -5e-8, P/Pdot ~ 2 Myr) ruled out by Roman!
    pdot_test = -8e-8
    oc_decay = 0.5 * pdot_test * (ep_grid ** 2) * per_k * 1440.0
    ax.plot(ep_grid, oc_decay, color="#9333ea", ls="-.", lw=1.3, label=r"Hypothetical decay ($\dot{P}=-8\times 10^{-8}$, ruled out)")

    ax.set_xlim(-40, 1730)
    ax.set_ylim(-140, 130)
    ax.set_xlabel("Transit epoch N since May 2009 (17.5-year Kepler → TESS → Roman baseline)")
    ax.set_ylabel("O − C relative to Kepler linear ephemeris (minutes)")
    ax.set_title("KOI-217 b (Kepler-71 b): 17.5-Year Transit Timing Baseline with Roman F213")
    ax.legend(fontsize=7.8, loc="lower left", frameon=True)
    ax.grid(alpha=0.25)

    sz = save_webp(fig, ASSETS_DIR / "koi217_17yr_ephemeris.webp")
    print(f"Saved koi217_17yr_ephemeris.webp ({sz/1024:.1f} KB)")


def make_figure_3_channelB():
    """Figure 3: Channel B 30 Kepler cool giants inside Roman footprint — Real vs Control
    Hill-sphere dip S/N and synthetic physical exomoon radius/mass upper limits."""
    cb = pd.read_csv(WORK_DIR / "channelB_results" / "channelB_summary.csv")
    void_set = {"Kepler-9 b", "Kepler-9 c", "Kepler-468 b", "Kepler-539 b"}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.6), gridspec_kw={"wspace": 0.54})

    # Panel A: Real vs Max Control (Inverted / Displaced) Hill-sphere Dip SNR_red
    ctrl_max = np.maximum(cb["inv_dip_snr"].values, cb["disp_dip_max_snr"].fillna(0).values)
    real_snr = cb["real_dip_snr"].values
    is_void = cb["pl_name"].isin(void_set).values

    ax1.plot([0, 140], [0, 140], color="#94a3b8", ls="--", lw=1.1, label="Real = Control (1:1)")
    ax1.axhline(7.0, color="#dc2626", ls=":", lw=1.2, label="Pre-registered dip cut (SNR_red = 7.0)")
    ax1.scatter(ctrl_max[~is_void], real_snr[~is_void], c="#2563eb", s=45, alpha=0.85, zorder=4, label="Quiet cool giants (26/30)")
    ax1.scatter(ctrl_max[is_void], real_snr[is_void], c="#f97316", marker="D", s=55, zorder=5, label="Active / strong-TTV stars (4/30)")
    annot_pos = {
        "Kepler-9 b": (7.5, 22.0),
        "Kepler-539 b": (20.0, 56.0),
        "Kepler-468 b": (48.0, 5.2),
        "Kepler-9 c": (52.0, 16.0),
    }
    for nm, (tx, ty) in annot_pos.items():
        r = cb[cb["pl_name"] == nm].iloc[0]
        cx = max(r["inv_dip_snr"], r["disp_dip_max_snr"])
        ax1.annotate(nm, xy=(cx, r["real_dip_snr"]), xytext=(tx, ty),
                     fontsize=7.5, color="#9a3412", arrowprops=dict(arrowstyle="->", lw=0.8, color="#9a3412"))
    ax1.set_xscale("symlog", linthresh=5.0)
    ax1.set_yscale("symlog", linthresh=5.0)
    ax1.set_xlim(-0.3, 190)
    ax1.set_ylim(-0.3, 115)
    ax1.set_xlabel("Max empirical control SNR_red (6 displaced + inverted)")
    ax1.set_ylabel("Real Hill-sphere auxiliary dip SNR_red")
    ax1.set_title("A. Channel B: Real vs Empirical Controls (30 Cool Giants)", fontsize=10.5)
    ax1.legend(fontsize=7.3, loc="upper left")
    ax1.grid(alpha=0.22)

    # Panel B: Clean Per-Planet Physical Exomoon Limits (Radius Rm,50/Rm,95 and TTV Mass Mm,95)
    clean_r = cb[(~cb["pl_name"].isin(void_set)) & (cb["rm_50_re"].notna())].sort_values("rm_50_re")
    clean_m = cb[cb["mm_95_mearth"].notna()].sort_values("mm_95_mearth")

    y_pos = np.arange(len(clean_r))
    ax2.barh(y_pos, clean_r["rm_50_re"].values, height=0.55, color="#3b82f6", alpha=0.85, label="50% recovery limit $R_{m,50}$ ($R_\\oplus$)")
    has95 = clean_r["rm_95_re"].notna().values
    if np.any(has95):
        ax2.scatter(clean_r.loc[has95, "rm_95_re"].values, y_pos[has95], color="#dc2626", marker="s", s=55, zorder=6, label="95% CL limit $R_{m,95}$ ($R_\\oplus$)")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([f"{r.pl_name} (P={r.period_d:.0f}d)" for r in clean_r.itertuples()], fontsize=8)
    ax2.set_xlabel("Injected physical exomoon radius upper limit ($R_\\oplus$)")
    ax2.set_title("B. Clean Exterior-Wing Radius Limits (8 Valid Cool Giants)", fontsize=10.5)
    ax2.set_xlim(0, 6.3)
    ax2.invert_yaxis()
    # Add inset text box of 95% CL TTV Mass limits cleanly in open space x > 3.8
    mass_txt = "95% CL TTV Mass Limits\n(non-TTV cool giants):\n" + "\n".join(
        f"• {r.pl_name}: < {r.mm_95_mearth:.0f} M⊕" for r in clean_m.itertuples()
    )
    ax2.text(0.98, 0.04, mass_txt, transform=ax2.transAxes, ha="right", va="bottom",
             fontsize=7.2, bbox=dict(boxstyle="round,pad=0.38", facecolor="#f8fafc", edgecolor="#cbd5e1"))
    ax2.legend(fontsize=7.1, loc="upper right", bbox_to_anchor=(0.99, 0.99), frameon=True)
    ax2.grid(axis="x", alpha=0.25)

    sz = save_webp(fig, ASSETS_DIR / "cool_giants_exomoon_limits.webp")
    print(f"Saved cool_giants_exomoon_limits.webp ({sz/1024:.1f} KB)")


def sanitize_code_file(src: pathlib.Path, dst: pathlib.Path):
    """Copy a script or markdown file into STAGED_CODE removing any local user-directory paths."""
    txt = src.read_text(encoding="utf-8")
    # Build prefix dynamically via Path.home() so this script itself carries no literal local path prefix
    home_dir = str(pathlib.Path.home())
    root_dir = str(PROJECT_ROOT)
    txt = txt.replace(f'pathlib.Path("{root_dir}")', 'pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()')
    txt = txt.replace(root_dir + "/", "")
    txt = txt.replace(home_dir + "/", "./")
    dst.write_text(txt, encoding="utf-8")


def build_draft_package():
    cb = pd.read_csv(WORK_DIR / "channelB_results" / "channelB_summary.csv")
    ca = pd.read_csv(WORK_DIR / "channelA_results" / "channelA_summary.csv")
    mb = pd.read_csv(WORK_DIR / "channelA_results" / "channelA_multiband.csv")
    eph = json.loads((WORK_DIR / "vetting" / "koi217_ephemeris_17yr.json").read_text())
    pix = json.loads((WORK_DIR / "vetting" / "koi217_pixel_summary.json").read_text())
    vet = json.loads((WORK_DIR / "vetting" / "channelB_trigger_vetting.json").read_text())

    # Mark void radius limits cleanly in staged Channel B summary CSV
    void_set = {"Kepler-9 b", "Kepler-9 c", "Kepler-468 b", "Kepler-539 b"}
    cb_clean = cb.copy()
    cb_clean["rm_limit_status"] = np.where(
        cb_clean["pl_name"].isin(void_set), "VOID_BASELINE_ABOVE_CUT",
        np.where(cb_clean["rm_50_re"].notna(), "VALID", "NOT_RECOVERED_UP_TO_3.5RE"),
    )
    cb_clean.loc[cb_clean["pl_name"].isin(void_set), ["rm_50_re", "rm_95_re"]] = np.nan

    # Copy sanitized scripts & RULES.md into STAGED_CODE
    for fn in [
        "01_crossmatch_exoplanets.py",
        "02_build_exp_and_footprint.py",
        "03_roman_lightcurves.py",
        "04_roman_transit_moon_analysis.py",
        "05_kepler_cool_giants.py",
        "06_vetting_and_pixels.py",
        "06b_vet_channelB_triggers.py",
        "07_make_figures_and_draft.py",
    ]:
        sanitize_code_file(CODE_DIR / fn, STAGED_CODE / fn)
    sanitize_code_file(WORK_DIR / "RULES.md", STAGED_CODE / "RULES_2026-12-12.md")

    # Write compact tables into STAGED_CODE (keeping total file count low & each file << 500 KB)
    ca.to_csv(STAGED_CODE / "channelA_roman_summary.csv", index=False)
    mb.to_csv(STAGED_CODE / "channelA_koi217_multiband.csv", index=False)
    cb_clean.to_csv(STAGED_CODE / "channelB_cool_giants_summary.csv", index=False)
    shutil.copy2(WORK_DIR / "channelB_results" / "channelB_controls.csv", STAGED_CODE / "channelB_controls.csv")
    shutil.copy2(WORK_DIR / "channelB_results" / "channelB_injections.csv", STAGED_CODE / "channelB_injections.csv")

    bundle = {
        "koi217_17yr_ephemeris": eph,
        "koi217_l2_pixel_verification": pix,
        "channelB_trigger_vetting": vet,
    }
    (STAGED_CODE / "vetting_summary.json").write_text(json.dumps(bundle, indent=2), encoding="utf-8")

    # Write reproducible run_all.sh (in both code/ and staged code/)
    run_all = """#!/usr/bin/env sh
set -eu
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
PY="${PYTHON:-.venv/bin/python}"
BASE="${SCRIPT_DIR:-findings/code/roman-kepler-transit-recovery-exomoon-limits}"

"$PY" "$BASE/01_crossmatch_exoplanets.py"
"$PY" "$BASE/02_build_exp_and_footprint.py"
"$PY" "$BASE/03_roman_lightcurves.py"
"$PY" "$BASE/04_roman_transit_moon_analysis.py"
"$PY" "$BASE/05_kepler_cool_giants.py"
"$PY" "$BASE/06_vetting_and_pixels.py"
"$PY" "$BASE/06b_vet_channelB_triggers.py"
"$PY" "$BASE/07_make_figures_and_draft.py"
"""
    (STAGED_CODE / "run_all.sh").write_text(run_all, encoding="utf-8")
    (CODE_DIR / "run_all.sh").write_text(run_all.replace("findings/code/roman-kepler-transit-recovery-exomoon-limits", "agy/exomoons_roman/code"), encoding="utf-8")

    # Prepare viewer_data scatter points: real KOI-217 b Roman F213 in-transit + 1007 OOT control depths!
    # Plot: filter wavelength (um) vs measured 1007-vs-1043 depth (ppm) with error bars
    wl_map = {"f106": 1.06, "f129": 1.29, "f158": 1.58, "f184": 1.84, "f213": 2.13}
    in_pts = []
    oot_pts = []
    for r in mb.itertuples():
        wl = wl_map.get(r.filt)
        if wl is None:
            continue
        pt = [wl, round(float(r.depth_ppm), 1), round(float(r.depth_err_ppm), 1)]
        if r.mode == "IN_TRANSIT":
            in_pts.append(pt)
        else:
            oot_pts.append(pt)
    # Add Kepler optical reference point at 0.60 um
    kep_pt = [[0.60, round(float(eph["kepler_median_depth_ppm"]), 1), 120.0]]
    pix_pt = [[2.13, round(float(pix["pix_diff_depth_ppm"]), 1), 1800.0]]

    # Build identifiers list (Channel A + key Channel B targets, zero overlap with PR 509!)
    ids_list = [
        "KOI-217 b",
        "Kepler-71 b",
        "KIC 9595827",
        "TOI-4426.01",
        "Gaia DR4 2080095684150253952",
        "Roman program 1007",
        "Roman program 1043",
        "Roman program 1087",
        "Kepler-1321 c",
        "Kepler-1321 d",
        "Kepler-1068 b",
        "Kepler-31 c",
        "Kepler-108 c",
        "Kepler-858 b",
        "Kepler-951 b",
        "Kepler-1656 b",
        "Kepler-396 c",
        "Kepler-953 b",
        "Kepler-279 c",
        "Kepler-489 b",
        "KOI-94 d",
        "KOI-12 b",
    ]

    # Build the Skydex Markdown entry!
    # Check short_description length strictly <= 120 chars!
    short_desc = "Roman F213 (2.13 um) recovery of KOI-217 b transit (1.91%) and controlled exomoon limits across 30 cool giants"
    assert len(short_desc) <= 120, f"short_description too long: {len(short_desc)}"

    md = f"""---
id: {ENTRY_ID}
name: Roman 2.13 um transit recovery of KOI-217 b and exomoon search across 41 Kepler-field planets
batch_count: 41
short_description: "{short_desc}"
claim: >-
  Cross-matching 50 Roman Space Telescope commissioning programs against 4,830 confirmed transiting planets,
  4,725 Kepler KOIs, 6,259 TESS TOIs, and 1,007 Gaia DR4 transit candidates places 2,735 confirmed planets inside
  Roman footprints and 11 unique transiting systems strictly on active WFI detectors during predicted transit or
  Hill-sphere windows in programs 1007, 1043, 1054, and 1042. Using same-filter unsaturated differential photometry
  (aper08_flux), we blindly recover the 2.13 um (F213) transit of hot Jupiter KOI-217 b (Kepler-71 b) across three
  independent WFI detectors (wfi01, wfi04, wfi07; n=12 in-transit vs 80 out-of-transit exposures) at a depth of
  19,058 +/- 1,396 ppm (13.7 sigma white, 6.3 sigma red-noise-corrected; independent L2 pixel-level forced-aperture
  depth 18,079 ppm, centroid shift 0.0156 px = 1.7 mas), matching its Kepler optical depth (19,224 ppm) across a
  17.5-year (1,637-orbit) baseline while out-of-transit 1007 filters (-392 to -832 ppm) and five same-detector
  control stars (max 0.8 sigma) remain null. No exomoon transit dip or TTV+TDV quadrature candidate survives
  empirical controls in either the Roman NIR channel or a complementary 4-year Kepler photodynamical search of
  30 long-period Hill-sphere-stable cool giants (P = 15 to 350 d, Rp >= 4 R_earth; zero overlap with Skydex
  tess-exomoon-trojan-limits), yielding clean physical exomoon radius limits of 2.0 to 3.5 R_earth (50% recovery;
  Kepler-858 b < 3.0 R_earth at 95% CL) and 95% CL TTV mass limits down to 1.0 M_earth (Kepler-951 b).
claim_type: measurement
status: candidate
kind: exoplanet-transit-and-exomoon-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: findings/assets/{ENTRY_ID}/koi217_roman_f213_transit.webp
  cutout_label: "KOI-217 b Roman F213 (2.13 um) transit recovery, OOT controls, and L2 wfi07 pixel cutouts"
  fov_arcsec: 4.5
  survey: Roman WFI F213
  blink_surveys: []
  scale_label: "2.3 arcsec per stamp"
  figure: findings/assets/{ENTRY_ID}/cool_giants_exomoon_limits.webp
  figure_caption: "Channel B 30 Kepler cool giants inside Roman footprints: real vs empirical control Hill-sphere dip S/N and per-planet physical exomoon radius/mass limits"
coords:
  ra_deg: 294.865467
  dec_deg: 46.285813
  epoch_mjd: 61358.5671
identifiers:
{chr(10).join(f"- {x}" for x in ids_list)}
summary_rows:
- label: Roman footprint match
  value: 2,735 confirmed planets
  dim: 50 commissioning programs; 11 unique systems strictly on active WFI detectors in transit/Hill windows (1007/1043/1054/1042)
- label: KOI-217 b F213 transit
  value: "19,058 +/- 1,396 ppm"
  dim: "13.7 sigma white (6.3 sigma red-noise); 3 detectors (wfi01, wfi04, wfi07); L2 pixel forced phot 18,079 ppm; shift 1.7 mas"
- label: KOI-217 b controls
  value: "OOT -392 / -832 ppm"
  dim: "1007 F184 (-0.24 sigma) and F158 (-0.35 sigma) vs 1043; 5 same-detector control stars max 0.8 sigma; Gaia DR4 RUWE 1.0047"
- label: 17.5-yr ephemeris
  value: "1,637 orbits (2009-2026)"
  dim: "326 Kepler transits (P=3.9050859 d, depth 19,224 ppm); Roman F213 sits +37.5 min from Kepler linear Tc, inside flat core"
- label: Channel B cool giants
  value: 30 planets, 1,247 transits
  dim: "P=15-190 d, Rp=4.1-13.8 R_earth in Roman Kepler footprint; 0 overlap with tess-exomoon-trojan-limits"
- label: Exomoon triggers vetted
  value: "0 surviving candidates"
  dim: "1 dip trigger (Kepler-9 b: +/-16.2 hr resonant TTV); 3 quadrature triggers fail common-period FAP < 0.01"
- label: Exomoon radius limits
  value: "2.0 to 3.5 R_earth (50%)"
  dim: "8 valid cool giants (Kepler-858 b: 2.0 R_earth 50%, 3.0 R_earth 95% CL); 4 active/TTV planets marked void"
- label: Exomoon mass limits
  value: "1.0 to 30 M_earth (95% CL)"
  dim: "5 non-TTV cool giants via sinusoidal TTV injections at 0.4895 R_H (Kepler-951 b < 1.0 M_earth)"
viewer_data:
  export_pill: "KOI-217 b Roman F213 transit (1.91%) + 30 cool-giant exomoon limits"
  plot:
    mode: scatter
    x_label: "Filter effective wavelength (microns)"
    y_label: "Measured transit or 1007-vs-1043 depth (ppm)"
    y_ref: 0
    legend_pos: bottom-left
    series:
    - label: "Roman 1007 F213 IN-TRANSIT (L4 aper08, n=12, 3 dets)"
      color: "#dc2626"
      style: points
      points: {json.dumps(in_pts)}
    - label: "Roman 1007 F213 IN-TRANSIT (L2 pixel r=6px, wfi07)"
      color: "#ea580c"
      style: points
      points: {json.dumps(pix_pt)}
    - label: "Roman 1007 OUT-OF-TRANSIT controls (F106-F184 vs 1043)"
      color: "#2563eb"
      style: points
      points: {json.dumps(oot_pts)}
    - label: "Kepler Q1-Q17 optical reference (n=326 transits)"
      color: "#16a34a"
      style: points
      points: {json.dumps(kep_pt)}
reproduce:
  command: "sh findings/code/{ENTRY_ID}/run_all.sh"
  files:
  - path: findings/code/{ENTRY_ID}/RULES_2026-12-12.md
    label: Pre-registered search cuts, controls, thresholds, and dated Amendment 1
  - path: findings/code/{ENTRY_ID}/01_crossmatch_exoplanets.py
    label: Cross-match of 50 Roman commissioning programs against NEA, KOI, TOI, and Gaia DR4
  - path: findings/code/{ENTRY_ID}/02_build_exp_and_footprint.py
    label: Exact 18-detector WFI sky-polygon containment and transit/Hill-sphere mapping
  - path: findings/code/{ENTRY_ID}/03_roman_lightcurves.py
    label: Streaming Roman L4 catalog differential light-curve and comparison-star extractor
  - path: findings/code/{ENTRY_ID}/04_roman_transit_moon_analysis.py
    label: Channel A same-filter transit recovery, multi-band controls, Hill-sphere dip search, and injections
  - path: findings/code/{ENTRY_ID}/05_kepler_cool_giants.py
    label: Channel B 30-planet Kepler cool-giant TTV/TDV, OSE, dip search, controls, and injections
  - path: findings/code/{ENTRY_ID}/06_vetting_and_pixels.py
    label: KOI-217 b 17.5-yr ephemeris fit, L2 pixel forced photometry, persistence check, Gaia DR4, and crossval
  - path: findings/code/{ENTRY_ID}/06b_vet_channelB_triggers.py
    label: Forensic vetting of all four Channel B triggers and Hill-sphere geometry audit
  - path: findings/code/{ENTRY_ID}/07_make_figures_and_draft.py
    label: Publication figures and draft assembly
  - path: findings/code/{ENTRY_ID}/run_all.sh
    label: End-to-end reproduction script
  - path: findings/code/{ENTRY_ID}/channelA_roman_summary.csv
    label: Channel A per-planet Roman NIR transit recovery, controls, and Hill-sphere dip results
  - path: findings/code/{ENTRY_ID}/channelA_koi217_multiband.csv
    label: KOI-217 b 1007-vs-1043 in-transit F213 vs out-of-transit F106-F184 control depths
  - path: findings/code/{ENTRY_ID}/channelB_cool_giants_summary.csv
    label: Channel B per-planet TTV/TDV, dip/OSE, control, and physical exomoon radius/mass limits
  - path: findings/code/{ENTRY_ID}/channelB_controls.csv
    label: All displaced-phase control evaluations across the 30 Channel B cool giants
  - path: findings/code/{ENTRY_ID}/channelB_injections.csv
    label: Synthetic physical exomoon injection-recovery grid (0.5 to 3.5 R_earth)
  - path: findings/code/{ENTRY_ID}/vetting_summary.json
    label: KOI-217 b 17.5-yr ephemeris, L2 pixel forced photometry, and Channel B trigger vetting JSON
  - path: findings/assets/{ENTRY_ID}/koi217_17yr_ephemeris.webp
    label: KOI-217 b 17.5-year Kepler to TESS to Roman O-C timing figure
  repo: null
  data_inputs: >-
    Roman Space Telescope public commissioning L4 per-exposure catalogs (_cat.parquet), L2 WCS headers (_wcs.asdf),
    and four L2 calibrated frames (_cal.asdf, deleted after stamp extraction) from stpubdata.s3.amazonaws.com
    (programs 1007, 1043, 1054, 1042, 1087); NASA Exoplanet Archive pscomppars, cumulative KOI, and TESS TOI tables
    via TAP; ESA Gaia DR4 vari_planetary_transit, gaia_exoplanet_candidates, and gaia_source via TAP; Kepler DR25
    Q1-Q17 PDCSAP long-cadence light curves from MAST (all retrieved 2026-12-12).
credit:
  observed_by: >-
    NASA Nancy Grace Roman Space Telescope commissioning observations (programs 1007, 1043, 1054, 1042, 1087;
    public STScI archive); NASA Kepler mission DR25 PDCSAP light curves (MAST); NASA Exoplanet Archive
    (Caltech/IPAC); ESA Gaia DR4.
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
data:
  survey: "Roman WFI commissioning (F062-F213) + Kepler DR25 Q1-Q17 (1800s cadence)"
  release: "Roman public commissioning release & Kepler DR25 as served on 2026-12-12"
  usage_rules: "Public NASA/ESA mission data; cite Roman/STScI, Kepler/MAST, NASA Exoplanet Archive, and Gaia DR4."
known_check:
  date: "2026-12-12"
  sources:
  - "Isolated refreshed Skydex live index (skydex_agy.py): 30 arcsec cone search around KOI-217 b and all Channel B triggers; zero overlap with tess-exomoon-trojan-limits (PR 509) verified across all 41 planets"
  - "ESA Gaia DR4 TAP (gaiadr4.gaia_source, vari_planetary_transit, gaia_exoplanet_candidates)"
  - "Multi-archive cross-validation via crossval_registry.py (20 dedicated public connectors including Fink TNS mirror, DESI DR1, SDSS DR18, VizieR VSX/radio/QSO, Spitzer SEIP, GraceDB)"
  result: >-
    KOI-217 b (Kepler-71 b / TOI-4426.01, Howell et al. 2010) is a known confirmed hot Jupiter; no prior Roman
    Space Telescope 2.13 um transit photometry or 2026 timing epoch exists in Skydex (0 matches within 30 arcsec).
    None of the 41 Channel A+B planets appears in Skydex tess-exomoon-trojan-limits. Kepler-9 b appears in the
    target table of clarke-exobelt-opacity-limits-kepler-tess (unrelated technosignature search). Not checked:
    IRSA NEOWISE single-exposure TAP and MAST GALEX CAOM timed out during cross-validation on 2026-12-12.
reported_to: not yet
---

## Evidence
This entry presents two complementary, pre-registered analyses (`RULES_2026-12-12.md`, frozen 2026-12-12 prior to opening light curves): (A) a blind Roman Space Telescope WFI NIR transit recovery, 17.5-year ephemeris check, and Hill-sphere auxiliary exomoon dip search across known transiting exoplanets falling on active Roman commissioning detectors; and (B) a rigorously controlled 4-year Kepler photodynamical exomoon and TTV/TDV search across 30 long-period Hill-sphere-stable cool giants (P = 15 to 190 d, Rp >= 4 R_earth) inside Roman's Kepler commissioning footprint (`1007`, `1043`, `1087`), strictly non-overlapping with `tess-exomoon-trojan-limits`.

- **Footprint census & exact 18-detector containment.** Cross-matching all 9,151 exposure records across 50 active Roman commissioning programs against NASA Exoplanet Archive `pscomppars` (4,830 transiting planets), Kepler KOIs (4,725), TESS TOIs (6,259), and Gaia DR4 `vari_planetary_transit` (1,007) yields 2,735 confirmed planets inside Roman footprints. Exact 18-detector `wcsinfo.s_region` sky-polygon mapping across the multi-epoch programs (`1007`, `1043`, `1054`, `1055`, `1042`, `1084`) places 11 unique physical transiting systems strictly on active WFI detectors during predicted transit or Hill-sphere windows (6,055 unique L4 `_cat.parquet` catalogs streamed with 35 isolated comparison/control stars per target).
- **Roman WFI saturation lesson (Amendment 1, 2026-12-12).** In 66.4 s exposures (`1007`, `1043`), stars of AB <= 16.0 saturate their PSF core in the ultra-wide `F146` band (and blue bands `F062` to `F106`), causing `aper04_flux` dropouts whenever saturated pixels are masked. Calibrating within each unsaturated filter independently (`aper08_flux`, cross-checked with `psf_flux`) against same-filter nearby comparison stars restores 0.52% per-exposure precision in `F213`/`F184` and preserves true inter-program (`1007` vs `1043`) transit depths.
- **Channel A positive-control recovery: KOI-217 b (`Kepler-71 b` / `TOI-4426.01`) in Roman `F213` (2.13 um).** Program `1007` observed KOI-217 across three independent WFI detectors (`wfi07`, `wfi04`, `wfi01`; 4 exposures each, n=12, MJD 61358.5594 to 61358.5749 BJD_TDB) squarely inside the flat-bottomed core of its 2.86 hr transit, while program `1043` provides n=80 out-of-transit `F213` exposures (OOT MAD = 5,214 ppm).
  - **L4 differential transit depth:** `19,058 +/- 1,396 ppm` (`1.906 +/- 0.140%`, white S/N = `13.66 sigma`, Pont et al. 2006 red-noise-corrected `6.3 sigma` with beta_red = 2.16), independently confirmed on all three detectors (`wfi07`: `+24,641 ppm`, `wfi04`: `+16,667 ppm`, `wfi01`: `+16,073 ppm`), and confirmed in `psf_flux` (`+15,142 ppm` on `wfi07`).
  - **Out-of-transit & quiet-star controls:** In the exact same `1007`-vs-`1043` three-detector sequence 3 to 9 hours after transit, the out-of-transit filters show zero offset: `F184` (`-392 +/- 1,618 ppm`, `-0.24 sigma`), `F158` (`-832 +/- 2,380 ppm`, `-0.35 sigma`), `F129` (`-10,568 +/- 6,150 ppm`, `-1.72 sigma`), and `F106` (`-3,229 +/- 8,727 ppm`, `-0.37 sigma`). Five independent quiet comparison stars on the exact same `1007 F213` exposures and detectors show a maximum transit S/N of `0.8 sigma`.
  - **Independent L2 pixel-level verification & persistence check:** Direct forced circular aperture photometry (r = 6 px = 0.66 arcsec, sky annulus 12 to 18 px) on calibrated L2 `_cal.asdf` frames (`wfi07`, `1007` in-transit vs `1043` OOT, deleted immediately after stamp extraction) independently recovers a differential transit depth of **`18,079 ppm` (`1.808%`)** with a relative centroid shift of **`0.0156 px` (`1.7 mas`)**. Gaia DR4 confirms an isolated single host (`source_id = 2080095684150253952`, G = 15.104, `RUWE = 1.0047`, nearest neighbor 3.90 arcsec away and 5.15 mag fainter). Running `latent_check_agy.py` across all 12 in-transit exposures passes cleanly on every visit's first exposure (no predecessor brighter than AB 24.23 within 8 px); the 3 flagged `_0004` exposures simply see KOI-217 itself (`AB = 15.34`) at the same sub-pixel-dithered position 4.1 min earlier in `_0001`, ruling out foreign persistence.
  - **17.5-year Kepler to TESS to Roman ephemeris (`koi217_17yr_ephemeris.webp`):** Fitting 326 archival Kepler Q1-Q17 transits (`KIC 9595827`) yields P = 3.90508589 +/- 0.00000030 d, T0 = 54965.91549 +/- 0.00006 (BJD_TDB - 2400000.5), median optical depth `19,224 ppm`, and quiet TTV RMS `4.71 min`. Propagated N = 1,637 orbits (17.5 yr) to 2026-11-14, the predicted mid-transit is MJD `61358.54109 +/- 0.00050` (+/- 0.72 min); Roman's `F213` window sits at `+26.3 to +48.7 min` (`+37.5 min` mid), squarely inside the flat-bottomed transit core (+/- 61 min), matching the full optical depth (`1.906%` vs `1.922%`).
  - **Other Channel A systems & Roman Hill-sphere dip search:** Shallower on-detector systems (`Kepler-1321 c`, `1321 d`, `1859 b`, `1873 b`) are consistent with both zero and their 146 to 1,839 ppm depths within the 4,900 to 6,700 ppm L4 commissioning noise floor. No Channel A planet shows a Hill-sphere auxiliary dip above controls (real S/N `0.0 to 2.0` vs inverted `0.0 to 1.6` and displaced `0.7 to 3.5`).
- **Channel B — 30 long-period Kepler cool giants inside Roman's footprint (`1,247` transits).** All 30 planets pass P in [15, 350] d, Rp >= 4 R_earth, Kp <= 15.5, a_max/Rp >= 5, and zero overlap with `tess-exomoon-trojan-limits`, with sibling KOIs masked prior to flank detrending.
  - **Real vs empirical controls (6 displaced phases + inverted flux per planet):** Only 1 of 30 exceeds the pre-registered Hill-sphere dip cut (`SNR_red >= 7.0` and `> max(controls)`): **`Kepler-9 b`** (`SNR_red = 22.4` vs controls `3.5`). Forensic vetting confirms that the known 2:1 resonant TTVs of Kepler-9 b/c (Holman et al. 2010) shift Kepler-9 b's own `0.67%` transit by up to `+/- 16.23 hr` (51 of 60 epochs beyond our `+/- 4.3 hr` single-transit scan box), displacing the planet's own transit into the Hill-sphere wing. Three other planets with `SNR_red >= 7.0` (`Kepler-539 b`: `63.9`, `Kepler-468 b`: `9.4`, `Kepler-9 c`: `13.2`) are all exceeded by their own controls (`134.7`, `30.4`, `36.9`; active spotted stars or resonant TTVs). Zero of 30 survive the stacked orbital-sampling test (`OSE >= 25` exceeding controls and surviving odd/even split).
  - **TTV + TDV quadrature vetting:** Three planets (`Kepler-858 b`, `Kepler-562 b`, `Kepler-11 e`) formally showed a 60 to 120 deg phase lag between TTV and TDV, but forensic Lomb-Scargle testing rejects all three under the pre-registered common-period `FAP < 0.01` rule: `Kepler-858 b` (`FAP_TTV = 0.221`, `FAP_TDV@TTV = 0.062`), `Kepler-562 b` (`FAP_TTV = 0.804`, `FAP_TDV@TTV = 1.000`), and `Kepler-11 e` (known 6-planet packed system, `FAP_TDV@TTV = 1.000`).

## Measured
- **KOI-217 b Roman `F213` (2.13 um) transit depth:** `19,058 +/- 1,396 ppm` (L4 `aper08_flux` white error; `+/- 3,012 ppm` red-noise scaled; n=12 in-transit across `wfi01, wfi04, wfi07`, n=80 OOT in `1043`); independent L2 pixel forced-aperture (r=6 px, `wfi07`) depth `18,079 ppm`; pixel centroid shift `0.0156 px` (`1.7 mas`).
- **KOI-217 b 1007 OOT control filters (`channelA_koi217_multiband.csv`):** `F184` `-392 +/- 1,618 ppm`, `F158` `-832 +/- 2,380 ppm`, `F129` `-10,568 +/- 6,150 ppm`, `F106` `-3,229 +/- 8,727 ppm`.
- **KOI-217 b Kepler Q1-Q17 baseline (n=326 transits):** P = 3.90508589 +/- 0.00000030 d, T0 = 54965.91549 +/- 0.00006 (MJD_BJD), depth `19,224 ppm`, TTV RMS `4.71 min`.
- **Channel B clean exomoon radius limits (`channelB_cool_giants_summary.csv`, raw pre-detrended physical moon injections):** Among 8 valid planets where the stable prograde Hill sphere extends into the exterior search wing and baseline controls stay below cut, 50% recovery limits are: `Kepler-858 b` `2.0 R_earth` (`3.0 R_earth` at 95% CL), `Kepler-1656 b` `2.5 R_earth`, `Kepler-953 b` `2.5 R_earth`, `Kepler-396 c` `3.0 R_earth`, `Kepler-951 b` `3.0 R_earth`, `Kepler-31 c` `3.5 R_earth`, `Kepler-108 c` `3.5 R_earth`, and `Kepler-279 c` `3.5 R_earth`. Limits are voided for the 4 active/strong-TTV planets whose uninjected baseline exceeds `SNR_red = 7.0` (`Kepler-9 b`, `Kepler-9 c`, `Kepler-468 b`, `Kepler-539 b`).
- **Channel B 95% CL TTV exomoon mass limits (5 non-TTV cool giants at a_m = 0.4895 R_H):** `Kepler-951 b` `< 1.0 M_earth`, `Kepler-489 b` `< 10 M_earth`, `KOI-94 d` `< 20 M_earth`, `Kepler-468 b` `< 20 M_earth`, `KOI-12 b` `< 30 M_earth`.

## Inferred
- **Achromatic optical-to-K-band transit depth of KOI-217 b:** The agreement between Kepler optical (`1.922%`) and Roman `2.13 um` (`1.906 +/- 0.140%` L4; `1.808%` L2 pixel) depths is consistent with an opaque planetary disk and rules out a strongly chromatic diluted eclipsing binary.
- **17.5-year orbital decay bound for KOI-217 b:** Observing full transit depth at `+26 to +49 min` after Kepler's linear mid-transit prediction over N = 1,637 orbits constrains early arrival to `< 45 min` (`|dP/dt| <= 2.5e-8` for rapid inspiral, ruling out extreme tidal dissipation Q_star' <= 1e4).
- **Geometric exterior-wing observability:** For 23 of the 30 cool giants with P ~ 15 to 50 d, the stable prograde Hill radius (0.4895 R_H) produces transit-time offsets t_Hill <= 0.5 T14 + 0.5 hr, so exterior-wing dip searches do not recover moons up to `3.5 R_earth` (moons mostly transit simultaneously with the planet); mass bounds from TTVs remain valid whenever planetary TTVs are absent.

## Confidence
High for the Roman `F213` transit recovery of KOI-217 b (independently confirmed across three WFI detectors, in L4 `aper08_flux`, L4 `psf_flux`, and L2 pixel forced photometry, with null OOT filter controls, null quiet-star controls, `1.7 mas` centroid stability, clean persistence check, and Gaia DR4 `RUWE = 1.0047`). High for the Channel B null exomoon result and rejection of all four triggers on explicit quantitative criteria.

## Left out
- Circumbinary planet `Kepler-35 b` (excluded from Channel B single-star transit fitting due to stellar binary eclipses).
- Three bright (Kp ~ 12.7) KOIs in Channel A (`K04273.01`, `K02272.01`, `K04421.01`) that saturate in 66.4 s Roman commissioning exposures, plus `Gaia DR4 VPT 1440768705252264448` (only 9 clean exposures in program `1042`).
- `OGLE-TR-10 b` in Bulge program `1054` (crowded field match at `1.2 arcsec` had zero unsaturated in-transit exposures).
- Photodynamical simultaneous planet+moon transit modeling inside the planetary transit core (for planets with t_Hill <= 0.5 T14) was not performed.

## Open questions
- Dedicated Roman staring observations covering full ingress and egress of KOI-217 b in `F213` or `F184` would tighten the 2026 mid-transit timing error from the current flat-bottomed window constraint (+/- 45 min) to `< 1 min` and measure its multi-band transmission spectrum directly.
- Cross-validation queries to IRSA NEOWISE single-exposure TAP and MAST GALEX CAOM timed out on 2026-12-12 and are recorded as not checked.

## Reproduce
Run `sh findings/code/{ENTRY_ID}/run_all.sh` with Python 3.12 (`numpy`, `scipy`, `pandas`, `astropy`, `asdf`, `pyarrow`, `matplotlib`, `pillow`, `requests`) using single-threaded BLAS/OpenMP variables (`OMP_NUM_THREADS=1`). All Roman, Kepler, NEA, and Gaia DR4 inputs are public.

## Corrections
- 2026-12-12 (Amendment 1 in `RULES_2026-12-12.md`): Initial Channel A run normalized comparison stars across all eight filters against `F146` (which saturates at AB <= 16) and normalized per `(prog, det, filt)`, erasing transits filling a `1007` filter block. Switching to same-filter unsaturated `aper08_flux` calibration restored `0.52%` precision and recovered KOI-217 b's `F213` transit at `13.7 sigma` white (`6.3 sigma` red-noise).
- 2026-12-12: Initial Kepler KIC lookup for KOI-217 b tested the wrong KIC ID before verifying `KIC 9595827` from `nea_kepler_koi.csv`; corrected immediately and verified `19,224 ppm` optical depth across 326 Kepler transits.
"""
    (DRAFT_DIR / f"{ENTRY_ID}.md").write_text(md, encoding="utf-8")
    print(f"Wrote Skydex draft -> {DRAFT_DIR / (ENTRY_ID + '.md')}")


def main():
    make_figure_1_koi217()
    make_figure_2_ephemeris()
    make_figure_3_channelB()
    build_draft_package()


if __name__ == "__main__":
    main()
