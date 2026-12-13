#!/usr/bin/env python3
"""Generate 4 publication-grade WebP figures (<= 150 KB each, zero overlapping labels)
from real Roman L2 pixel cutouts, 4x displaced-sky null controls, and radio catalogs.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import pathlib
import io
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

WORK_DIR = pathlib.Path(".")
CUTOUT_DIR = WORK_DIR / "cutouts"
FIG_DIR = WORK_DIR / "figs"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def save_webp(fig: plt.Figure, out_path: pathlib.Path, dpi: int = 150, max_kb: int = 148):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    for q in (88, 80, 72, 64, 55, 45):
        im.save(out_path, format="WEBP", quality=q, method=6)
        if out_path.stat().st_size <= max_kb * 1024:
            break
    sz_kb = out_path.stat().st_size / 1024.0
    print(f"Saved {out_path.name}: {im.size[0]}x{im.size[1]} px, {sz_kb:.1f} KB (q={q})")


def stretch_cutout(img: np.ndarray) -> tuple[np.ndarray, float, float]:
    fin = img[np.isfinite(img)]
    if len(fin) < 10:
        return np.zeros_like(img), 0.0, 1.0
    med = float(np.median(fin))
    mad = float(np.median(np.abs(fin - med)))
    sig = max(1.4826 * mad, 1e-3)
    norm = np.arcsinh((np.nan_to_num(img, nan=med) - med) / (3.0 * sig))
    vmin = np.arcsinh(-1.5 / 3.0)
    vmax = max(np.arcsinh(18.0 / 3.0), float(np.percentile(norm, 99.6)))
    return norm, vmin, vmax


def make_fig1():
    cal = pd.read_csv(WORK_DIR / "null_calibration_pchance.csv")
    c1 = pd.read_csv(WORK_DIR / "ch1_ifrs_candidates_raw.csv")
    mch = pd.read_csv(WORK_DIR / "roman_l4_matches.csv")
    mdf = pd.read_csv(WORK_DIR / "radio_master_catalog.csv")

    gold_ch1 = ["RAD_00254", "RAD_00135", "RAD_01511", "RAD_01640", "RAD_01729",
                "RAD_01539", "RAD_01324", "RAD_00864", "RAD_01204", "RAD_01558"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.8), dpi=140)
    fig.subplots_adjust(wspace=0.32)

    # Panel A: Empirical real vs 4x displaced-sky null hit rate
    c25 = cal[cal["m_cut"] == 25.0]
    c22 = cal[cal["m_cut"] == 22.0]
    ax1.plot(c25["r_arcsec"], 100 * c25["P_real"], "o-", color="#0B4F6C", lw=2.2, ms=6, label="Real radio (m ≤ 25 AB)")
    ax1.plot(c25["r_arcsec"], 100 * c25["P_chance_emp"], "s--", color="#D95D39", lw=2.0, ms=5.5, label="4× Displaced null (m ≤ 25 AB)")
    ax1.plot(c22["r_arcsec"], 100 * c22["P_real"], "^-", color="#1B998B", lw=1.8, ms=5.5, label="Real radio (m ≤ 22 AB)")
    ax1.plot(c22["r_arcsec"], 100 * c22["P_chance_emp"], "v:", color="#E8998D", lw=1.8, ms=5.5, label="4× Displaced null (m ≤ 22 AB)")
    ax1.fill_between(c25["r_arcsec"], 100 * c25["P_chance_emp"], 100 * c25["P_real"], color="#0B4F6C", alpha=0.08)
    ax1.annotate("17.3× excess at r ≤ 0.5\"\n(46.6% vs 2.69% null)", xy=(0.5, 46.6), xytext=(1.05, 36.0),
                 fontsize=8.5, fontweight="bold", color="#0B4F6C",
                 arrowprops=dict(arrowstyle="->", color="#0B4F6C", lw=1.2))
    ax1.set_xlabel("Radio–Roman Match Radius r (arcsec)", fontsize=10)
    ax1.set_ylabel("Cumulative Match Fraction (%)", fontsize=10)
    ax1.set_title("A. 4× Displaced-Sky Null Calibration (N=723 / 2900)", fontsize=9.8, fontweight="bold")
    ax1.set_xlim(0.35, 3.15)
    ax1.set_ylim(0, 88)
    ax1.grid(alpha=0.25)
    ax1.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.9)

    # Panel B: Radio flux vs Roman NIR magnitude (IFRS discovery plane)
    red_m = mch[(~mch["is_null"]) & (mch["filt"].isin(("f158", "f184", "f213"))) & (mch["sep_arcsec"] <= 1.5)].sort_values("sep_arcsec").drop_duplicates("radio_id")
    red_m = red_m.merge(mdf[["radio_id", "S_ref_mJy", "alpha_radio"]], on="radio_id", how="left")
    ax2.scatter(red_m["kron_abmag"], red_m["S_ref_mJy"], s=14, c="#B8C4CC", alpha=0.55, edgecolors="none", label=f"All radio–Roman matches (n={len(red_m)})")

    strict_c1 = c1[c1["strict_ifrs"] == True]
    ax2.scatter(strict_c1["red_abmag"], strict_c1["S_ref_mJy"], s=24, c="#F4A261", alpha=0.85, edgecolors="#8C4A1C", lw=0.5, label=f"Strict IFRS (R≥500, F062-dark, n={len(strict_c1)})")

    gold_df = c1[c1["radio_id"].isin(gold_ch1)].copy()
    sc = ax2.scatter(gold_df["red_abmag"], gold_df["S_ref_mJy"], s=75, c=gold_df["alpha_radio"].fillna(-0.8),
                     cmap="coolwarm_r", vmin=-1.3, vmax=0.8, marker="*", edgecolors="black", lw=0.7, zorder=6,
                     label="10 Gold IFRS (L2-verified)")
    cb = fig.colorbar(sc, ax=ax2, pad=0.02, fraction=0.045)
    cb.set_label(r"Radio spectral index $\alpha$", fontsize=9)

    # Lines of constant S_radio / S_NIR = 500 and 5000
    mgrid = np.linspace(16.0, 26.0, 100)
    s_nir = 10.0 ** ((16.4 - mgrid) / 2.5)
    ax2.plot(mgrid, 500.0 * s_nir, "--", color="#C1121F", lw=1.5, label=r"IFRS threshold $S_{\rm radio}/S_{\rm NIR}=500$")
    ax2.plot(mgrid, 5000.0 * s_nir, ":", color="#780000", lw=1.3, label=r"$S_{\rm radio}/S_{\rm NIR}=5000$")

    ax2.set_yscale("log")
    ax2.set_xlim(16.5, 25.5)
    ax2.set_ylim(1.2, 500.0)
    ax2.set_xlabel("Roman Red NIR Magnitude (F158 / F184 / F213 AB)", fontsize=10)
    ax2.set_ylabel("Radio Flux Density $S_{\\rm ref}$ (mJy)", fontsize=10)
    ax2.set_title("B. Radio–NIR IFRS Plane (17 Extragalactic Programs)", fontsize=9.8, fontweight="bold")
    ax2.grid(alpha=0.25, which="both")
    ax2.legend(loc="lower left", fontsize=7.6, frameon=True, framealpha=0.92)

    save_webp(fig, FIG_DIR / "fig1_null_calibration_and_ifrs_plane.webp")


def make_ifrs_stamps(tids: list[str], out_name: str, title: str):
    c1 = pd.read_csv(WORK_DIR / "ch1_ifrs_candidates_raw.csv").set_index("radio_id")
    l2 = pd.read_csv(WORK_DIR / "gold_l2_phot_and_fits.csv")
    filts = ["f062", "f158", "f184", "f213"]
    flabels = ["F062 (0.62 μm)", "F158 (1.58 μm)", "F184 (1.84 μm)", "F213 (2.13 μm)"]

    nrows = len(tids)
    fig, axes = plt.subplots(nrows, 4, figsize=(9.2, 1.95 * nrows + 0.45), dpi=112)
    if nrows == 1:
        axes = np.array([axes])
    fig.subplots_adjust(wspace=0.06, hspace=0.14, top=0.94, bottom=0.03, left=0.14, right=0.99)
    fig.suptitle(title, fontsize=11.5, fontweight="bold", y=0.985)

    for r_i, tid in enumerate(tids):
        rm = c1.loc[tid]
        sub_l2 = l2[l2["id"] == tid].set_index("filt")
        alp_s = f"α={rm['alpha_radio']:+.2f}" if pd.notna(rm["alpha_radio"]) else rm["anchor_survey"]
        row_lbl = f"{tid}\n{rm['anchor_survey']} {rm['S_ref_mJy']:.1f} mJy\n{alp_s}\nR={rm['S_rad_to_nir']:.0f}"

        for c_i, filt in enumerate(filts):
            ax = axes[r_i, c_i]
            p = CUTOUT_DIR / f"{tid}_{filt}.npz"
            if p.exists():
                d = np.load(p)
                cut = d["cut"]
                # Crop inner 45x45 px (4.95" x 4.95")
                h0 = cut.shape[0] // 2
                crop = cut[h0 - 22:h0 + 23, h0 - 22:h0 + 23]
                norm, vmin, vmax = stretch_cutout(crop)
                ax.imshow(norm, origin="lower", cmap="magma", vmin=vmin, vmax=vmax)
                # Mark Roman NIR center & radio centroid
                xc, yc = float(d["xc"]) - (h0 - 22), float(d["yc"]) - (h0 - 22)
                xr, yr = float(d["xrad"]) - (h0 - 22), float(d["yrad"]) - (h0 - 22)
                ax.plot(xr, yr, "+", color="#00F5D4", ms=9, mew=1.4)
                circ = plt.Circle((xc, yc), 4.0, fill=False, ec="white", lw=0.9, ls="--", alpha=0.85)
                ax.add_patch(circ)
                # Photometry annotation
                if filt in sub_l2.index:
                    pr = sub_l2.loc[filt]
                    if filt == "f062":
                        txt = f">{pr['abmag_5sig']:.1f} (5σ)"
                    else:
                        txt = f"{pr['abmag']:.2f} ({pr['snr']:.0f}σ)"
                    ax.text(0.04, 0.06, txt, transform=ax.transAxes, color="white", fontsize=7.8,
                            fontweight="bold", bbox=dict(fc="black", alpha=0.55, pad=1.5, ec="none"))
                if r_i == 0 and c_i == 0:
                    ax.plot([4, 4 + 9.09], [40, 40], color="white", lw=2.0)
                    ax.text(8.5, 36.2, "1.0\"", color="white", fontsize=7.5, ha="center", fontweight="bold")
            else:
                ax.text(0.5, 0.5, "No L2", ha="center", va="center", fontsize=8)
                ax.set_facecolor("#222222")
            ax.set_xticks([])
            ax.set_yticks([])
            if r_i == 0:
                ax.set_title(flabels[c_i], fontsize=9.5, fontweight="bold", pad=4)
            if c_i == 0:
                ax.set_ylabel(row_lbl, fontsize=8.0, fontweight="bold", rotation=0, labelpad=48, va="center")

    save_webp(fig, FIG_DIR / out_name, dpi=112, max_kb=146)


def make_fig4_ch2():
    c2 = pd.read_csv(WORK_DIR / "ch2_multicore_candidates_raw.csv").set_index("radio_id")
    l2 = pd.read_csv(WORK_DIR / "gold_l2_phot_and_fits.csv")
    tids = ["RAD_01612", "RAD_01001", "RAD_01317", "RAD_00432"]
    filts = ["f062", "f158", "f184", "f213"]
    flabels = ["F062 (0.62 μm)", "F158 (1.58 μm)", "F184 (1.84 μm)", "F213 (2.13 μm)"]

    fig, axes = plt.subplots(len(tids), 4, figsize=(9.2, 8.3), dpi=120)
    fig.subplots_adjust(wspace=0.06, hspace=0.14, top=0.925, bottom=0.03, left=0.16, right=0.99)
    fig.suptitle("Channel 2: 4 Gold Sub-Arcsecond Multi-Core Radio-Loud AGN / Lensed Candidates (Dual-PSF Verified)", fontsize=10.8, fontweight="bold", y=0.975)

    for r_i, tid in enumerate(tids):
        rm = c2.loc[tid]
        sub_l2 = l2[l2["id"] == tid].set_index("filt")
        alp_s = f"α={rm['alpha_radio']:+.2f}" if pd.notna(rm["alpha_radio"]) else rm["anchor_survey"]
        row_lbl = f"{tid}\n{rm['anchor_survey']} {rm['S_ref_mJy']:.1f} mJy\n{alp_s}\nθ={rm['pair_sep_arcsec']:.2f}\""

        for c_i, filt in enumerate(filts):
            ax = axes[r_i, c_i]
            p = CUTOUT_DIR / f"{tid}_{filt}.npz"
            if p.exists():
                d = np.load(p)
                cut = d["cut"]
                h0 = cut.shape[0] // 2
                crop = cut[h0 - 22:h0 + 23, h0 - 22:h0 + 23]
                norm, vmin, vmax = stretch_cutout(crop)
                ax.imshow(norm, origin="lower", cmap="viridis", vmin=vmin, vmax=vmax)
                xc, yc = float(d["xc"]) - (h0 - 22), float(d["yc"]) - (h0 - 22)
                x2, y2 = float(d["x2"]) - (h0 - 22), float(d["y2"]) - (h0 - 22)
                xr, yr = float(d["xrad"]) - (h0 - 22), float(d["yrad"]) - (h0 - 22)
                ax.plot(xr, yr, "+", color="#FF006E", ms=9, mew=1.5)
                ax.plot([xc, x2], [yc, y2], "o", mfc="none", mec="white", ms=8, mew=0.9)
                if filt in sub_l2.index:
                    pr = sub_l2.loc[filt]
                    if pd.notna(pr.get("dual_sep_arcsec")) and filt != "f062":
                        txt = f"θ={pr['dual_sep_arcsec']:.2f}\" Δm={pr['dual_dmag']:+.2f}\nΔχ²={pr['dchi2_2psf']:.0f}"
                    elif filt == "f062":
                        txt = f"{pr['abmag']:.1f} ({pr['snr']:.0f}σ)" if pr["snr"] >= 5 else f">{pr['abmag_5sig']:.1f} (5σ)"
                    else:
                        txt = f"{pr['abmag']:.2f}"
                    ax.text(0.04, 0.05, txt, transform=ax.transAxes, color="white", fontsize=7.2,
                            fontweight="bold", bbox=dict(fc="black", alpha=0.58, pad=1.5, ec="none"))
                if r_i == 0 and c_i == 0:
                    ax.plot([4, 4 + 9.09], [40, 40], color="white", lw=2.0)
                    ax.text(8.5, 36.2, "1.0\"", color="white", fontsize=7.5, ha="center", fontweight="bold")
            else:
                ax.text(0.5, 0.5, "Edge/No L2", ha="center", va="center", color="#cccccc", fontsize=8)
                ax.set_facecolor("#222222")
            ax.set_xticks([])
            ax.set_yticks([])
            if r_i == 0:
                ax.set_title(flabels[c_i], fontsize=9.5, fontweight="bold", pad=4)
            if c_i == 0:
                ax.set_ylabel(row_lbl, fontsize=8.0, fontweight="bold", rotation=0, labelpad=52, va="center")

    save_webp(fig, FIG_DIR / "fig4_ch2_multicore_dualpsf.webp", dpi=120, max_kb=146)


def main():
    make_fig1()
    make_ifrs_stamps(
        ["RAD_00135", "RAD_00254", "RAD_01539", "RAD_01204", "RAD_01324", "RAD_01640"],
        "fig2_gold_ifrs_stamps_a.webp",
        "Channel 1 Gold IFRS (Part 1): Optically Dark (F062 Undetected) High-z Radio Galaxies in Roman L2",
    )
    make_ifrs_stamps(
        ["RAD_01511", "RAD_01558", "RAD_01729", "RAD_00864"],
        "fig3_gold_ifrs_stamps_b.webp",
        "Channel 1 Gold IFRS (Part 2): Optically Dark (F062 Undetected) High-z Radio Galaxies in Roman L2",
    )
    make_fig4_ch2()


if __name__ == "__main__":
    main()
