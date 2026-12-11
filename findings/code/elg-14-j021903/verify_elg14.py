#!/usr/bin/env python3
"""
Offline-Reproducible Verification Script for ELG-14 (elg-14-j021903)
Author: Farouk Elghamry (@pharaouk)
License: MIT

Independently recomputes all core physical diagnostics from frozen public-archive
data in `elg-14-j021903_bundle.json`, verifies catalog/literature clearance, prints a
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
BUNDLE = HERE / "data" / "elg-14-j021903_bundle.json"
if not BUNDLE.exists():
    BUNDLE = HERE / "elg-14-j021903_bundle.json"
OUT_FIG = HERE / "figures" / "elg14_verification_plate.png"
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

def main():
    b = json.loads(BUNDLE.read_text())
    s = b["summary"]
    sp = b["desi_spectrum"]
    lines_tbl = sp["lines"]
    # Recompute exact systemic redshift from the 6 high-SNR (>5 sigma) UV emission lines
    zs = [v["z_line"] for v in lines_tbl.values() if v["snr_int"] >= 5.0]
    z_med = float(np.median(zs))
    z_std = float(np.std(zs))
    # Recompute NVSS (1.4 GHz) -> VLASS (3.0 GHz) radio spectral index alpha
    f_nvss = float(s["radio"]["nvss_1p4ghz_mjy"])
    f_vlass = float(s["radio"]["vlass_3p0ghz_mjy"])
    alpha_r = math.log10(f_vlass / f_nvss) / math.log10(3.0 / 1.4)

    assert len(zs) >= 6 and abs(z_med - s["z_true"]) < 0.005
    assert abs(alpha_r - s["radio"]["alpha_rad"]) < 0.05
    assert all(v == 0 for v in s["catalog_shield"].values())

    print("=" * 78)
    print(f"VERIFICATION LEDGER: {b['designation']} — {b['name']}")
    print("=" * 78)
    print(f"Coords / IDs:     RA={s['ra_deg']:.5f}, Dec={s['dec_deg']:+.5f} | DESI {s['desi_targetid']}")
    print(f"Redrock Rescue:   Redrock z_wrong={s['z_redrock_wrong']} (zwarn={s['zwarn']}) -> True z={z_med:.5f} +/- {z_std:.5f} ({len(zs)} UV lines >= 5 sigma)")
    print(f"Steep CSS Radio:  NVSS 1.4 GHz={f_nvss:.2f} mJy -> VLASS 3.0 GHz={f_vlass:.2f} mJy | alpha={alpha_r:+.2f}")
    print(f"AllWISE Colors:   W1-W2={s['wise']['W1_W2']:+.3f} | W2-W3={s['wise']['W2_W3']:+.3f}")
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
    w, f = np.array(sp["wave_A"]), np.array(sp["flux_1e17"])
    ax.plot(w, f, color="#58a6ff", lw=1.4, label="DESI DR1 Spectrum")
    for lname, lv in lines_tbl.items():
        if lv["snr_int"] >= 5.0:
            ax.axvline(lv["lam_obs"], color="#f0883e", ls=":", lw=1.1, alpha=0.85)
            ax.text(lv["lam_obs"], np.nanpercentile(f, 98) * 0.92, lname.split("_")[0], rotation=90, va="top", ha="right", fontsize=7.8, color="#f0883e")
    ax.set_xlabel("Observed Wavelength (Å)"); ax.set_ylabel("Flux (10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹)")
    ax.set_title(f"B. DESI DR1 Spectrum — 6 UV Lines Locked at z = {z_med:.4f}", fontsize=10.2, fontweight="bold")
    ax.grid(True)

    ax = fig.add_subplot(gs[1, 0])
    freqs = [1.4, 3.0]
    fluxes = [f_nvss, f_vlass]
    ax.loglog(freqs, fluxes, "o-", ms=9, lw=2.2, color="#f85149", label=f"CSS Radio Power-Law (α = {alpha_r:+.2f})")
    ax.set_xlabel("Radio Frequency (GHz)"); ax.set_ylabel("Flux Density (mJy)")
    ax.set_title("C. Steep-Spectrum Radio Core (NVSS 1.4 → VLASS 3.0 GHz)", fontsize=10.2, fontweight="bold")
    ax.set_xlim(1.0, 4.5); ax.set_ylim(4.0, 35.0)
    ax.legend(fontsize=8.8); ax.grid(True, which="both")

    ax = fig.add_subplot(gs[1, 1])
    ax.axis("off")
    txt = [
        f"{b['designation']} — Offline Verification Summary",
        "-" * 44,
        f"DESI TARGETID:     {s['desi_targetid']}",
        f"Redrock Failure:   GALAXY z={s['z_redrock_wrong']} (zwarn={s['zwarn']})",
        f"True Redshift:     z = {z_med:.5f} +/- {z_std:.5f} ({len(zs)} lines)",
        f"NVSS -> VLASS:     {f_nvss:.2f} -> {f_vlass:.2f} mJy (alpha={alpha_r:+.2f})",
        f"AllWISE Colors:    W1-W2={s['wise']['W1_W2']:+.3f}, W2-W3={s['wise']['W2_W3']:+.3f}",
        f"Catalog Shield:    0 hits across {len(s['catalog_shield'])} archives",
        "",
        "STATUS: PASS (100% offline reproducible)",
    ]
    ax.text(0.05, 0.94, "\n".join(txt), va="top", family="monospace", fontsize=9.4,
            bbox=dict(boxstyle="round,pad=0.6", facecolor="#161b22", edgecolor="#3fb950", lw=1.4))
    fig.suptitle(f"{b['designation']}: {b['short_description']}", fontsize=11.8, fontweight="bold", y=0.98)
    fig.savefig(OUT_FIG, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Regenerated plate -> {OUT_FIG}")


if __name__ == "__main__":
    main()
