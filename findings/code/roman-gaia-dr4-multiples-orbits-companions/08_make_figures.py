#!/usr/bin/env python3
"""Step 8: Generate 4 publication-grade WebP figures (<= 150 KB each, zero overlapping labels)
for the Gaia DR4 x Roman dynamical multiples & astrometric accelerators direct-imaging search.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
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
from matplotlib.patches import Circle
from PIL import Image

import sys
sys.path.insert(0, "./code")
from mult_lib import WORK_DIR, PX_SCALE_L2

FIG_DIR = WORK_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
DEEP_DIR = WORK_DIR / "deep_vet"
CUTOUT_DIR = WORK_DIR / "cutouts"

plt.rcParams.update({
    "font.size": 9.5,
    "axes.titlesize": 10,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.0,
    "figure.dpi": 150,
})


def save_webp(fig, out_path: pathlib.Path, max_kb: int = 145):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    for q in (88, 82, 75, 68, 60):
        im.save(out_path, format="WEBP", quality=q, method=6)
        sz_kb = out_path.stat().st_size / 1024.0
        if sz_kb <= max_kb:
            print(f"  Saved {out_path.name}: {sz_kb:.1f} KB (q={q})")
            return
    # Resize slightly if still > max_kb
    im = im.resize((int(im.width * 0.85), int(im.height * 0.85)), Image.Resampling.LANCZOS)
    im.save(out_path, format="WEBP", quality=72, method=6)
    print(f"  Saved {out_path.name} (resized): {out_path.stat().st_size/1024.0:.1f} KB")


def stretch_img(img: np.ndarray) -> tuple[np.ndarray, float, float]:
    vals = img[np.isfinite(img)]
    med = float(np.median(vals))
    mad = float(1.4826 * np.median(np.abs(vals - med)))
    sig = max(mad, 1e-3)
    return img - med, -2.5 * sig, 12.0 * sig


def plot_stamp(ax, img: np.ndarray, title: str, sep_a: float | None = None, pa_d: float | None = None, subtitle: str = ""):
    s, vmin, vmax = stretch_img(img)
    ny, nx = s.shape
    half = ny // 2
    ext = [half * PX_SCALE_L2, -half * PX_SCALE_L2, -half * PX_SCALE_L2, half * PX_SCALE_L2]
    ax.imshow(s, origin="lower", cmap="inferno", vmin=vmin, vmax=vmax, extent=ext)
    ax.plot(0.0, 0.0, "+", color="cyan", ms=7, mew=1.2)
    if sep_a is not None and pa_d is not None:
        dE = sep_a * math.sin(math.radians(pa_d))
        dN = sep_a * math.cos(math.radians(pa_d))
        circ = Circle((dE, dN), radius=0.42, fill=False, edgecolor="#00ff88", lw=1.4)
        ax.add_patch(circ)
    ax.set_xlim(3.5, -3.5)
    ax.set_ylim(-3.5, 3.5)
    ax.set_title(title, pad=4)
    if subtitle:
        ax.text(0.04, 0.06, subtitle, transform=ax.transAxes, color="white", fontsize=7.8,
                bbox=dict(boxstyle="round,pad=0.2", fc="black", alpha=0.65, ec="none"))
    ax.set_xticks([-2, 0, 2])
    ax.set_yticks([-2, 0, 2])


def make_fig1():
    inj = pd.read_csv(WORK_DIR / "stageB_injections.csv")
    hsum = pd.read_csv(WORK_DIR / "stageB_host_summary.csv")
    piv5 = inj.pivot_table(index="rho_arcsec", columns="dmag", values="rec_5sig", aggfunc="mean")
    piv7 = inj.pivot_table(index="rho_arcsec", columns="dmag", values="rec_7sig", aggfunc="mean")

    # Compute 50% completeness contrast vs separation
    rhos = piv5.index.values.astype(float)
    dmags = piv5.columns.values.astype(float)
    def thresh_curve(piv):
        out = []
        for r in rhos:
            row = piv.loc[r].values
            # Interpolate where recovery drops below 0.5
            c = np.nan
            for i in range(len(dmags) - 1):
                if row[i] >= 0.5 >= row[i + 1]:
                    frac = (row[i] - 0.5) / max(row[i] - row[i + 1], 1e-9)
                    c = dmags[i] + frac * (dmags[i + 1] - dmags[i])
                    break
            if np.isnan(c):
                c = dmags[-1] if row[-1] >= 0.5 else dmags[0]
            out.append(c)
        return np.array(out)

    c5_50 = thresh_curve(piv5)
    c7_50 = thresh_curve(piv7)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1), gridspec_kw={"wspace": 0.28})

    # Left: contrast curves
    ax1.plot(rhos, c5_50, "o-", color="#1f77b4", lw=2.0, label="5$\\sigma$ injection 50% completeness (1,440 trials)")
    ax1.plot(rhos, c7_50, "s--", color="#d62728", lw=1.8, label="7$\\sigma$ injection 50% completeness")
    # Median analytical 5-sigma across 112 hosts
    r_an = np.array([0.30, 0.50, 1.00, 2.00])
    c_an_med = [hsum["c5_0p3"].median(), hsum["c5_0p5"].median(), hsum["c5_1p0"].median(), hsum["c5_2p0"].median()]
    c_an_q25 = [hsum["c5_0p3"].quantile(0.25), hsum["c5_0p5"].quantile(0.25), hsum["c5_1p0"].quantile(0.25), hsum["c5_2p0"].quantile(0.25)]
    c_an_q75 = [hsum["c5_0p3"].quantile(0.75), hsum["c5_0p5"].quantile(0.75), hsum["c5_1p0"].quantile(0.75), hsum["c5_2p0"].quantile(0.75)]
    ax1.fill_between(r_an, c_an_q25, c_an_q75, color="#2ca02c", alpha=0.18, label="112-host analytical 5$\\sigma$ IQR")
    ax1.plot(r_an, c_an_med, "^:", color="#2ca02c", lw=1.6, label="112-host median analytical 5$\\sigma$")

    # Overlay our 4 Tier 2 candidates
    t2_r = [2.944, 1.117, 1.456, 0.999]
    t2_dm = [6.52, 4.11, 5.16, 6.32]
    ax1.scatter(t2_r, t2_dm, marker="*", s=110, color="#ff7f0e", edgecolor="black", lw=0.7, zorder=6, label="4 Tier 2 candidates")

    ax1.set_xscale("log")
    ax1.set_xlim(0.13, 3.6)
    ax1.set_ylim(9.5, 0.5)
    ax1.set_xticks([0.15, 0.25, 0.5, 1.0, 2.0, 3.0])
    ax1.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax1.set_xlabel("Angular Separation $\\rho$ (arcsec)")
    ax1.set_ylabel("Contrast $\\Delta$mag (AB)")
    ax1.set_title("Roman L2 PSF-Subtracted Contrast Sensitivity")
    ax1.grid(True, alpha=0.25)
    ax1.legend(loc="upper right", fontsize=7.2, frameon=True, framealpha=0.92)

    # Right: 5-sigma completeness heatmap
    im = ax2.imshow(piv5.values, origin="lower", aspect="auto", cmap="viridis", vmin=0.0, vmax=1.0)
    ax2.set_xticks(range(len(dmags)))
    ax2.set_xticklabels([f"{int(d)}" for d in dmags])
    ax2.set_yticks(range(len(rhos)))
    ax2.set_yticklabels([f"{r:.2f}\"" for r in rhos])
    ax2.set_xlabel("Injected Companion Contrast $\\Delta$mag")
    ax2.set_ylabel("Separation $\\rho$")
    ax2.set_title("5$\\sigma$ Synthetic Injection Recovery Fraction")
    for i in range(len(rhos)):
        for j in range(len(dmags)):
            val = piv5.values[i, j]
            ax2.text(j, i, f"{val:.2f}", ha="center", va="center",
                     color="black" if val > 0.55 else "white", fontsize=7.0)
    cbar = fig.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)
    cbar.set_label("Recovery Fraction")

    save_webp(fig, FIG_DIR / "fig1_contrast_and_injections.webp")


def make_fig2():
    # Flagship 5-band candidate: GDR4 1075587083685415680 B
    npz = np.load(DEEP_DIR / "multiband_1075587083685415680.npz")
    filts = ["f106", "f129", "f158", "f184", "f213"]
    mags = [19.793, 19.718, 19.672, 19.733, 19.842]
    snrs = [47.9, 141.7, 65.6, 45.5, 67.1]
    lams = np.array([1.06, 1.29, 1.58, 1.84, 2.13])

    fig, axes = plt.subplots(2, 3, figsize=(10.2, 6.4), gridspec_kw={"hspace": 0.34, "wspace": 0.25})
    for idx, (f, m, snr) in enumerate(zip(filts, mags, snrs)):
        ax = axes[idx // 3, idx % 3]
        plot_stamp(
            ax, npz[f"res_{f}"],
            title=f"{f.upper()} PSF-Subtracted (n=3)",
            sep_a=2.944, pa_d=296.5,
            subtitle=f"AB={m:.2f} | SNR={snr:.1f}"
        )
        if idx % 3 == 0:
            ax.set_ylabel("$\\Delta$Dec (arcsec, N up)")
        if idx // 3 == 1:
            ax.set_xlabel("$\\Delta$RA (arcsec, E left)")

    # Panel 6: 5-band absolute NIR SED at d = 190.7 pc (DM = 6.40)
    ax_sed = axes[1, 2]
    dm = 5.0 * math.log10(190.7 / 10.0)
    abs_m = np.array(mags) - dm
    ax_sed.errorbar(lams, abs_m, yerr=0.05, fmt="o-", color="#d62728", lw=2.0, ms=6, label="1075587083685415680 B\n(at d=190.7 pc)")
    # Empirical M9V/L0V template (Pecaut & Mamajek / Best+18 converted to AB: J+0.91, H+1.38, K+1.82)
    l_ref = np.array([1.25, 1.63, 2.15])
    m8v_ab = np.array([11.06 + 0.91, 10.45 + 1.38, 10.05 + 1.82])
    l0v_ab = np.array([11.75 + 0.91, 11.05 + 1.38, 10.55 + 1.82])
    l2v_ab = np.array([12.40 + 0.91, 11.55 + 1.38, 10.95 + 1.82])
    wd_ab = np.array([13.2, 13.45, 13.75])  # ~5000K cool DC WD
    ax_sed.plot(l_ref, m8v_ab, "s--", color="#2ca02c", alpha=0.8, ms=4, label="M8V (0.085 $M_\\odot$)")
    ax_sed.plot(l_ref, l0v_ab, "^--", color="#1f77b4", alpha=0.85, ms=4, label="L0V (0.075 $M_\\odot$)")
    ax_sed.plot(l_ref, l2v_ab, "v:", color="#9467bd", alpha=0.8, ms=4, label="L2V (substellar)")
    ax_sed.plot(l_ref, wd_ab, "d:", color="#7f7f7f", alpha=0.8, ms=4, label="Cool WD (~5000 K)")
    ax_sed.set_xlim(0.95, 2.25)
    ax_sed.set_ylim(15.6, 11.4)
    ax_sed.set_xlabel("Wavelength ($\\mu$m)")
    ax_sed.set_ylabel("Absolute Mag $M_{\\rm AB}$")
    ax_sed.set_title("5-Band NIR SED (M9V–L1V / WD)")
    ax_sed.grid(True, alpha=0.25)
    ax_sed.legend(loc="lower left", fontsize=6.5, frameon=True, framealpha=0.95)

    fig.suptitle("GDR4 1075587083685415680 B (Program 1009, $\\rho=2.944''$, PA$=296.5^\\circ$, $a_{\\rm proj}=561$ AU)", y=0.99, fontsize=11, fontweight="bold")
    save_webp(fig, FIG_DIR / "fig2_gdr4_1075587083685415680_5band.webp")


def make_fig3():
    # Top row: 3 other Tier 2 candidates; Bottom row: Positive control, Single-star control, Rejected 1-band artifact
    fig, axes = plt.subplots(2, 3, figsize=(10.2, 6.4), gridspec_kw={"hspace": 0.36, "wspace": 0.24})

    # Top 3 Tier 2 candidates
    c1 = np.load(DEEP_DIR / "multiband_2126561870169807744.npz")["res_f146"]
    plot_stamp(axes[0, 0], c1, "GDR4 2126561870169807744 B", 1.117, 299.6, "F146=19.16 | SNR=60.7\nP_ch=0.0051 | PASS_CLEAN")

    c2 = np.load(DEEP_DIR / "multiband_2052057313011944960.npz")["res_f146"]
    plot_stamp(axes[0, 1], c2, "GDR4 2052057313011944960 B", 1.456, 312.1, "F146=18.70 | SNR=30.4\nd=106pc | PASS_CLEAN")

    c3 = np.load(DEEP_DIR / "multiband_6857813318482913024.npz")["res_f106"]
    plot_stamp(axes[0, 2], c3, "GDR4 6857813318482913024 B", 0.999, 238.5, "F106=21.39 | SNR=18.2\nP_ch=0.0041 | 0 latents")

    # Bottom Left: Blind Positive Control (pick first positive control cutout from stageB)
    dB = pd.read_csv(WORK_DIR / "stageB_psf_detections.csv")
    pos = dB[(dB["sample"] == "blind_positive_control") & (~dB["on_spike"])].sort_values("snr_med", ascending=False).iloc[0]
    pos_npz = np.load(CUTOUT_DIR / f"host_{int(pos['source_id'])}_{pos['filt']}.npz")
    plot_stamp(axes[1, 0], pos_npz["med_resid"], f"Positive Control ({int(pos['source_id'])})",
               float(pos["sep_arcsec"]), float(pos["pa_deg"]),
               f"Gaia pair | {pos['filt'].upper()} SNR={pos['snr_med']:.1f}")

    # Bottom Middle: Matched Single-Star PSF Control (clean null)
    plot_stamp(axes[1, 1], pos_npz["med_ctrl"], "Matched Single-Star PSF Control",
               None, None, "Same detector | Clean null")

    # Bottom Right: Rejected single-band artifact (4764601083393501696: absent in F146 despite F158 SNR=50!)
    rej_npz = np.load(DEEP_DIR / "multiband_4764601083393501696.npz")
    plot_stamp(axes[1, 2], rej_npz["res_f146"], "Rejected 1-Band Ghost (F146)",
               2.234, 206.6, "F158 SNR=50 -> F146 SNR=1.3\nMulti-band vetoed!")

    for r in range(2):
        axes[r, 0].set_ylabel("$\\Delta$Dec (arcsec, N up)")
    for c in range(3):
        axes[1, c].set_xlabel("$\\Delta$RA (arcsec, E left)")

    fig.suptitle("Tier 2 Companion Candidates (Top) vs. Blind Positive, Single-Star & Multi-Band Veto Controls (Bottom)", y=0.99, fontsize=10.5, fontweight="bold")
    save_webp(fig, FIG_DIR / "fig3_other_tier2_candidates_and_controls.webp")


def make_fig4():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1), gridspec_kw={"wspace": 0.28})

    # Left: Dynamical acceleration a_obs (mas/yr^2) vs projected separation a_proj (AU) at d=150 pc
    # a_mas_yr2 = (G * M / r^2) * (yr^2 / (d_pc * AU * 1e-3))
    SEC_PER_YR = 365.25 * 86400.0
    AU_M = 1.4959787e11
    G_MSUN = 6.6743e-11 * 1.9885e30
    a_grid = np.logspace(0.3, 3.0, 200)
    d_ref = 150.0
    for m_comp, col, ls, lbl in [
        (0.08, "#2ca02c", ":", "0.08 $M_\\odot$ (BD limit, 150 pc)"),
        (0.50, "#1f77b4", "--", "0.50 $M_\\odot$ (M/WD, 150 pc)"),
        (1.00, "#9467bd", "-", "1.00 $M_\\odot$ (G dwarf, 150 pc)"),
    ]:
        a_phys = G_MSUN * m_comp / ((a_grid * AU_M) ** 2)
        a_mas = a_phys * (SEC_PER_YR ** 2) / (d_ref * AU_M * 1e-3)
        ax1.plot(a_grid, a_mas, color=col, ls=ls, lw=1.7, label=lbl)

    # Shaded Roman inner working angle (< 0.15" = 22.5 AU at 150 pc)
    ax1.axvspan(2.0, 22.5, color="gray", alpha=0.14, label="Inside Roman 0.15\" IWA (150 pc)")

    # Plot our 4 Tier 2 candidates
    cands = [
        ("1075587... B", 561.3, 0.258, "#d62728"),
        ("2126561... B", 169.7, 0.085, "#ff7f0e"),
        ("2052057... B", 153.9, 0.165, "#e377c2"),
        ("6857813... B", 168.1, 0.214, "#17becf"),
    ]
    # Read exact accel_tot from dossiers
    doss = {d["source_id"]: d for d in json.loads((DEEP_DIR / "finalists_6_dossiers.json").read_text())}
    for sid, short, col in [
        (1075587083685415680, "107558... B (5-band)", "#d62728"),
        (2126561870169807744, "212656... B", "#ff7f0e"),
        (2052057313011944960, "205205... B", "#e377c2"),
        (6857813318482913024, "685781... B", "#17becf"),
    ]:
        d = doss[sid]
        ap = d["sep_arcsec"] * d["dist_pc"]
        ax1.scatter(ap, d["accel_tot"], s=95, marker="*", color=col, edgecolor="black", lw=0.7, zorder=6, label=short)

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlim(2.5, 900)
    ax1.set_ylim(1e-4, 15.0)
    ax1.set_xlabel("Projected Separation $a_{\\rm proj}$ (AU)")
    ax1.set_ylabel("Gaia DR4 Acceleration $a_{\\rm obs}$ (mas yr$^{-2}$)")
    ax1.set_title("Dynamical Test: Inner Accelerators vs. Wide Tertiaries")
    ax1.grid(True, alpha=0.25)
    ax1.legend(loc="lower left", fontsize=7.0, frameon=True, framealpha=0.92, ncol=1)

    # Right: Absolute NIR Mag vs Separation with M/L/T/WD bands
    ax2.axhspan(10.0, 12.2, color="#ffebcc", alpha=0.45, label="Mid-to-Late M Dwarfs (M5V–M8V)")
    ax2.axhspan(12.2, 15.5, color="#ffd6cc", alpha=0.45, label="L Dwarfs / Cool WDs (M9V–L8V)")
    ax2.axhspan(15.5, 19.0, color="#e6ccff", alpha=0.35, label="T Brown Dwarfs / Ultra-Cool WDs")

    for sid, short, col, m_ab in [
        (1075587083685415680, "107558... B (F158)", "#d62728", 19.672),
        (2126561870169807744, "212656... B (F146)", "#ff7f0e", 19.163),
        (2052057313011944960, "205205... B (F146)", "#e377c2", 18.703),
        (6857813318482913024, "685781... B (F106)", "#17becf", 21.393),
    ]:
        d = doss[sid]
        abs_m = m_ab - 5.0 * math.log10(d["dist_pc"] / 10.0)
        ax2.scatter(d["sep_arcsec"], abs_m, s=110, marker="*", color=col, edgecolor="black", lw=0.7, zorder=6, label=short)

    ax2.set_xlim(0.2, 3.4)
    ax2.set_ylim(18.0, 10.0)
    ax2.set_xlabel("Angular Separation $\\rho$ (arcsec)")
    ax2.set_ylabel("Companion Absolute NIR Mag $M_{\\rm AB}$")
    ax2.set_title("Tier 2 Companions in Absolute NIR Magnitude Space")
    ax2.grid(True, alpha=0.25)
    ax2.legend(loc="lower right", fontsize=7.0, frameon=True, framealpha=0.92)

    save_webp(fig, FIG_DIR / "fig4_dynamical_and_cmd_summary.webp")


def main():
    print("Generating 4 publication-grade WebP figures (<= 150 KB each)...")
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print("All 4 WebP figures generated in work/figures/")


if __name__ == "__main__":
    main()
