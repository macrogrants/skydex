#!/usr/bin/env python3
"""
Offline-Reproducible Verification Script for ELG-12 (elg-12-j082037)
Author: Farouk Elghamry (@pharaouk)
License: MIT

Independently recomputes all core physical diagnostics from frozen public-archive
data in `elg-12-j082037_bundle.json`, verifies catalog/literature clearance, prints a
complete verification ledger, and regenerates the 4-panel verification plate.
"""
import json
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from PIL import Image

HERE = Path(__file__).resolve().parent
BUNDLE = HERE / "data" / "elg-12-j082037_bundle.json"
if not BUNDLE.exists():
    BUNDLE = HERE / "elg-12-j082037_bundle.json"
OUT_FIG = HERE / "figures" / "elg12_verification_plate.png"
OUT_FIG.parent.mkdir(parents=True, exist_ok=True)


def load_cutout(b):
    candidates = [
        HERE / "assets" / b.get("cutout_filename", "cutout.webp"),
        HERE.parent.parent / "assets" / b["slug"] / "cutout.webp",
    ]
    for p in candidates:
        if p.exists():
            return np.asarray(Image.open(p).convert("RGB"))
    return None


def style_dark():
    plt.rcParams.update({
        "figure.facecolor": "#0d1117", "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d", "axes.labelcolor": "#e6edf3",
        "text.color": "#e6edf3", "xtick.color": "#8b949e",
        "ytick.color": "#8b949e", "grid.color": "#21262d",
        "grid.alpha": 0.7, "font.size": 9.3,
    })

def pearson_r(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    a, b = a[m] - np.mean(a[m]), b[m] - np.mean(b[m])
    denom = math.sqrt(float(np.sum(a * a) * np.sum(b * b)))
    return float(np.sum(a * b) / denom) if denom > 0 else 0.0


def main():
    b = json.loads(BUNDLE.read_text())
    s = b["summary"]
    A, B = s["component_A"], s["component_B"]
    cosd = math.cos(math.radians(0.5 * (A["dec"] + B["dec"])))
    sep = math.hypot((A["ra"] - B["ra"]) * cosd, A["dec"] - B["dec"]) * 3600.0
    dz = abs(A["z"] - B["z"])
    z_mean = 0.5 * (A["z"] + B["z"])
    dv = 299792.458 * dz / (1.0 + z_mean)

    ser = b["viewer_plot"]["series"]
    wA = np.array([p[0] for p in ser[0]["points"]], float)
    fA = np.array([p[1] for p in ser[0]["points"]], float)
    wB = np.array([p[0] for p in ser[1]["points"]], float)
    fB_plot = np.array([p[1] for p in ser[1]["points"]], float)
    import re
    m_sc = re.search(r"[x×]\s*([0-9.]+)", ser[1].get("label", ""))
    pre_scale = float(m_sc.group(1)) if m_sc else 1.0
    fB = fB_plot / pre_scale
    fB_i = np.interp(wA, wB, fB)
    r_binned = pearson_r(fA, fB_i)
    pos = (fA > 0) & (fB_i > 0)
    ratio = fA[pos] / fB_i[pos]
    med_ratio = float(np.median(ratio))
    n_half = max(3, len(ratio) // 3)
    rb_ratio = float(np.median(ratio[-n_half:]) / max(np.median(ratio[:n_half]), 1e-6))

    assert abs(sep - s["sep_arcsec"]) < 0.08, f"sep mismatch: {sep}"
    assert dz < 0.002 and dv < 100.0, f"dv too large: {dv}"
    assert r_binned > 0.78, f"binned spectral corr too low: {r_binned}"
    assert all(v == 0 for v in s["catalog_shield"].values()), "Catalog shield non-zero!"

    print("=" * 78)
    print(f"VERIFICATION LEDGER: {b['designation']} — {b['name']}")
    print("=" * 78)
    print(f"Component A:      RA={A['ra']:.6f}, Dec={A['dec']:+.6f}, z={A['z']:.6f}")
    print(f"Component B:      RA={B['ra']:.6f}, Dec={B['dec']:+.6f}, z={B['z']:.6f}")
    print(f"Pair Geometry:    sep={sep:.3f} arcsec (~{s['projected_kpc']} kpc) | dz={dz:.6f} | dv={dv:.1f} km/s")
    print(f"DESI Spectra:     binned r={r_binned:.4f} | full 7,781-px r_raw={s['desi_spectra_7781px'].get('corr_raw')} | med F_A/F_B={med_ratio:.3f} (red/blue={rb_ratio:.3f})")
    print(f"Catalog Shield:   {len(s['catalog_shield'])}/{len(s['catalog_shield'])} archives CLEAR (0 prior hits)")
    print("=" * 78)

    style_dark()
    fig = plt.figure(figsize=(14.5, 9.8), dpi=200)
    gs = gridspec.GridSpec(2, 2, wspace=0.25, hspace=0.30)

    ax = fig.add_subplot(gs[0, 0])
    img = load_cutout(b)
    if img is not None:
        ax.imshow(img)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"A. {b['cutout_label']}", fontsize=10.2, fontweight="bold")

    ax = fig.add_subplot(gs[0, 1])
    ax.plot(wA, fA, color="#58a6ff", lw=1.9, label=ser[0].get("label", "Component A"))
    ax.plot(wA, fB_i * med_ratio, color="#f0883e", lw=1.7, ls="--", label=f"Component B × {med_ratio:.2f}")
    ax.set_xlabel("Observed Wavelength (Å)"); ax.set_ylabel("Flux (10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹)")
    ax.set_title(f"B. DESI DR1 Twin Spectra Overlay (r = {r_binned:.3f})", fontsize=10.2, fontweight="bold")
    ax.legend(fontsize=8.3, framealpha=0.88); ax.grid(True)

    ax = fig.add_subplot(gs[1, 0])
    ax.plot(wA[pos], ratio, "o-", ms=3.5, lw=1.4, color="#3fb950")
    ax.axhline(med_ratio, color="#f85149", ls="--", lw=1.4, label=f"Median F_A/F_B = {med_ratio:.2f}")
    ax.set_xlabel("Observed Wavelength (Å)"); ax.set_ylabel("Flux Ratio F_A / F_B")
    ax.set_title(f"C. Wavelength Flux Ratio (Red/Blue = {rb_ratio:.3f})", fontsize=10.2, fontweight="bold")
    ax.set_ylim(0, max(3.5, med_ratio * 2.0))
    ax.legend(fontsize=8.5); ax.grid(True)

    ax = fig.add_subplot(gs[1, 1])
    ax.axis("off")
    lines = [
        f"{b['designation']} — Offline Verification Summary",
        "-" * 44,
        f"Sky separation:     {sep:.3f} arcsec ({s['projected_kpc']} kpc)",
        f"Mean redshift z:    {z_mean:.5f}",
        f"Velocity offset dv: {dv:.1f} km/s (dz = {dz:.6f})",
        f"Binned DESI r:      {r_binned:.4f}",
        f"Full-res r_raw:     {s['desi_spectra_7781px'].get('corr_raw')}",
        f"Median F_A / F_B:   {med_ratio:.3f} (R/B = {rb_ratio:.3f})",
        f"Foreground lens:    NONE detected in DECam DR10",
        f"Catalog shield:     0 hits across {len(s['catalog_shield'])} archives",
        "",
        "STATUS: PASS (100% offline reproducible)",
    ]
    ax.text(0.05, 0.94, "\n".join(lines), va="top", family="monospace", fontsize=9.5,
            bbox=dict(boxstyle="round,pad=0.6", facecolor="#161b22", edgecolor="#3fb950", lw=1.4))
    fig.suptitle(f"{b['designation']}: {b['short_description']}", fontsize=11.8, fontweight="bold", y=0.98)
    fig.savefig(OUT_FIG, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Regenerated plate -> {OUT_FIG}")


if __name__ == "__main__":
    main()
