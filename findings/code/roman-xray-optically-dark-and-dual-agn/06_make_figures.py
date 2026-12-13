#!/usr/bin/env python3
"""Generate publication-grade visually-verified WebP figures (<=150 KB each)
for the Wave A2 (xray_roman_agn) Skydex discovery draft.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import csv
import json
import math
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import gaussian_filter
from PIL import Image

WORK = pathlib.Path("work")
CUTOUT_DIR = WORK / "cutouts"
FIG_DIR = pathlib.Path("assets")
FIG_DIR.mkdir(parents=True, exist_ok=True)
PIX_SCALE = 0.055


def save_webp(fig, name: str, dpi: int = 160, max_kb: int = 148) -> pathlib.Path:
    png_tmp = WORK / f"_tmp_{name}.png"
    out_webp = FIG_DIR / f"{name}.webp"
    fig.savefig(png_tmp, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    im = Image.open(png_tmp).convert("RGB")
    for q in (88, 80, 72, 64, 55, 45):
        im.save(out_webp, "WEBP", quality=q, method=6)
        sz_kb = out_webp.stat().st_size / 1024.0
        if sz_kb <= max_kb:
            break
    png_tmp.unlink(missing_ok=True)
    print(f"Saved {out_webp.name}: {out_webp.stat().st_size/1024.0:.1f} KB ({im.size[0]}x{im.size[1]})", flush=True)
    return out_webp


def fval(v, default=np.nan):
    try:
        return float(v) if (v is not None and v != "") else default
    except Exception:
        return default


def load_cutout(cell: str, name: str):
    safe = "".join(c if c.isalnum() else "_" for c in name)
    p = CUTOUT_DIR / f"{cell}_{safe}.npz"
    z = np.load(p, allow_pickle=True)
    meta = json.loads(str(z["meta"]))
    return z, meta


def asinh_stretch(img: np.ndarray) -> np.ndarray:
    v = img[np.isfinite(img)]
    if v.size < 10:
        return np.zeros_like(img)
    med = np.median(v)
    mad = max(np.median(np.abs(v - med)) * 1.4826, 1e-5)
    norm = (np.nan_to_num(img, nan=med) - med) / (3.0 * mad)
    s = np.arcsinh(norm)
    lo, hi = np.percentile(s, [5, 99.7])
    if hi <= lo:
        hi = lo + 1.0
    return np.clip((s - lo) / (hi - lo), 0.0, 1.0)


def make_fig1():
    real = list(csv.DictReader(open(WORK / "unblind_real.csv")))
    null = list(csv.DictReader(open(WORK / "unblind_null4x.csv")))

    novel_names = {
        "5XMM J032212.4-370847", "2CXO J032211.3-371748", "2CXO J032206.6-371908",
        "2CXO J032215.0-371412", "2CXO J032212.6-371211", "2CXO J032159.1-371456",
        "2CXO J032933.4-522923", "5XMM J033111.2-522216", "5XMM J033020.5-523130",
    }
    dual_novel = {"5XMM J032212.4-370847", "2CXO J032211.3-371748"}
    cosmos_ctrl = {"2CXO J100100.5+023133", "2CXO J100047.0+020709", "2CXO J100107.5+022456"}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"wspace": 0.28})

    # Panel A: Astrometric separation Real vs 4x Null (Chandra + All)
    bins = np.linspace(0, 3.0, 16)
    r_all = [fval(r["sep_xray_nir_as"]) for r in real if fval(r["red_snr"], 0) >= 10]
    n_all = [fval(r["sep_xray_nir_as"]) for r in null if fval(r["red_snr"], 0) >= 10]
    r_csc = [fval(r["sep_xray_nir_as"]) for r in real if r["mission"] == "csc" and fval(r["red_snr"], 0) >= 10]
    n_csc = [fval(r["sep_xray_nir_as"]) for r in null if r["mission"] == "csc" and fval(r["red_snr"], 0) >= 10]

    # Plot fraction of TOTAL queried sources per bin
    w_ra = np.ones(len(r_all)) / len(real)
    w_na = np.ones(len(n_all)) / len(null)
    w_rc = np.ones(len(r_csc)) / sum(1 for r in real if r["mission"] == "csc")
    w_nc = np.ones(len(n_csc)) / sum(1 for r in null if r["mission"] == "csc")

    ax1.hist(r_csc, bins=bins, weights=w_rc, color="#1f77b4", alpha=0.45, edgecolor="#1f77b4", lw=1.4, label="Chandra CSC Real (N=60)")
    ax1.hist(r_all, bins=bins, weights=w_ra, histtype="step", color="#0b3c5d", lw=2.0, label="All X-Ray Real (N=122)")
    ax1.hist(n_all, bins=bins, weights=w_na, color="#d62728", alpha=0.28, edgecolor="#d62728", lw=1.2, ls="--", label="4x Displaced-Sky Null (N=442)")
    ax1.axvline(0.5, color="#1f77b4", ls=":", lw=1.2)
    ax1.text(0.58, 0.22, "Chandra <=0.5\":\n75.0% Real vs 1.4% Null\n(54x excess)", fontsize=8.5,
             bbox=dict(boxstyle="round,pad=0.3", fc="#eef6fc", ec="#1f77b4", alpha=0.94))
    ax1.set_xlabel("X-Ray to Roman NIR Separation (arcsec)", fontsize=10)
    ax1.set_ylabel("Fraction of Unblinded Sources per Bin", fontsize=10)
    ax1.set_title("A. Astrometric Lock vs 4x Displaced-Sky Null", fontsize=10.5, fontweight="bold")
    ax1.legend(fontsize=8.2, loc="upper right", frameon=True)
    ax1.set_xlim(0, 3.0)
    ax1.grid(alpha=0.25)

    # Panel B: Color (F062 - F_red) vs X-ray Hardness Ratio (HR)
    nx_hr, nx_col = [], []
    for r in null:
        hr, col = fval(r["hr"]), fval(r["color_062_red"])
        if np.isfinite(hr) and np.isfinite(col) and fval(r["red_snr"], 0) >= 10:
            nx_hr.append(hr); nx_col.append(col)
    ax2.scatter(nx_hr, nx_col, s=12, c="#bbbbbb", alpha=0.45, label="4x Displaced-Sky Null (SNR>=10)", zorder=1)

    rx_hr, rx_col = [], []
    for r in real:
        hr, col = fval(r["hr"]), fval(r["color_062_red"])
        if np.isfinite(hr) and np.isfinite(col) and fval(r["red_snr"], 0) >= 10:
            if r["name"] not in novel_names and r["name"] not in cosmos_ctrl and r["name"] != "2CXO J100043.1+020637":
                rx_hr.append(hr); rx_col.append(col)
    ax2.scatter(rx_hr, rx_col, s=22, c="#4a90d9", alpha=0.65, label="Other Roman X-Ray Matches", zorder=2)

    # Highlight 3 COSMOS blind positive controls
    c_hr, c_col = [], []
    for r in real:
        if r["name"] in cosmos_ctrl:
            c_hr.append(fval(r["hr"])); c_col.append(fval(r["color_062_red"]))
    ax2.scatter(c_hr, c_col, s=70, marker="s", c="#2ca02c", edgecolor="k", lw=0.8, label="COSMOS z=1.0-2.3 Controls (N=3)", zorder=4)

    # Highlight 7 single-core + 2 dual-nucleus novel discoveries
    n1_hr, n1_col, n2_hr, n2_col = [], [], [], []
    for r in real:
        if r["name"] in dual_novel:
            n2_hr.append(fval(r["hr"])); n2_col.append(fval(r["color_062_red"]))
        elif r["name"] in novel_names:
            n1_hr.append(fval(r["hr"])); n1_col.append(fval(r["color_062_red"]))
    ax2.scatter(n1_hr, n1_col, s=85, marker="D", c="#d62728", edgecolor="k", lw=0.8, label="Novel Obscured AGN (N=7)", zorder=5)
    ax2.scatter(n2_hr, n2_col, s=130, marker="*", c="#ff7f0e", edgecolor="k", lw=0.8, label="Novel Dual-Nucleus + Dark (N=2)", zorder=6)

    ax2.axhline(2.5, color="#d62728", ls="--", lw=1.1, alpha=0.7)
    ax2.axvline(0.0, color="#666666", ls=":", lw=1.0, alpha=0.7)
    ax2.text(-0.92, 2.58, "Channel 2 Red Threshold (2.5 mag)", fontsize=8.0, color="#b01e1e")
    ax2.set_xlabel("X-Ray Hardness Ratio (HR)", fontsize=10)
    ax2.set_ylabel("Roman Optical-NIR Color (F062 - F_NIR, AB mag)", fontsize=10)
    ax2.set_title("B. Optical-NIR Redness vs X-Ray Hardness", fontsize=10.5, fontweight="bold")
    ax2.set_xlim(-1.0, 1.12)
    ax2.set_ylim(-0.5, 4.4)
    ax2.legend(fontsize=7.6, loc="lower left", frameon=True, framealpha=0.92)
    ax2.grid(alpha=0.25)

    save_webp(fig, "fig1_astrometric_null_calibration")


def make_fig2_dual():
    targets = [
        ("1049_149p03x32y39", "2CXO J100043.1+020637", "Blind Control: CID-42 (z=0.360)", ["f062", "f158", "f158"], 0.507, 220.6),
        ("1060_052m38x61y35", "5XMM J032212.4-370847", "Novel Dual+Dark: 5XMM J032212.4-370847", ["f062", "f158", "f213"], 0.492, 26.6),
        ("1060_052m38x59y35", "2CXO J032211.3-371748", "Novel Dual+Dark: 2CXO J032211.3-371748", ["f062", "f158", "f213"], 1.058, 332.1),
    ]
    fig, axes = plt.subplots(3, 4, figsize=(12.2, 8.6), gridspec_kw={"wspace": 0.25, "hspace": 0.34})
    half_show = 27  # 55x55 px = 3.0"x3.0"

    for row_i, (cell, nm, title, bands, sep_as, pa_deg) in enumerate(targets):
        z, meta = load_cutout(cell, nm)
        cy, cx = 50, 50
        for col_i in range(3):
            ax = axes[row_i, col_i]
            b = bands[col_i]
            if row_i == 0 and col_i == 2:
                # For CID-42 (2-band COSMOS), show high-contrast unsharp/zoomed F158 core
                img = z["data_f158"][cy-18:cy+19, cx-18:cx+19]
                ax.imshow(asinh_stretch(img), origin="lower", cmap="magma")
                ax.set_title("F158 Core Zoom (2.0\"x2.0\")", fontsize=9)
                ax.set_xticks([]); ax.set_yticks([])
                # Mark scalebar 0.5"
                ax.plot([3, 3 + 0.5/PIX_SCALE], [3, 3], color="cyan", lw=2.2)
                ax.text(3, 5.0, "0.5\"", color="cyan", fontsize=8, fontweight="bold")
                continue

            img = z[f"data_{b}"][cy-half_show:cy+half_show+1, cx-half_show:cx+half_show+1]
            ax.imshow(asinh_stretch(img), origin="lower", cmap="magma")
            # Draw 1-sigma X-ray error circle centered near primary (or nominal)
            err_px = min(20.0, max(3.0, fval(meta["pos_err_1sig"], 0.5) / PIX_SCALE))
            ax.add_patch(Circle((half_show, half_show), err_px, fill=False, ec="cyan", lw=1.2, ls="--"))
            ax.set_xticks([]); ax.set_yticks([])
            b_lbl = b.upper()
            if col_i == 0:
                ax.set_ylabel(title.split(":")[0] + "\n" + nm, fontsize=8.5, fontweight="bold")
            if row_i == 0:
                ax.set_title(f"Roman {b_lbl} (3.0\"x3.0\")", fontsize=9.5, fontweight="bold")
            else:
                ax.set_title(f"{b_lbl}", fontsize=9)
            if col_i == 2:
                ax.plot([4, 4 + 1.0/PIX_SCALE], [4, 4], color="white", lw=2.0)
                ax.text(4, 6.5, "1.0\"", color="white", fontsize=8, fontweight="bold")

        # Column 4: 1D intensity slice along PA joining the two peaks
        axp = axes[row_i, 3]
        b_slice = "f158" if row_i == 0 else "f213"
        img_full = z[f"data_{b_slice}"].astype(np.float64)
        sm = gaussian_filter(np.nan_to_num(img_full, nan=0.0), 0.7)
        bg = np.median(sm[:10, :])
        sm -= bg
        # Sample line along PA from -0.4" to sep+0.4"
        rad_pa = math.radians(pa_deg)
        dx_u, dy_u = math.sin(rad_pa), math.cos(rad_pa)
        s_as = np.linspace(-0.45, sep_as + 0.45, 90)
        xs = cx + (s_as / PIX_SCALE) * dx_u
        ys = cy + (s_as / PIX_SCALE) * dy_u
        vals = np.array([sm[int(round(y)), int(round(x))] for x, y in zip(xs, ys)])
        vals /= max(np.max(vals), 1e-6)
        axp.plot(s_as, vals, color="#d62728", lw=2.0, label=b_slice.upper())
        if "data_f158" in z.files and b_slice != "f158":
            sm2 = gaussian_filter(np.nan_to_num(z["data_f158"].astype(np.float64), nan=0.0), 0.7)
            sm2 -= np.median(sm2[:10, :])
            v2 = np.array([sm2[int(round(y)), int(round(x))] for x, y in zip(xs, ys)])
            v2 /= max(np.max(v2), 1e-6)
            axp.plot(s_as, v2, color="#1f77b4", lw=1.4, ls="--", label="F158")
        axp.axvline(0.0, color="gray", ls=":", lw=0.9)
        axp.axvline(sep_as, color="gray", ls=":", lw=0.9)
        axp.set_title(f"1D Slice: sep={sep_as:.2f}\", PA={pa_deg:.0f}°", fontsize=9, fontweight="bold")
        axp.set_xlabel("Offset along PA (arcsec)", fontsize=8.5)
        axp.set_ylabel("Norm. Flux", fontsize=8.5)
        axp.set_ylim(-0.08, 1.15)
        axp.legend(fontsize=7.5, loc="upper right")
        axp.grid(alpha=0.25)

    save_webp(fig, "fig2_dual_nucleus_flagships")


def make_fig3_dark_mosaic():
    targets = [
        ("1060_052m38x60y35", "2CXO J032212.6-371211", "sep=0.08\", HR=+1.0, col=3.18"),
        ("1060_052m38x59y35", "2CXO J032206.6-371908", "sep=0.51\", HR=+1.0, W1-W2=0.75"),
        ("1060_052m38x60y35", "2CXO J032215.0-371412", "sep=0.38\", HR=+1.0, col=3.09"),
        ("1060_052m38x60y35", "2CXO J032159.1-371456", "sep=0.88\", HR=+1.0, col=3.58"),
        ("1061_054m53x62y37", "2CXO J032933.4-522923", "sep=0.67\", HR=+0.54, W1-W2=0.67"),
        ("1061_054m53x60y64", "5XMM J033111.2-522216", "sep=0.90\", HR=+0.44, W1-W2=0.79"),
    ]
    fig, axes = plt.subplots(3, 4, figsize=(11.6, 8.2), gridspec_kw={"wspace": 0.14, "hspace": 0.34})
    half = 27  # 3.0"x3.0"
    cy, cx = 50, 50

    for idx, (cell, nm, sublbl) in enumerate(targets):
        r = idx // 2
        c0 = (idx % 2) * 2
        z, meta = load_cutout(cell, nm)
        err_px = min(20.0, max(3.5, fval(meta["pos_err_1sig"], 0.5) / PIX_SCALE))

        for bi, b in enumerate(["f062", "f213"]):
            ax = axes[r, c0 + bi]
            img = z[f"data_{b}"][cy-half:cy+half+1, cx-half:cx+half+1]
            ax.imshow(asinh_stretch(img), origin="lower", cmap="inferno")
            ax.add_patch(Circle((half, half), err_px, fill=False, ec="cyan", lw=1.2, ls="--"))
            ax.set_xticks([]); ax.set_yticks([])
            if bi == 0:
                ax.set_title(f"{nm}\nF062 (0.62 um)", fontsize=8.3, fontweight="bold")
            else:
                ax.set_title(f"{sublbl}\nF213 (2.13 um, m={meta['red_mag']})", fontsize=8.0)
                ax.plot([4, 4 + 1.0/PIX_SCALE], [4, 4], color="white", lw=1.8)
                ax.text(4, 6.5, "1\"", color="white", fontsize=7.5, fontweight="bold")

    fig.suptitle("Novel Gaia-Dark, Hard X-Ray AGN Emerging in Roman F213 (3.0\"x3.0\", 1-sigma X-Ray Circles)", fontsize=11, fontweight="bold", y=0.995)
    save_webp(fig, "fig3_optically_dark_agn_mosaic")


def make_fig4_cosmos_controls():
    targets = [
        ("1049_149p03x31y44", "2CXO J100100.5+023133", "ACS-GC 20145641 (rG, z=0.999)\nHR=+0.97, F062-F158>3.15"),
        ("1049_149p03x32y39", "2CXO J100047.0+020709", "ACS-GC 20063999 (AGN, z=2.164)\nHR=+0.82, W1-W2=+1.80"),
        ("1049_149p03x30y43", "2CXO J100107.5+022456", "COSMOS2015 736288 (z=2.322)\nHR=+1.00, log(fX/fNIR)=+0.47"),
    ]
    fig, axes = plt.subplots(3, 2, figsize=(6.8, 8.6), gridspec_kw={"wspace": 0.14, "hspace": 0.34})
    half = 27
    cy, cx = 50, 50
    for i, (cell, nm, desc) in enumerate(targets):
        z, meta = load_cutout(cell, nm)
        err_px = max(3.5, fval(meta["pos_err_1sig"], 0.2) / PIX_SCALE)
        for j, b in enumerate(["f062", "f158"]):
            ax = axes[i, j]
            img = z[f"data_{b}"][cy-half:cy+half+1, cx-half:cx+half+1]
            ax.imshow(asinh_stretch(img), origin="lower", cmap="inferno")
            ax.add_patch(Circle((half, half), err_px * 2.5, fill=False, ec="lime", lw=1.2, ls="--"))
            ax.set_xticks([]); ax.set_yticks([])
            if j == 0:
                ax.set_ylabel(nm, fontsize=8.5, fontweight="bold")
                ax.set_title("F062 (Undetected, SNR<5)", fontsize=8.8)
            else:
                ax.set_title(f"F158 (m={meta['red_mag']}, SNR={meta['red_snr']})", fontsize=8.8)
                ax.text(0.03, 0.04, desc, transform=ax.transAxes, color="white", fontsize=6.9,
                        bbox=dict(boxstyle="round,pad=0.22", fc="black", alpha=0.68))
    fig.suptitle("COSMOS Blind Positive Controls: 3/3 F062-Dropouts Are Confirmed z=1.0-2.3 AGN", fontsize=10.2, fontweight="bold", y=0.995)
    save_webp(fig, "fig4_blind_positive_controls_cosmos")


if __name__ == "__main__":
    make_fig1()
    make_fig2_dual()
    make_fig3_dark_mosaic()
    make_fig4_cosmos_controls()
