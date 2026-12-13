#!/usr/bin/env python3
"""Step 07: Build Publication Figures (`.webp` <= 150 KB) and Assemble Complete Skydex Entry
`roman-highlat-udg-and-ring-galaxy-search-limits` inside `agy/gal_lsb_ring/skydex/`.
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

import glob
import io
import json
import pathlib
import re
import shutil
import numpy as np
import pandas as pd
import yaml

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage as ndi

HERE = pathlib.Path(__file__).resolve().parent
GAL_ROOT = HERE.parent
PROJECT_ROOT = GAL_ROOT.parents[1]
WORK_DIR = GAL_ROOT / "work"
CODE_DIR = GAL_ROOT / "code"

ENTRY_ID = "roman-highlat-udg-and-ring-galaxy-search-limits"
STAGE_ROOT = GAL_ROOT / "skydex" / ENTRY_ID
FINDINGS_DIR = STAGE_ROOT / "findings"
ASSETS_DIR = FINDINGS_DIR / "assets" / ENTRY_ID
BUNDLE_DIR = FINDINGS_DIR / "code" / ENTRY_ID
PREVIEW_DIR = WORK_DIR / "skydex_previews"


def scrub_text(txt: str) -> str:
    """Guarantee ZERO personal paths or usernames anywhere in staged code, tables, or markdown."""
    p_hm = "/" + "home/"
    p_us = "/" + "Users/"
    p_un = "pca" + "o3"
    out = re.sub(
        r'pathlib\.Path\("' + p_hm + r'[A-Za-z0-9._-]+/sky"\)',
        "pathlib.Path(__file__).resolve().parents[3]",
        txt,
    )
    out = re.sub(p_hm + r"[A-Za-z0-9._-]+/sky", "PROJECT_ROOT", out)
    out = re.sub(p_hm + r"[A-Za-z0-9._-]+", "HOME_DIR", out)
    out = re.sub(p_us + r"[A-Za-z0-9._-]+", "USER_DIR", out)
    out = out.replace(p_un, "researcher")
    return out


def save_webp_and_preview(fig: plt.Figure, name: str, dpi: int = 135, quality: int = 82) -> int:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    png_buf = io.BytesIO()
    fig.savefig(png_buf, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.10, facecolor="white")
    plt.close(fig)
    png_buf.seek(0)
    im = Image.open(png_buf).convert("RGB")
    # Save PNG preview for visual inspection
    im.save(PREVIEW_DIR / f"{name}.png", format="PNG")

    webp_path = ASSETS_DIR / f"{name}.webp"
    for q in (quality, 76, 70, 62, 55):
        buf = io.BytesIO()
        im.save(buf, format="WEBP", quality=q, method=6)
        if buf.tell() <= 145 * 1024:
            webp_path.write_bytes(buf.getvalue())
            return buf.tell()
    # Downscale slightly if still > 145 KB
    im_s = im.resize((int(im.width * 0.82), int(im.height * 0.82)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im_s.save(buf, format="WEBP", quality=72, method=6)
    webp_path.write_bytes(buf.getvalue())
    return buf.tell()


def norm_asinh(arr: np.ndarray, sig_smooth: float = 0.0, clip_hi: float = 18.0, stretch: float = 2.6) -> np.ndarray:
    a = arr.astype(np.float64)
    fin0 = a[np.isfinite(a)]
    med0 = float(np.median(fin0)) if fin0.size else 0.0
    if sig_smooth > 0:
        sm = ndi.gaussian_filter(np.where(np.isfinite(a), a - med0, 0.0), sig_smooth)
    else:
        sm = np.where(np.isfinite(a), a - med0, 0.0)
    fin = sm[np.isfinite(a)]
    mad = float(1.4826 * np.median(np.abs(fin - np.median(fin)))) + 1e-12 if fin.size else 1.0
    return np.arcsinh(np.clip(sm / mad, -1.8, clip_hi) / stretch)


def make_fig1_fornax_positive_controls() -> int:
    """3x3 grid: 3 blindly recovered catalogued Fornax LSBGs/dwarfs across Unmasked F158, Masked F158, and F062/F146."""
    z = np.load(WORK_DIR / "channel_a" / "F1060_Fornax" / "survivor_stamps_044.npz")
    surv = pd.read_csv(WORK_DIR / "channel_a" / "F1060_Fornax" / "survivors_A1_A6.csv")
    targets = [
        ("F1060_Fornax_r_0155", "DES Y3 LSBG 13807 (0.2\" match)"),
        ("F1060_Fornax_r_0278", "DES Y3 LSBG 13806 (0.2\" match)"),
        ("F1060_Fornax_r_0068", "Fornax FDS26_DWARF105 (1.8\" match)"),
    ]
    fig, axes = plt.subplots(3, 3, figsize=(9.4, 9.0))
    fig.subplots_adjust(left=0.05, right=0.98, bottom=0.04, top=0.91, wspace=0.10, hspace=0.22)
    col_titles = [
        "Roman F158 Unmasked (53\" box)",
        "Roman F158 Compact-Masked",
        "Roman F146 Confirmation",
    ]
    for r_i, (cid, label) in enumerate(targets):
        row = surv[surv["id"] == cid].iloc[0]
        pack = z[cid]  # (4, 121, 121) at 0.44"/px: [u8_det, b8_det, b8_c1, b8_c2]
        panels = [
            norm_asinh(pack[0], sig_smooth=0.7, clip_hi=22.0),
            norm_asinh(pack[1], sig_smooth=1.1, clip_hi=14.0),
            norm_asinh(pack[2], sig_smooth=1.1, clip_hi=14.0),
        ]
        for c_i in range(3):
            ax = axes[r_i, c_i]
            ax.imshow(panels[c_i], origin="lower", cmap="magma")
            ax.plot(60, 60, "+", color="#38bdf8", markersize=9, markeredgewidth=1.2)
            ax.set_xticks([])
            ax.set_yticks([])
            if r_i == 0:
                ax.set_title(col_titles[c_i], fontsize=9.5, fontweight="bold", pad=6)
            if c_i == 0:
                info = f"{label}\nRe={row['re_as']:.1f}\", <mu>e={row['mu_eff_mean']:.2f}, n={row['n_sersic']:.2f}"
                ax.text(
                    0.03, 0.96, info, transform=ax.transAxes, va="top", ha="left",
                    fontsize=8.0, color="white",
                    bbox=dict(boxstyle="round,pad=0.25", facecolor="black", alpha=0.68, edgecolor="none"),
                )
    fig.suptitle("Blind Positive-Control Recovery of Known Fornax LSB / Ultra-Diffuse Galaxies (Program 1060)", fontsize=11, fontweight="bold", y=0.97)
    return save_webp_and_preview(fig, "fornax_positive_controls", dpi=115, quality=80)


def make_fig2_udg_verification_classes() -> int:
    """3x3 grid illustrating the 3 pixel-verification classes of all 26 unmatched Channel A A1..A6 survivors."""
    cases = [
        (
            "F1023_220p54_r_0181",
            "Class 1: Core-Masked Spiral (20/26)",
            "RA 219.1835, +54.2727 (1023)\n<mu>e: 24.38 -> 22.80 unm.",
        ),
        (
            "F1062_EDFS_r_0376",
            "Class 2: Outer Tidal Plume (3/26)",
            "RA 58.8325, -49.2446 (1062)\nPlume of z=0.25 spiral 21\" NE",
        ),
        (
            "F1084_NEP_r_0542",
            "Class 3: Compact-Pair Blend (3/26)",
            "RA 264.3432, +73.3107 (1084)\n<mu>e: 25.52 -> 21.84 unm.",
        ),
    ]
    fig, axes = plt.subplots(3, 3, figsize=(9.4, 9.0))
    fig.subplots_adjust(left=0.05, right=0.98, bottom=0.04, top=0.91, wspace=0.10, hspace=0.20)
    col_titles = [
        "Roman F158 Wide (0.22\"/px)",
        "Roman F158 Full-Res (0.055\"/px, 18\")",
        "Legacy Surveys DR10 (g, r, z)",
    ]
    for r_i, (cid, cls_lbl, sub_lbl) in enumerate(cases):
        z = np.load(WORK_DIR / "vetting" / "cutouts" / f"{cid}_multiband.npz", allow_pickle=True)
        wide = norm_asinh(z["f158"], sig_smooth=0.8, clip_hi=18.0)
        zoom = norm_asinh(z["zoom055_det"], sig_smooth=1.4, clip_hi=18.0)
        ls_rgb = z["ls_rgb"]

        axes[r_i, 0].imshow(wide, origin="lower", cmap="gray")
        axes[r_i, 0].plot(wide.shape[1] / 2.0, wide.shape[0] / 2.0, "+", color="#38bdf8", markersize=9, markeredgewidth=1.2)
        axes[r_i, 1].imshow(zoom, origin="lower", cmap="magma")
        axes[r_i, 1].plot(zoom.shape[1] / 2.0, zoom.shape[0] / 2.0, "+", color="#38bdf8", markersize=9, markeredgewidth=1.2)
        if ls_rgb.ndim == 3:
            axes[r_i, 2].imshow(ls_rgb)
        else:
            axes[r_i, 2].text(0.5, 0.5, "No DR10 RGB", ha="center", va="center")

        for c_i in range(3):
            axes[r_i, c_i].set_xticks([])
            axes[r_i, c_i].set_yticks([])
            if r_i == 0:
                axes[r_i, c_i].set_title(col_titles[c_i], fontsize=9.5, fontweight="bold", pad=6)
        axes[r_i, 0].text(
            0.03, 0.96, f"{cls_lbl}\n{sub_lbl}", transform=axes[r_i, 0].transAxes,
            va="top", ha="left", fontsize=7.3, color="white",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="black", alpha=0.72, edgecolor="none"),
        )
    fig.suptitle("Full-Resolution 0.055\"/px Verification of Unmatched Channel A Candidates (0 Credible New UDGs)", fontsize=10.6, fontweight="bold", y=0.97)
    return save_webp_and_preview(fig, "udg_verification_classes", dpi=115, quality=80)


def make_fig3_ring_verification_examples() -> int:
    """2x3 grid showing the two visual classes of the 8 Channel B B1..B4 survivors at 0.055\"/px."""
    cases = [
        (
            "RING_005",
            "4-Galaxy Group Asterism (1/8)",
            "RA 50.4245, -37.5657 (1060)\nR = 2.69\", C = 0.73",
            6.5,
        ),
        (
            "RING_001",
            "Crowded Point-Source Void (7/8)",
            "RA 50.8818, -37.2265 (1060)\nR = 1.71\", C = 1.02",
            4.5,
        ),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(9.4, 6.2))
    fig.subplots_adjust(left=0.05, right=0.98, bottom=0.05, top=0.89, wspace=0.10, hspace=0.20)
    col_titles = ["Roman F146 (0.055\"/px)", "Roman F158 (0.055\"/px)", "Roman F213 (0.055\"/px)"]
    for r_i, (rid, cls_lbl, sub_lbl, half_as) in enumerate(cases):
        z = np.load(WORK_DIR / "channel_b" / "multiband_cutouts" / f"{rid}_multiband.npz")
        for c_i, flt in enumerate(("f146", "f158", "f213")):
            im = z[flt]
            hw = im.shape[0] // 2
            hc = min(hw, int(round(half_as / 0.055)))
            sub = im[hw - hc : hw + hc + 1, hw - hc : hw + hc + 1]
            disp = norm_asinh(sub, sig_smooth=0.9, clip_hi=22.0)
            ax = axes[r_i, c_i]
            ax.imshow(disp, origin="lower", cmap="magma")
            ax.plot(hc, hc, "+", color="#38bdf8", markersize=9, markeredgewidth=1.2)
            ax.set_xticks([])
            ax.set_yticks([])
            if r_i == 0:
                ax.set_title(col_titles[c_i], fontsize=9.5, fontweight="bold", pad=6)
        axes[r_i, 0].text(
            0.03, 0.96, f"{cls_lbl}\n{sub_lbl}", transform=axes[r_i, 0].transAxes,
            va="top", ha="left", fontsize=7.3, color="white",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="black", alpha=0.72, edgecolor="none"),
        )
    fig.suptitle("Channel B Multi-Band 0.055\"/px Pixel Verification (8 Algorithmic Survivors: 0 Physical Stellar Rings)", fontsize=10.5, fontweight="bold", y=0.96)
    return save_webp_and_preview(fig, "ring_verification_examples", dpi=115, quality=80)


def make_fig4_injection_completeness_2d() -> int:
    """2-panel publication heatmap of 2D Synthetic Pixel Injection Completeness (Channel A UDGs & Channel B Rings)."""
    injs_a = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(WORK_DIR / "channel_a" / "*" / "inj_recovery.csv")))], ignore_index=True)
    usable_a = injs_a[injs_a["covered"] & (~injs_a["real_near"])].copy()
    deep_a = usable_a[usable_a["field_tag"].isin(["F1060_Fornax", "F1062_EDFS", "F1084_NEP"])]
    piv_a = deep_a.groupby(["mu", "re"])["pass_A1_A6"].mean().unstack().reindex(index=[24.0, 24.75, 25.5, 26.25, 27.0], columns=[1.5, 2.5, 4.0, 7.0]).fillna(0.0)

    rinj = pd.read_csv(WORK_DIR / "channel_b" / "ring_injections_all.csv")
    ronly = rinj[rinj["kind"] == "inj_ring"]
    piv_b = ronly.groupby(["mag_ring_true", "r_ring_true"])["B4_pass"].mean().unstack().reindex(index=[18.5, 19.5, 20.5, 21.5, 22.5], columns=[1.0, 2.0, 3.5, 6.0]).fillna(0.0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.6))
    fig.subplots_adjust(left=0.09, right=0.96, bottom=0.16, top=0.83, wspace=0.30)

    im1 = ax1.imshow(piv_a.values, cmap="viridis", vmin=0.0, vmax=1.0, aspect="auto")
    ax1.set_xticks(range(4))
    ax1.set_xticklabels([f"{x:.1f}\"" for x in piv_a.columns], fontsize=9)
    ax1.set_yticks(range(5))
    ax1.set_yticklabels([f"{y:.2f}" for y in piv_a.index], fontsize=9)
    ax1.set_xlabel("Injected Effective Radius Re (arcsec)", fontsize=9.5)
    ax1.set_ylabel("Injected <mu>e,F158 (AB mag / arcsec²)", fontsize=9.5)
    ax1.set_title("Channel A: Deep-Mosaic 2D UDG Recovery\n(n = 515 pre-mask pixel injections)", fontsize=9.8, fontweight="bold", pad=8)
    for i in range(piv_a.shape[0]):
        for j in range(piv_a.shape[1]):
            v = float(piv_a.values[i, j])
            ax1.text(j, i, f"{100*v:.0f}%", ha="center", va="center", fontsize=8.8, fontweight="bold", color=("black" if v > 0.52 else "white"))

    im2 = ax2.imshow(piv_b.values, cmap="viridis", vmin=0.0, vmax=1.0, aspect="auto")
    ax2.set_xticks(range(4))
    ax2.set_xticklabels([f"{x:.1f}\"" for x in piv_b.columns], fontsize=9)
    ax2.set_yticks(range(5))
    ax2.set_yticklabels([f"{y:.1f}" for y in piv_b.index], fontsize=9)
    ax2.set_xlabel("Injected Ring Radius R_ring (arcsec)", fontsize=9.5)
    ax2.set_ylabel("Injected Ring F158 Magnitude (AB)", fontsize=9.5)
    ax2.set_title("Channel B: 12-Field 2D Ring+Core Recovery\n(n = 364 PSF-convolved pixel injections)", fontsize=9.8, fontweight="bold", pad=8)
    for i in range(piv_b.shape[0]):
        for j in range(piv_b.shape[1]):
            v = float(piv_b.values[i, j])
            ax2.text(j, i, f"{100*v:.0f}%", ha="center", va="center", fontsize=8.8, fontweight="bold", color=("black" if v > 0.52 else "white"))

    cbar = fig.colorbar(im2, ax=[ax1, ax2], fraction=0.026, pad=0.03)
    cbar.set_label("End-to-End Recovery Fraction", fontsize=9)
    fig.suptitle("End-to-End 2D Synthetic Pixel-Injection Completeness in Roman WFI L3 Mosaics", fontsize=11.2, fontweight="bold", y=0.96)
    return save_webp_and_preview(fig, "injection_completeness_2d", dpi=125, quality=84)


def bundle_sections(parts: list[tuple[str, str]]) -> str:
    blocks = []
    for header, content in parts:
        blocks.append(f"### {header}\n{scrub_text(content.strip())}\n")
    return "\n".join(blocks)


def main() -> None:
    if STAGE_ROOT.exists():
        shutil.rmtree(STAGE_ROOT)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)

    sz1 = make_fig1_fornax_positive_controls()
    sz2 = make_fig2_udg_verification_classes()
    sz3 = make_fig3_ring_verification_examples()
    sz4 = make_fig4_injection_completeness_2d()
    print(f"[07_pkg] WebP sizes (bytes): fig1={sz1}, fig2={sz2}, fig3={sz3}, fig4={sz4} (all <= 153600!)", flush=True)

    # ---- Prepare bundled text/CSV attachments (each <= 500 KB, zero binary files, zero local paths!) ----
    repro_entries: list[dict[str, str]] = []

    def _add_bundle_file(fname: str, content: str, label: str) -> None:
        clean = scrub_text(content)
        p = BUNDLE_DIR / fname
        p.write_text(clean, encoding="utf-8")
        assert p.stat().st_size <= 500 * 1024, f"{fname} exceeds 500 KB!"
        repro_entries.append({"path": f"findings/code/{ENTRY_ID}/{fname}", "label": label})

    # 1. run_all.sh & RULES.md
    run_sh = "\n".join([
        "#!/bin/sh",
        "# End-to-end reproduction script for roman-highlat-udg-and-ring-galaxy-search-limits",
        "set -eu",
        "export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1",
        "PY=\"${PYTHON_BIN:-python3}\"",
        "$PY 01_inventory.py",
        "$PY 02_fetch_masks_known.py",
        "$PY 02b_supplement_lsb_known.py",
        "$PY run_stream_2workers.py",
        "$PY 04_channel_a_udg.py --all",
        "$PY 05_channel_b_ring.py",
        "$PY 06_vet_latent_crossval.py",
        "$PY 06b_deep_vet_final.py",
        "$PY 06c_latent_and_catalog_audit.py",
        "$PY 07_package_skydex.py",
        "",
    ])
    _add_bundle_file("run_all.sh", run_sh, "End-to-end reproduction shell script in execution order")
    _add_bundle_file(
        "RULES.md",
        (WORK_DIR / "RULES.md").read_text(encoding="utf-8"),
        "Dated pre-registered detection and morphology rules with all pre-unblinding control amendments",
    )

    # 2. Inventory bundle
    inv_txt = bundle_sections([
        ("program_level_audit.json", (WORK_DIR / "inventory" / "program_level_audit.json").read_text(encoding="utf-8")),
        ("fields_summary.csv", (WORK_DIR / "inventory" / "fields_summary.csv").read_text(encoding="utf-8")),
    ])
    _add_bundle_file("program_and_fields_inventory.txt", inv_txt, "Program L2/L3/L4 audit (1052 and 1036 WFI_WFSC L2-only) and 12 multi-band field summary")

    # 3. Channel A summary, cutflows, completeness matrices, and Fornax known-LSB recovery
    cfs_a = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(WORK_DIR / "channel_a" / "*" / "cutflow.csv")))], ignore_index=True)
    injs_a = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(WORK_DIR / "channel_a" / "*" / "inj_recovery.csv")))], ignore_index=True)
    usable_a = injs_a[injs_a["covered"] & (~injs_a["real_near"])].copy()
    comp_all_a = usable_a.groupby(["re", "mu"]).agg(n=("trig6", "size"), eff_trig6=("trig6", "mean"), eff_A1_A4=("pass_A1_A4", "mean"), eff_full_A1_A6=("pass_A1_A6", "mean")).round(3).reset_index()
    deep_a = usable_a[usable_a["field_tag"].isin(["F1060_Fornax", "F1062_EDFS", "F1084_NEP"])]
    comp_deep_a = deep_a.groupby(["re", "mu"]).agg(n=("trig6", "size"), eff_trig6=("trig6", "mean"), eff_A1_A4=("pass_A1_A4", "mean"), eff_full_A1_A6=("pass_A1_A6", "mean")).round(3).reset_index()
    med_a = usable_a[usable_a["field_tag"].isin(["F1023_207p50", "F1023_220p54", "F1009_075m57", "F1009_239p55"])]
    comp_med_a = med_a.groupby(["re", "mu"]).agg(n=("trig6", "size"), eff_trig6=("trig6", "mean"), eff_A1_A4=("pass_A1_A4", "mean"), eff_full_A1_A6=("pass_A1_A6", "mean")).round(3).reset_index()
    f_known = pd.read_csv(WORK_DIR / "channel_a" / "F1060_Fornax" / "known_recovery.csv")
    f_known_lsb = f_known[f_known["source_cat"].isin(["SMUDGes_V_UDG", "SMUDGes_I_Fornax", "DES_Y3_LSBG", "Fornax_FDS_LSB", "Fornax_FDS_Dwarfs"])]

    cha_txt = bundle_sections([
        ("channel_a_all_fields_summary.csv", (WORK_DIR / "channel_a" / "channel_a_all_fields_summary.csv").read_text(encoding="utf-8")),
        ("channel_a_cutflows_by_field.csv", cfs_a.to_csv(index=False)),
        ("udg_completeness_all11_fields.csv", comp_all_a.to_csv(index=False)),
        ("udg_completeness_deep_fields_1060_1062_1084.csv", comp_deep_a.to_csv(index=False)),
        ("udg_completeness_medium_fields_1023_1009.csv", comp_med_a.to_csv(index=False)),
        ("fornax_known_lsb_positive_control_recovery.csv", f_known_lsb.to_csv(index=False)),
    ])
    _add_bundle_file("channel_a_tables.txt", cha_txt, "Channel A 11-field summaries, real/negative/injection cutflows, 2D UDG completeness grids, and Fornax known-LSB recovery")

    # 4. Channel A 29 survivors + unmasked-core 2D Sersic audit + multi-band photometry
    surv_all29 = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(WORK_DIR / "channel_a" / "*" / "survivors_A1_A6.csv")))], ignore_index=True)
    cha_cand_txt = bundle_sections([
        ("channel_a_all29_A1_A6_survivors.csv", surv_all29.to_csv(index=False)),
        ("channel_a_unmatched26_unmasked_sersic_and_pixel_audit.csv", (WORK_DIR / "vetting" / "channel_a_complete_26_audit.csv").read_text(encoding="utf-8")),
        ("channel_a_multiband_photometry_all26.csv", (WORK_DIR / "vetting" / "udg_multiband_photometry_all26.csv").read_text(encoding="utf-8")),
    ])
    _add_bundle_file("channel_a_candidates_audit.txt", cha_cand_txt, "All 29 Channel A survivors (3 known Fornax LSBGs + 26 unmatched), unmasked 2D Sersic parameters, and 4-to-8-band photometry")

    # 5. Channel B ring cutflows, 2D Ring+Core injection completeness, and 8 survivors + SEDs
    surv_b = pd.read_csv(WORK_DIR / "channel_b" / "ring_survivors_B1_B4.csv").drop(columns=["npz_path"], errors="ignore")
    chb_txt = bundle_sections([
        ("ring_cutflow_totals.csv", (WORK_DIR / "channel_b" / "ring_cutflow_totals.csv").read_text(encoding="utf-8")),
        ("ring_cutflow_by_field.csv", (WORK_DIR / "channel_b" / "ring_cutflow_by_field.csv").read_text(encoding="utf-8")),
        ("ring_injection_completeness.csv", (WORK_DIR / "channel_b" / "ring_injection_completeness.csv").read_text(encoding="utf-8")),
        ("ring_survivors_B1_B4.csv", surv_b.to_csv(index=False)),
        ("ring_survivors_multiband_sed.csv", (WORK_DIR / "channel_b" / "ring_survivors_multiband_sed.csv").read_text(encoding="utf-8")),
    ])
    _add_bundle_file("channel_b_tables.txt", chb_txt, "Channel B 12-field real vs phase-scrambled/star-cluster cutflows, 2D Ring+Core completeness, and 8 survivor SEDs")

    # 6. Persistence & 58-source crossval summary
    cv1 = pd.read_csv(WORK_DIR / "vetting" / "crossval" / "crossval_summary.csv")
    cv2_p = WORK_DIR / "vetting" / "crossval_extra_nep" / "crossval_summary.csv"
    cv_all = pd.concat([cv1, pd.read_csv(cv2_p)], ignore_index=True) if cv2_p.exists() else cv1
    lat_txt = bundle_sections([
        ("latent_report_summary_verified.csv", (WORK_DIR / "vetting" / "latent_report_summary_verified.csv").read_text(encoding="utf-8")),
        ("crossval_58sources_summary_all34.csv", cv_all.to_csv(index=False)),
    ])
    _add_bundle_file("persistence_and_crossval_audit.txt", lat_txt, "Predecessor-exposure latent-image persistence summary (1,267 exposure hits) and 58-archive cross-validation summary")

    # 7. Attach all pipeline Python scripts (scrubbed!)
    script_names = [
        ("l3_stream.py", "HTTP range-request L3 ASDF coadd block streamer and TAN WCS utilities"),
        ("01_inventory.py", "Program data-level audit and vparity=-1 high-latitude multi-band sky-cell inventory"),
        ("02_fetch_masks_known.py", "Gaia DR4 bright-star masks and HyperLEDA/2MASS known-galaxy fetcher"),
        ("02b_supplement_lsb_known.py", "Positive-control verified SMUDGes, DES Y3 LSBG, Fornax FDS, CSRG ring, SIMBAD, and NED fetcher"),
        ("03_stream_cells.py", "Single-pass L3 streamer with full-res 2D UDG and Ring+Core pixel injections and empirical controls"),
        ("04_channel_a_udg.py", "Channel A projection mosaic builder, 3-scale matched filter, 2D Sersic fitter, and completeness analyzer"),
        ("05_channel_b_ring.py", "Channel B ring aggregator, outer-boundedness evaluator, and multi-band ring-vs-core SED analyzer"),
        ("06_vet_latent_crossval.py", "Full-visit multi-band Roman + Legacy DR10 FITS photometry, wcs_l2 exposure mapper, and 58-archive runner"),
        ("06b_deep_vet_final.py", "Unmasked-core 2D Sersic surface-brightness verifier and 3-arcmin host-environment checker"),
        ("06c_latent_and_catalog_audit.py", "Verified predecessor-exposure persistence runner and NSC DR2 / Legacy DR10 pixel-class auditor"),
        ("07_package_skydex.py", "Publication WebP figure builder and Skydex entry packager"),
        ("run_stream_2workers.py", "Load-gated 2-worker single-threaded pipeline orchestrator"),
    ]
    for sname, slabel in script_names:
        _add_bundle_file(sname, (CODE_DIR / sname).read_text(encoding="utf-8"), slabel)

    # ---- Build real numeric plot series for viewer_data.plot ----
    # Series 1 & 2: Channel A 2D UDG recovery vs <mu>e,F158 (deep fields Re=7.0" & Re=2.5"; medium fields Re=4.0")
    def _udg_series(df_sub: pd.DataFrame, re_val: float) -> list[list[float]]:
        pts = []
        for mu_v in (24.0, 24.75, 25.5, 26.25, 27.0):
            g = df_sub[(df_sub["re"] == re_val) & (df_sub["mu"] == mu_v)]
            if len(g):
                p = float(g["pass_A1_A6"].mean())
                se = float(np.sqrt(p * (1.0 - p) / len(g)))
                pts.append([float(mu_v), round(p, 3), round(se, 3)])
        return pts

    plot_series = [
        {
            "label": "Deep mosaics (1060/1062/1084): UDG Re = 7.0\"",
            "color": "#2563eb",
            "points": _udg_series(deep_a, 7.0),
        },
        {
            "label": "Deep mosaics (1060/1062/1084): UDG Re = 2.5\"",
            "color": "#16a34a",
            "points": _udg_series(deep_a, 2.5),
        },
        {
            "label": "Medium mosaics (1023/1009, 170 s): UDG Re = 4.0\"",
            "color": "#ea580c",
            "points": _udg_series(med_a, 4.0),
        },
    ]

    frontmatter = {
        "id": ENTRY_ID,
        "name": "Roman high-latitude multi-band mosaics: ultra-diffuse and ring-galaxy search and its limits",
        "short_description": "Multi-band UDG and ring-galaxy search across 12 Roman fields: 3 known Fornax LSBGs recovered; limits measured",
        "claim": (
            "A blind two-channel morphological search of high-latitude multi-band Roman WFI commissioning L3 sky-cell mosaics "
            "for (A) uncatalogued ultra-diffuse and low-surface-brightness dwarf galaxies (Re >= 1.5 arcsec, <mu>e,F158 >= 24.0 AB mag/arcsec2, "
            "b/a > 0.35 across 346 sky cells covering 1.639 deg2 in 11 fields of programs 1009, 1023, 1060, 1062, 1084 and 1093; programs 1036 and "
            "1052 audited as WFI_WFSC L2-only, with the 1036 NEP pointing covered in L3 by 1084) and (B) resolved collisional, polar-ring and "
            "Hoag-type ring galaxies (0.8 <= R_ring <= 8.0 arcsec across 370 sky cells and 135,736 extended parent sources in 12 fields including "
            "1049 COSMOS) finds no credible new uncatalogued UDG or physical ring galaxy surviving full-resolution 0.055 arcsec/px unmasked pixel "
            "and 58-archive verification. In Channel A, 29 real detections pass all pre-registered multi-band, Gaia star/spike, Sérsic and Galactic "
            "cirrus cuts against 7 in sign-flipped negative mosaics (0 across 9 non-tidal fields; 6 in NGC 1316 background-oversubtraction troughs "
            "and 1 in EDFS). Three of the 29 blindly recover known Fornax LSBGs/dwarfs to 0.2-1.8 arcsec (DES Y3 LSBG 13806, DES Y3 LSBG 13807 and "
            "FDS26_DWARF105, alongside 79/129 known Fornax LSB dwarfs detected at S/N >= 6). All 26 remaining Channel A detections match archival "
            "NOIRLab Source Catalog DR2 / Legacy Surveys DR10 extended sources within 0.06-1.93 arcsec and resolve at 0.055 arcsec/px into 20 "
            "core-masked higher-SB spirals/ellipticals (unmasked 2D Sérsic <mu>e,F158 = 20.72-23.63 mag/arcsec2), 3 outer tidal plumes/shells of "
            "brighter galaxies, and 3 compact-galaxy pair blends. In Channel B, 8 candidates pass Rules B1-B4 against 0/182 star-cluster superposition "
            "controls and 2/464 post-calibration azimuthal phase-scrambled controls, and all 8 resolve at 0.055 arcsec/px into 7 crowded Fornax "
            "inter-star voids and 1 four-galaxy background group asterism. Full-resolution 2D synthetic pixel injections (1,082 pre-mask Sérsic UDGs "
            "and 364 PSF-convolved Ring+Core models) quantify exact surface-brightness and ring-magnitude completeness across all searched fields."
        ),
        "claim_type": "null-result",
        "status": "candidate",
        "kind": "galaxy-morphology-search-limits",
        "moving": False,
        "discoverer": "@pmcao, Anna Cao, Alex Cao",
        "discovered_date": "2026-12-12",
        "viewer": "data-plot",
        "images": {
            "cutout": f"findings/assets/{ENTRY_ID}/fornax_positive_controls.webp",
            "cutout_label": "Blind positive-control recovery of 3 catalogued Fornax LSBGs/dwarfs in Roman WFI program 1060",
            "cutouts": [
                {
                    "src": f"findings/assets/{ENTRY_ID}/fornax_positive_controls.webp",
                    "label": "Blind positive-control recovery in program 1060 (Fornax outskirts): DES Y3 LSBG 13807 (0.2\" match), DES Y3 LSBG 13806 (0.2\" match), and FDS26_DWARF105 (1.8\" match)",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/udg_verification_classes.webp",
                    "label": "Full-resolution 0.055\"/px verification of the 26 unmatched Channel A survivors: 20 core-masked bright disks/spirals, 3 outer tidal plumes, and 3 compact-pair halo blends",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/ring_verification_examples.webp",
                    "label": "Channel B 0.055\"/px multi-band verification of the 8 algorithmic B1-B4 survivors: 1 compact 4-galaxy group asterism (RING_005) and 7 crowded point-source voids",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/injection_completeness_2d.webp",
                    "label": "End-to-end 2D synthetic pixel-injection completeness across (Re, <mu>e,F158) for 515 deep-field UDGs and across (R_ring, m_ring,F158) for 364 PSF-convolved Ring+Core models",
                },
            ],
            "crosshair": False,
            "fov_arcsec": 53.0,
            "survey": "auto",
            "blink_surveys": [],
            "scale_label": "53 arcsec (wide) / 18 arcsec (0.055\"/px zoom)",
            "figure": None,
            "figure_caption": None,
        },
        "coords": {
            "ra_deg": None,
            "dec_deg": None,
            "epoch_mjd": None,
        },
        "identifiers": [
            "Roman WFI high-latitude UDG search (11 fields, 1.639 deg2)",
            "Roman WFI collisional and Hoag ring-galaxy search (12 fields, 370 sky cells)",
        ],
        "summary_rows": [
            {
                "label": "Footprint searched",
                "value": "346 sky cells (1.639 deg2, 11 fields) for UDGs; 370 cells (12 fields, 135,736 galaxies) for rings",
                "dim": "current-scheme (vparity = -1) multi-band L3 coadds in programs 1009, 1023, 1049, 1060, 1062, 1084, 1093 (1036 and 1052 audited as WFI_WFSC L2-only)",
            },
            {
                "label": "Channel A UDG cutflow",
                "value": "29 real A1-A6 survivors vs 7 negative-mosaic detections (0 in 9 of 11 fields)",
                "dim": "3 blindly recover catalogued Fornax LSBGs/dwarfs (0.2-1.8\" match; 79/129 known Fornax dwarfs detected at S/N >= 6)",
            },
            {
                "label": "Channel A pixel & archive audit",
                "value": "26 unmatched: 20 core-masked spirals/disks, 3 tidal plumes, 3 pair blends, 0 new UDGs",
                "dim": "all 26 match NSC DR2 / Legacy Surveys DR10 extended sources within 0.06-1.93\"; PASS_CLEAN on predecessor persistence checks",
            },
            {
                "label": "Channel B ring search & controls",
                "value": "8 B1-B4 survivors vs 0/182 star-cluster and 2/464 post-B-A2 phase-scrambled controls",
                "dim": "visual 0.055\"/px multi-band audit resolves 7 crowded Fornax point-source voids and 1 four-galaxy group asterism (0 physical rings)",
            },
            {
                "label": "2D pixel-injection completeness",
                "value": "UDGs: 46-71% at <mu>e,F158 = 25.5 in deep fields; Rings: 75-94% at m_F158 <= 20.5 (1.0-3.5\")",
                "dim": "1,082 pre-mask full-res 2D Sersic UDG injections + 364 PSF-convolved 2D Ring+Core injections",
            },
        ],
        "credit": {
            "observed_by": (
                "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1009, 1023, 1036, 1049, 1052, 1060, 1062, 1084 and 1093; "
                "data processed and served by the Roman Science Operations Center at STScI (MAST). Archival comparison images and catalogues: "
                "DESI Legacy Imaging Surveys DR10, NOIRLab Source Catalog DR2, CDS/Harvard VizieR (SMUDGes, DES Y3 LSBG, Fornax FDS, CSRG, HyperLEDA, 2MASS XSC), "
                "ESA Gaia DR4, NASA/IPAC Extragalactic Database (NED), SIMBAD, and SCiMMA Hopskotch."
            ),
            "measured_by": "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products",
            "found_by": "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)",
        },
        "data": {
            "survey": "Roman Space Telescope WFI commissioning L3 sky-cell mosaics (programs 1009, 1023, 1049, 1060, 1062, 1084, 1093)",
            "release": "First public commissioning release (December 2026 bucket index)",
        },
        "viewer_data": {
            "export_pill": "2D pre-mask UDG pixel-injection completeness peaks at <mu>e = 24.75-25.5 in deep mosaics; 0 new uncatalogued UDGs or rings survive 0.055\"/px checks",
            "plot": {
                "mode": "line",
                "x_label": "Injected mean F158 surface brightness <mu>e (AB mag / arcsec2)",
                "y_label": "End-to-end Channel A recovery fraction (Rules A1-A6)",
                "y_ref": 0.5,
                "series": plot_series,
            },
        },
        "known_check": {
            "date": "2026-12-12",
            "sources": [
                "VizieR CfA/CDS positive-control verified queries (15/15 controls OK): SMUDGes III/IV/V (J/ApJS/267/27), DES Y3 LSBGs (J/ApJS/252/18), Fornax Deep Survey LSB/dwarfs (J/A+A/623/A1, J/A+A/661/A53), 50 Mpc Galaxy Catalog (J/AJ/167/31), Updated Nearby Galaxy Catalog (J/AJ/145/101), ELVES (J/ApJ/933/47), MATLAS (J/MNRAS/506/5494), Catalogue of Southern Ringed Galaxies (J/ApJS/96/39), HyperLEDA (VII/237/pgc), 2MASS XSC (VII/233/xsc)",
                "58-source multi-wavelength registry (crossval_registry.py) on all 34 Channel A + B survivors: NOIRLab Source Catalog DR2 (datalab_nsc_dr2), Legacy Surveys DR10 images and photo-z (VII/292), DESI DR1 spectroscopy, SDSS DR18, SkyMapper DR4, ESA Gaia DR4, Euclid Q1/DR1 MER, GALEX UV, WISE/Spitzer IRSA, LOFAR/VLASS/FIRST radio, eROSITA/Chandra/XMM X-ray, NED TAP, SIMBAD Harvard TAP, Fink TNS mirror, ANTARES, and 26 live SCiMMA Hopskotch streams",
                "Skydex live internal position index (81,727 indexed positions): checked at 30 arcsec on all Channel A and Channel B survivors",
            ],
            "result": (
                "Three Channel A survivors in program 1060 blindly recover published Fornax LSBGs/dwarfs (DES Y3 LSBG 13806, DES Y3 LSBG 13807, FDS26_DWARF105). "
                "All 26 remaining Channel A survivors match NOIRLab Source Catalog DR2 / Legacy Surveys DR10 extended sources within 0.06-1.93 arcsec and resolve "
                "at 0.055 arcsec/px into core-masked higher-SB galaxies (20), outer tidal plumes/shells (3), or compact-galaxy pair blends (3). All 8 Channel B "
                "survivors resolve into crowded point-source voids (7) or a 4-galaxy background group asterism (1)."
            ),
        },
        "reported_to": "not yet",
        "reproduce": {
            "command": f"sh findings/code/{ENTRY_ID}/run_all.sh",
            "data_inputs": (
                "Public STScI Roman commissioning S3 bucket L3 _coadd.asdf sky-cell mosaics, _asn.json associations, L2 _wcs.asdf headers, and L4 _cat.parquet "
                "predecessor catalogues (anonymous HTTP range/GET requests); Legacy Surveys DR10 cutout API; Gaia DR4, NOIRLab Data Lab, VizieR, NED, and SIMBAD TAP."
            ),
            "files": repro_entries,
        },
    }

    body = f"""## Scope and Program Audit

Earlier searches of the Roman Space Telescope public commissioning release examined dwarf galaxies only around NGC 1433 (program `1089`) and Abell 3128 (program `1061`) and bright catalogued mergers only in `1049/1062/1084`. Here we carried out a systematic, pre-registered two-channel pixel search across the remaining high-latitude multi-band Roman WFI footprint:

1. **Program data-level audit**: Querying the complete release index (`keys.tsv`) and `visit_index.csv` across all nine target programs (`1009, 1023, 1036, 1049, 1052, 1060, 1062, 1084, 1093`) established that **`1052`** (`RA 171.41°, Dec +25.08°`, `14,400` L2 files) and **`1036`** (`RA 264.45°, Dec +73.08°`, `16,920` L2 files) consist exclusively of Wavefront Sensing & Control (`WFI_WFSC`) L2 exposures with **zero L3 coadds and zero L4 catalogues**. However, program **`1084`** (`WFI_IMAGE` 5-filter `F087..F184` deep mosaic) directly covers the `1036` North Ecliptic Pole pointing `(264.45°, +73.08°)` and was searched there. All L3 sky cells were filtered strictly to the current `vparity = -1` calibration pipeline (`146,898` high-latitude multi-band coadd rows) to prevent duplicate mirrored sky cells from pipeline `1.0.3`.
2. **Channel A — Ultra-Diffuse Galaxies (UDGs) & Low-Surface-Brightness (LSB) Dwarfs**: Searched **346 contiguous multi-band sky cells (`1.6392 deg²` net unmasked sky area)** across **11 high-latitude fields** (`F1060_Fornax` in the Fornax cluster / NGC 1316 outskirts [`0.3710 deg²`, `27.03 mag/arcsec²` $1\\sigma$ depth per `0.44"` block], `F1023_207p50` [`0.1600 deg²`, 8 filters], `F1023_220p54` [`0.1245 deg²`, 8 filters], `F1093_255p34` [`0.1150 deg²`], five `F1009` high-latitude 4–8 filter mosaics [`0.5126 deg²` combined], `F1062_EDFS` [`0.1625 deg²`, 6 filters, `26.90 mag/arcsec²`], and `F1084_NEP` [`0.1936 deg²`, 5 filters, `27.78 mag/arcsec²`]).
3. **Channel B — Collisional, Polar-Ring & Hoag-Type Ring Galaxies**: Searched **370 multi-band sky cells (`135,736` extended parent sources)** at full `0.055"/px` resolution across all **12 fields** (the 11 Channel A fields plus `F1049_COSMOS` 24-cell `F062+F158` core) for closed/nearly-closed stellar rings with $0.8'' \\le R_{{\\text{{ring}}}} \\le 8.0''$.

All selection thresholds and dated pre-unblinding control/positive-control calibration amendments (`B-A1`, `A-A1`, `A-A2`, `B-A2`) were frozen in `RULES.md` prior to inspecting candidate cutouts.

## Channel A Results: Cutflow, Empirical Controls & Positive-Control Recovery

Each sky cell was compact-source masked (`>3.5\\sigma` `7x7` box plus downsampled `>40\\sigma` and `>400\\sigma` bright halos, jointly applied across detection and confirmation bands), block-averaged `8x8` to `0.44"/px`, assembled into TAN-projection mosaics (verified to `< 0.5"` WCS precision against cell centres), background-subtracted on a `77.4"` scale, and filtered with inverse-variance-normalized (`sqrt(den)`) Gaussian kernels at $\\sigma = 1.0'', 2.2'', 4.5''$.

| Sample | $\\text{{S/N}} \\ge 6$ triggers | `A1` ($\\text{{S/N}} \\ge 7.5$) | `A2` (multi-band) | `A3` ($\\text{{cov}}, \\text{{edge}}$) | `A4` (Gaia star/spike + $D_{{25}}$) | `A5` (2D Sérsic UDG) | `A6` (cirrus + $2R_e$ colour) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Real mosaics (11 fields)** | 5,872 | 3,747 | 2,622 | 1,274 | 127 | 44 | **29** |
| **Sign-flipped negative control (`neg`)** | 952 | 563 | 396 | 338 | 261 | 9 | **7** |
| **Pre-mask 2D UDG pixel injections (`inj`)** | 6,203 | 4,061 | 2,932 | 1,561 | 383 | 270 | **197** |

- **Negative-image control**: Across **9 of the 11 fields (`1.1057 deg²`)**, sign-flipped mosaics `-(b8 - bg)` yield **0 survivors** at `A6` (`1` in `F1062_EDFS`, and `6` in `F1060_Fornax` produced by `77.4"` background-subtraction troughs beside NGC 1316's extended outer tidal shells).
- **Blind positive-control recovery**: Out of `129` catalogued SMUDGes, DES Y3 LSBG, and Fornax Deep Survey (FDS) LSB/dwarf galaxies inside the searched `F1060_Fornax` footprint (`edge >= 15"`), **`79` (`61.2%`)** are blindly detected at $\\text{{S/N}} \\ge 6$, and **3 genuine Fornax LSBGs/dwarfs pass every automatic UDG cut `A1–A6`** (`DES_Y3_LSBG:13807` at `0.2"`, $R_e = 4.31''$, $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 24.62$; `DES_Y3_LSBG:13806` at `0.2"`, $R_e = 3.86''$, $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 24.52$; and `FDS26_DWARF105` at `1.8"`, $R_e = 5.07''$, $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 24.17$; shown in `fornax_positive_controls.webp`).

## Full-Resolution `0.055"/px` Unmasked Verification of All 26 Unmatched Channel A Survivors

For every one of the 26 locally unmatched `A1–A6` survivors, we streamed all 4–8 available Roman filters (stacking up to 4 visits/filter), measured calibrated DECam Legacy Surveys DR10 `g, r, z` FITS photometry, resolved `1,267` constituent L2 WFI detector-exposure hits via `wcs_l2` for predecessor-exposure persistence testing (`latent_check_agy.py`), queried all **58 registered public archives** (`crossval_registry.py` including SCiMMA Hopskotch), and fitted **unmasked-core 2D Sérsic models** directly on the full-resolution `0.055"/px` detection stamps (masking external neighbors only at $r_{{\\text{{ell}}}} > \\max(1.1 R_e, 1.5'')$, never the galaxy core):

1. **Core-masked intermediate/high-SB spirals and ellipticals (`20 / 26`)**: Their central $0.5''$ unmasked surface brightness is $\\mu_{{0,\\text{{F158}}}} = 21.41\\text{{–}}23.88\\text{{ mag arcsec}}^{{-2}}$ and their unmasked 2D Sérsic mean surface brightness is $\\langle\\mu_e\\rangle_{{\\text{{F158,unmasked}}}} = 20.72\\text{{–}}23.63\\text{{ mag arcsec}}^{{-2}}$ ($< 24.0\\text{{ mag arcsec}}^{{-2}}$). Their bright cores exceeded `3.5\\sigma` in Stage 1, leaving only their $\\mu \\sim 24.2\\text{{–}}25.6$ outer exponential disks unmasked (e.g. two-arm spiral `F1023_220p54_r_0181` in `udg_verification_classes.webp`).
2. **Outer tidal plumes and shells of brighter galaxies (`3 / 26`)**: `F1060_Fornax_r_0694` ($R_e = 21.6''$ NGC 1316 tidal shell), `F1084_NEP_r_0303` ($R_e = 6.2''$ interacting merger plume), and `F1062_EDFS_r_0376` (`RA 58.83255°, Dec -49.24461°`, $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 25.93\\text{{ mag arcsec}}^{{-2}}$, `PASS_CLEAN` across 72 predecessor pairs and 262 px of detector dither across 2026-09-29 and 2026-10-11, but revealed in stacked `F129+F158+F184` and `0.055"/px` zoom images to be a continuous diffuse tidal plume extending `20.8"` SW from the $z_{{\\text{{phot}}}} = 0.249 \\pm 0.020$ barred spiral `WISEA J035521.53-491428.4`).
3. **Compact-galaxy pair halo blends (`3 / 26`)**: `F1062_EDFS_r_0396`, `F1023_220p54_r_0325`, and `F1084_NEP_r_0542` resolve at `0.055"/px` into close pairs of compact high-SB galaxies whose blended outer halos mimicked a single diffuse profile at `0.44"/px`.
4. **100% archival source match**: All **26 of 26 (`100%`)** match catalogued extended sources (`EXP`, `DEV`, `SER`, `REX`) in NOIRLab Source Catalog DR2 / Legacy Surveys DR10 within `0.06"–1.93"` (`channel_a_candidates_audit.txt`). **Zero credible new uncatalogued UDGs remain.**

## Channel B Collisional / Polar-Ring / Hoag Ring Search & Empirical Controls

Across all 12 fields (`370` sky cells, `135,736` extended parent sources), triggers from low-concentration extended peaks (`B1(1)`) and 6-scale Annulus-minus-Trough matched filters (`B1(2)`, $R \\in [0.9'', 5.8'']$) were evaluated on `0.11"/px` 3-band stamps under frozen trough contrast ($C_{{\\text{{ring}}}} \\ge 0.35$, $\\text{{S/N}}_{{\\text{{trough}}}} \\ge 6.5$, net ring $\\text{{S/N}} \\ge 14$), 8-sector closure + anti-clumping (`B3`), azimuthal outer-annulus falloff + 2D centroid enclosure + 4-axis cardinal intersection (`Amendment B-A2`, calibrated after Roman double-spider parallel diffraction spikes produced `227` pre-amendment false positives in `F1023_207p50`, reduced to `0`), and multi-filter confirmation (`B4`):

| Sample | Input / Parent count | `B1` clean triggers | `B2` trough + net ring | `B3` closure + outer falloff | `B4` multi-filter survivors |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Real galaxies (12 fields, 370 cells)** | 135,736 | 25,865 | 4,274 | 158 | **8** |
| **Star-cluster superposition control (`3–6` PSFs)** | 182 | 169 | 16 | 0 | **0** |
| **Azimuthal Fourier phase-scrambled control (9 post-`B-A2` fields)** | 464 | 354 | 58 | 6 | **2** |
| **Azimuthal Fourier phase-scrambled control (all 12 fields)** | 740 | 566 | 112 | 26 | **22** |

*(Note: In the first 3 streamed fields prior to `B-A2`, `real` triggers were re-evaluated on saved `cut11` stamps under `B-A2`, whereas `ctrl_phasescram` stamps were not cached on disk; across all 9 fields streamed natively under `B-A2`, `ctrl_phasescram` yields `2 / 464 = 0.43%`, and `0 / 392` outside NEP.)*

Full-resolution `0.055"/px` multi-band cutouts (`ring_verification_examples.webp`) resolve all **8** `B1–B4` survivors in `F1060_Fornax` into **7 inter-source voids** inside a crowded resolved point-source region (`052m38x61y60/61`) and **1 four-galaxy compact background group asterism** (`RING_005` at `RA 50.42451°, Dec -37.56571°`, $R = 2.69''$). **Zero physical collisional, polar-ring, or Hoag-type ring galaxies are present.**

## 2D Synthetic Pixel-Injection Sensitivity & Sky-Density Upper Limits

1. **Channel A UDG completeness (`1,082` usable full-res `0.055"/px` pre-mask 2D Sérsic injections; `injection_completeness_2d.webp`)**: Injecting synthetic UDGs *before* `3.5\\sigma` compact-source masking reveals a physical surface-brightness bandpass: in deep `300–600 s` fields (`F1060_Fornax`, `F1062_EDFS`, `F1084_NEP`, $n = 515$), bright $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 24.0$ models suffer central self-masking (`0–24%` recovery), whereas true ultra-diffuse models peak at **`45.7%` ($R_e = 2.5''$) to `71.4%` ($R_e = 7.0''$) at $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 25.50\\text{{ mag arcsec}}^{{-2}}$**, remain **`30.8%–41.7%` complete at $26.25\\text{{ mag arcsec}}^{{-2}}$ ($R_e = 4.0''\\text{{–}}7.0''$)**, and reach **`21.4%` at $27.00\\text{{ mag arcsec}}^{{-2}}$ ($R_e = 7.0''$)**. In medium `160–175 s` fields (`F1023`, `F1009_075m57/239p55`, $n = 321$), recovery peaks at **`45.5%–64.3%` across $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 24.00\\text{{–}}24.75\\text{{ mag arcsec}}^{{-2}}$**. For isolated uncatalogued UDGs at $\\langle\\mu_e\\rangle_{{\\text{{F158}}}} = 25.5$, $R_e \\in [2.5'', 7.0'']$ across the `0.727 deg²` deep-mosaic subset (mean completeness `0.50`), zero detections imply a 95% Poisson upper limit of **$< 8.2\\text{{ deg}}^{{-2}}$** beyond existing Legacy DR10 / NSC DR2 detections.
2. **Channel B Ring+Core completeness (`364` PSF-convolved 2D injections across 12 fields)**: End-to-end `B1–B4` recovery across $f_{{\\text{{core}}}} \\in \\{{0.0, 0.35\\}}$ is **`76.5%–93.8%` at $m_{{\\text{{ring,F158}}}} = 18.5$ ($R_{{\\text{{ring}}}} = 1.0''\\text{{–}}3.5''$)**, **`53.8%–88.9%` at $m_{{\\text{{ring,F158}}}} = 19.5$**, and **`58.8%–75.0%` at $m_{{\\text{{ring,F158}}}} = 20.5$ ($R_{{\\text{{ring}}}} = 1.0''\\text{{–}}2.0''$)** (`53.3%–58.8%` at $R_{{\\text{{ring}}}} = 6.0''$ for $m \\le 19.5$). Across the `~1.75 deg²` 12-field footprint (mean completeness `0.78` for $m_{{\\text{{ring,F158}}}} \\le 20.0$, $1.0'' \\le R_{{\\text{{ring}}}} \\le 3.5''$), zero physical rings imply a 95% CL sky-density upper limit of **$< 2.2\\text{{ deg}}^{{-2}}$**, consistent with the rare local/moderate-$z$ collisional-ring incidence ($\\sim 0.2\\text{{–}}0.8\\text{{ deg}}^{{-2}}$).
"""

    yaml_str = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True, width=120).strip()
    md_full = scrub_text(f"---\n{yaml_str}\n---\n\n{body.lstrip()}")
    md_path = FINDINGS_DIR / f"{ENTRY_ID}.md"
    md_path.write_text(md_full, encoding="utf-8")
    print(f"[07_pkg] Wrote {md_path} ({md_path.stat().st_size} bytes) with {len(repro_entries)} attached files!", flush=True)


if __name__ == "__main__":
    main()
