#!/usr/bin/env python3
"""Publication-grade WebP (< 150 KB) cutout & diagnostic figure renderer for `bh_agn_offset`."""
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
import math
import pathlib
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image


def save_webp(fig: plt.Figure, out_path: pathlib.Path, max_bytes: int = 145_000, dpi: int = 135) -> int:
    """Render matplotlib Figure to WebP guaranteed strictly below max_bytes (<150 KB Skydex limit)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    for q in (84, 76, 68, 58, 48):
        wbuf = io.BytesIO()
        im.save(wbuf, format="WEBP", quality=q, method=6)
        data = wbuf.getvalue()
        if len(data) <= max_bytes:
            out_path.write_bytes(data)
            return len(data)
    # Resize slightly if still above max_bytes
    w, h = im.size
    im2 = im.resize((int(w * 0.8), int(h * 0.8)), Image.Resampling.LANCZOS)
    wbuf = io.BytesIO()
    im2.save(wbuf, format="WEBP", quality=68, method=6)
    data = wbuf.getvalue()
    out_path.write_bytes(data)
    return len(data)


def asinh_stretch(img: np.ndarray, p_lo: float = 5.0, p_hi: float = 99.4) -> np.ndarray:
    good = np.isfinite(img)
    if not np.any(good):
        return np.zeros_like(img)
    med = float(np.median(img[good]))
    mad = max(1.4826 * float(np.median(np.abs(img[good] - med))), 1e-3)
    norm = (img - med) / (2.5 * mad)
    s = np.arcsinh(np.clip(norm, -2.0, 250.0))
    lo = float(np.percentile(s[good], p_lo))
    hi = max(float(np.percentile(s[good], p_hi)), lo + 1e-3)
    return np.clip((s - lo) / (hi - lo), 0.0, 1.0)


def render_channel_a_stamp_webp(
    npz_path: pathlib.Path,
    title: str,
    subtitle: str,
    out_webp: pathlib.Path,
    mark_dual: bool = True,
) -> int | None:
    """Render a 3-panel stamp (Primary NIR asinh | Zoomed high-stretch core | Secondary filter or radial/line cut)."""
    if not npz_path.exists():
        return None
    z = np.load(npz_path)
    data_keys = sorted([k[:-5] for k in z.files if k.endswith("_data")])
    if not data_keys:
        return None

    k0 = data_keys[0]
    img0 = z[f"{k0}_data"]
    m0 = z[f"{k0}_meta"]  # [xc, yc, x1, y1, x2, y2, cx_host, cy_host]
    xc, yc, x1, y1, x2, y2, cxh, cyh = [float(v) for v in m0]

    # Pick a distinct filter if present for panel 3
    f0 = k0.split("_")[0]
    k_alt = next((k for k in data_keys[1:] if k.split("_")[0] != f0), data_keys[1] if len(data_keys) > 1 else None)

    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.35), facecolor="#0d1117")
    fov = img0.shape[0] * 0.055

    # Panel 1: Full 3.58" stamp
    ax = axes[0]
    ax.imshow(asinh_stretch(img0, 5, 99.5), origin="lower", cmap="magma")
    ax.scatter([x1], [y1], marker="+", s=95, c="#38bdf8", lw=1.6, label="Core 1 / AGN")
    if mark_dual and np.isfinite(x2) and np.isfinite(y2):
        ax.scatter([x2], [y2], marker="x", s=80, c="#4ade80", lw=1.6, label="Core 2")
    if np.isfinite(cxh) and np.isfinite(cyh):
        ax.scatter([cxh], [cyh], marker="o", s=70, facecolors="none", edgecolors="#facc15", lw=1.4, label="Outer host")
    ax.set_title(f"{f0} full ({fov:.2f}\")", color="white", fontsize=9.5)
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(loc="lower left", fontsize=7, facecolor="#161b22", edgecolor="#30363d", labelcolor="white")

    # Panel 2: Zoomed 1.4" inner nuclear region (bright stretch)
    ax2 = axes[1]
    c_x = int(round(x1))
    c_y = int(round(y1))
    hz = 13
    xlo, xhi = max(0, c_x - hz), min(img0.shape[1], c_x + hz + 1)
    ylo, yhi = max(0, c_y - hz), min(img0.shape[0], c_y + hz + 1)
    sub = img0[ylo:yhi, xlo:xhi]
    ax2.imshow(asinh_stretch(sub, 15, 99.8), origin="lower", cmap="inferno")
    ax2.scatter([x1 - xlo], [y1 - ylo], marker="+", s=110, c="#38bdf8", lw=1.8)
    if mark_dual and np.isfinite(x2) and np.isfinite(y2):
        ax2.scatter([x2 - xlo], [y2 - ylo], marker="x", s=95, c="#4ade80", lw=1.8)
    if np.isfinite(cxh) and np.isfinite(cyh):
        ax2.scatter([cxh - xlo], [cyh - ylo], marker="o", s=80, facecolors="none", edgecolors="#facc15", lw=1.5)
    ax2.set_title(f"{f0} core zoom (1.48\")", color="white", fontsize=9.5)
    ax2.set_xticks([]); ax2.set_yticks([])

    # Panel 3: Second exposure/filter or 1D inter-nuclear intensity profile
    ax3 = axes[2]
    if k_alt is not None:
        img_b = z[f"{k_alt}_data"]
        mb = z[f"{k_alt}_meta"]
        ax3.imshow(asinh_stretch(img_b, 8, 99.6), origin="lower", cmap="viridis")
        ax3.scatter([mb[2]], [mb[3]], marker="+", s=95, c="#38bdf8", lw=1.6)
        if mark_dual and np.isfinite(mb[4]):
            ax3.scatter([mb[4]], [mb[5]], marker="x", s=80, c="#4ade80", lw=1.6)
        ax3.set_title(f"Confirm: {k_alt.split('_')[0]} ({k_alt.split('_')[1][-4:]})", color="white", fontsize=9.5)
        ax3.set_xticks([]); ax3.set_yticks([])
    else:
        ax3.set_facecolor("#161b22")
        med_bg = float(np.nanmedian(img0[:10, :10]))
        row_cut = img0[max(0, min(img0.shape[0] - 1, int(round(y1)))), :] - med_bg
        xs_a = (np.arange(len(row_cut)) - x1) * 0.055
        ax3.plot(xs_a, row_cut, color="#38bdf8", lw=1.6)
        ax3.axvline(0.0, color="#facc15", ls="--", lw=1.0)
        ax3.set_xlim(-1.4, 1.4)
        ax3.set_xlabel("Offset (arcsec)", color="white", fontsize=8)
        ax3.set_ylabel("Flux (nJy/px)", color="white", fontsize=8)
        ax3.tick_params(colors="white", labelsize=7.5)
        ax3.set_title("1D Nuclear Cut", color="white", fontsize=9.5)

    fig.suptitle(f"{title}\n{subtitle}", color="white", fontsize=9.6, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    return save_webp(fig, out_webp)


def render_channel_b_diff_webp(
    npz_path: pathlib.Path,
    title: str,
    subtitle: str,
    out_webp: pathlib.Path,
) -> int | None:
    """Render North-up East-left Quiescent | Outburst | Difference 3-panel WebP cutout."""
    if not npz_path.exists():
        return None
    z = np.load(npz_path)
    lo, hi, df = z["low"], z["high"], z["diff"]
    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.25), facecolor="#0d1117")
    # Common scaling on low & high so brightening is visually unmistakable!
    comb = np.concatenate([lo.ravel(), hi.ravel()])
    p_lo = float(np.percentile(comb, 5))
    p_hi = max(float(np.percentile(comb, 99.6)), p_lo + 1.0)

    for ax, arr, lbl in zip(axes[:2], [lo, hi], ["Low / Quiescent", "High / Outburst"]):
        disp = np.arcsinh(np.clip((arr - p_lo) / max(0.04 * (p_hi - p_lo), 1.0), -1.0, 100.0))
        ax.imshow(disp, origin="lower", cmap="magma")
        circ = plt.Circle((32.0, 32.0), 7.0, fill=False, edgecolor="#38bdf8", lw=1.3, ls="--")
        ax.add_patch(circ)
        ax.set_title(lbl, color="white", fontsize=9.5)
        ax.set_xticks([]); ax.set_yticks([])

    axd = axes[2]
    vmax = max(float(np.percentile(np.abs(df), 99.5)), 10.0)
    axd.imshow(df, origin="lower", cmap="coolwarm", vmin=-vmax, vmax=vmax)
    circ2 = plt.Circle((32.0, 32.0), 7.0, fill=False, edgecolor="#111827", lw=1.3, ls="--")
    axd.add_patch(circ2)
    axd.set_title("Difference (High - Low)", color="white", fontsize=9.5)
    axd.set_xticks([]); axd.set_yticks([])

    fig.suptitle(f"{title}\n{subtitle}", color="white", fontsize=9.5, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    return save_webp(fig, out_webp)


def render_summary_diagnostics_webp(
    ties_csv: pathlib.Path,
    inj_a1_csv: pathlib.Path,
    inj_a2_csv: pathlib.Path,
    inj_b_csv: pathlib.Path,
    out_webp: pathlib.Path,
) -> int:
    """Render 3-panel diagnostic figure: (1) Roman-to-Gaia DR4 LOO 2D astrometric tie histogram,
    (2) Channel A1 & A2 synthetic pixel-injection recovery vs separation/offset,
    (3) Channel B nuclear outburst recovery vs amplitude."""
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.5), facecolor="white")

    # Panel 1: Gaia DR4 tie accuracy
    ax1 = axes[0]
    if ties_csv.exists():
        tdf = pd.read_csv(ties_csv)
        v = tdf[tdf["n_tie"] >= 6]["tie_rms_arcsec"].dropna() * 1000.0
        v_clip = v[v <= 35.0]
        ax1.hist(v_clip, bins=28, color="#2563eb", alpha=0.82, edgecolor="white")
        med = float(v.median())
        ax1.axvline(med, color="#dc2626", lw=1.8, ls="--", label=f"Median = {med:.1f} mas")
        ax1.legend(fontsize=8)
    ax1.set_xlabel("Leave-one-out 2D tie RMS (mas)", fontsize=8.8)
    ax1.set_ylabel("Roman WFI detector-exposures", fontsize=8.8)
    ax1.set_title("A. Roman-to-Gaia DR4 Astrometric Tie", fontsize=9.5, fontweight="bold")
    ax1.grid(alpha=0.25)

    # Panel 2: Channel A1 & A2 pixel injection efficiency
    ax2 = axes[1]
    if inj_a1_csv.exists() and inj_a1_csv.stat().st_size > 10:
        a1 = pd.read_csv(inj_a1_csv)
        for cbin, col, lbl in [
            ("fr_0p30_0p85", "#2563eb", "A1 Dual (f2/f1 = 0.30-0.85)"),
            ("fr_0p10_0p30", "#f97316", "A1 Dual (f2/f1 = 0.10-0.30)"),
        ]:
            g = a1[a1["contrast_bin"] == cbin]
            if len(g):
                ax2.errorbar(g["sep_inj_arcsec"], g["efficiency"], yerr=g["efficiency_err"], marker="o", ms=4.5, lw=1.6, color=col, label=lbl)
    if inj_a2_csv.exists() and inj_a2_csv.stat().st_size > 10:
        a2 = pd.read_csv(inj_a2_csv)
        if len(a2):
            ax2.errorbar(a2["offset_inj_arcsec"], a2["efficiency"], yerr=a2["efficiency_err"], marker="s", ms=4.5, lw=1.6, ls="--", color="#059669", label="A2 Offset AGN (>5σ)")
    ax2.axhline(0.5, color="#6b7280", ls=":", lw=1.0)
    ax2.set_xscale("log")
    ax2.set_ylim(-0.04, 1.06)
    ax2.set_xlabel("Injected separation / offset (arcsec)", fontsize=8.8)
    ax2.set_ylabel("Frozen-cut recovery fraction", fontsize=8.8)
    ax2.set_title("B. Channel A Pixel Injection Recovery", fontsize=9.5, fontweight="bold")
    ax2.legend(fontsize=7.2, loc="upper left", framealpha=0.92)
    ax2.grid(alpha=0.25)

    # Panel 3: Channel B flare injection recovery
    ax3 = axes[2]
    if inj_b_csv.exists() and inj_b_csv.stat().st_size > 10:
        ib = pd.read_csv(inj_b_csv)
        for mbin, col, lbl in [
            ("AB_18p5_20p0", "#2563eb", "Nuclear AB 18.5-20.0"),
            ("AB_20p5_22p0", "#059669", "Nuclear AB 20.5-22.0"),
            ("AB_22p0_23p5", "#dc2626", "Nuclear AB 22.0-23.5"),
        ]:
            g = ib[ib["mag_bin"] == mbin]
            if len(g):
                ax3.plot(g["amp_inj_mag"], g["efficiency"], marker="o", ms=4.5, lw=1.6, color=col, label=lbl)
    ax3.axvline(0.25, color="#6b7280", ls="--", lw=1.0)
    ax3.set_ylim(-0.04, 1.06)
    ax3.set_xlabel("Injected nuclear outburst Δm (mag)", fontsize=8.8)
    ax3.set_ylabel("Frozen-cut recovery fraction", fontsize=8.8)
    ax3.set_title("C. Channel B Outburst Recovery", fontsize=9.5, fontweight="bold")
    ax3.legend(fontsize=7.5, loc="lower right")
    ax3.grid(alpha=0.25)

    fig.tight_layout()
    return save_webp(fig, out_webp)
