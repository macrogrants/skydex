#!/usr/bin/env python3
"""100% offline verification & 4-panel plate generator for ELG-25 & ELG-26 (batch_count: 2).

Author: Farouk Elghamry (@pharaouk)
Zero network access required. Reads only local frozen public archive bundle and catalog.csv.
"""
import csv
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
SLUG = "elg-25-j103239"
BUNDLE = HERE / "data" / f"{SLUG}_bundle.json"
if not BUNDLE.exists():
    BUNDLE = HERE / f"{SLUG}_bundle.json"
CATALOG = HERE / "data" / "catalog.csv"
if not CATALOG.exists():
    CATALOG = HERE / "catalog.csv"
OUT_FIG = HERE / "figures" / "elg25_26_verification_plate.png"


def load_cutout(fname):
    for cand in [
        HERE / "assets" / fname,
        HERE.parent.parent / "assets" / SLUG / fname,
    ]:
        if cand.exists():
            return Image.open(cand).convert("RGB")
    return None


def style_dark():
    plt.rcParams.update({
        "figure.facecolor": "#0d1117", "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d", "axes.labelcolor": "#e6edf3",
        "text.color": "#e6edf3", "xtick.color": "#8b949e",
        "ytick.color": "#8b949e", "grid.color": "#21262d",
        "grid.alpha": 0.7, "font.size": 9.2,
    })


def main():
    b = json.loads(BUNDLE.read_text())
    objs = b["objects"]
    assert len(objs) == 2 and b["batch_count"] == 2
    assert CATALOG.exists(), f"Missing {CATALOG}"
    with CATALOG.open() as f:
        csv_rows = list(csv.DictReader(f))
    assert len(csv_rows) == 2

    print("=" * 82)
    print(f"VERIFICATION LEDGER: {b['designation']} — {b['name']} (batch_count={b['batch_count']})")
    print("=" * 82)
    derived = []
    for o in objs:
        d_pc = 1000.0 / o["parallax"]
        plx_snr = o["parallax"] / o["parallax_error"]
        a_mag = math.hypot(o["a_ra"], o["a_dec"])
        a_err = math.hypot(o["a_ra_err"], o["a_dec_err"])
        j_mag = math.hypot(o["j_ra"], o["j_dec"])
        j_err = math.hypot(o["j_ra_err"], o["j_dec_err"])
        omega = j_mag / a_mag
        P_yr = 2.0 * math.pi / omega
        # DR3 -> DR4 PM delta (dt ~ 1.5 yr between J2016.0 and J2017.5)
        dpm_obs = math.hypot(o["pmra"] - o["dr3_pmra"], o["pmdec"] - o["dr3_pmdec"])
        dpm_pred = a_mag * 1.5
        # Single-star M_K check
        mk_obs = o["tmass"]["k_m"] - 5.0 * math.log10(d_pc) + 5.0
        assert abs(mk_obs - o["M_K_obs"]) < 0.05
        assert o["delta_M_K_overlum"] < 0.30, "Overluminous MS binary risk!"
        assert o["significance"] > 400 and o["ruwe"] < 1.05 and o["tuwe"] < 1.05
        assert d_pc < 25.0
        derived.append((d_pc, plx_snr, a_mag, a_mag/a_err, j_mag, j_mag/j_err, P_yr, dpm_obs, dpm_pred, mk_obs))
        print(
            f"{o['designation']} ({o['simbad_name']}, Gaia DR4 {o['source_id']}): d={d_pc:.2f} pc ({plx_snr:.0f} sig) | "
            f"sig={o['significance']:.1f}, TUWE={o['tuwe']:.3f} | |a|={a_mag:.2f} mas/yr2 ({a_mag/a_err:.0f}s), "
            f"|j|={j_mag:.2f} mas/yr3 ({j_mag/j_err:.0f}s) | P_char={P_yr:.1f} yr | "
            f"dPM_obs={dpm_obs:.2f} vs a*1.5yr={dpm_pred:.2f} | dM_K={o['delta_M_K_overlum']:+.3f}m | "
            f"M2~{o['dark_M2_min_Mjup']:.1f} M_Jup @ {o['sep_arcsec']:.2f} arcsec"
        )
    assert all(v == 0 for v in b["catalog_shield"].values())
    print(f"Catalog Shield:    {len(b['catalog_shield'])}/{len(b['catalog_shield'])} archives CLEAR (0 prior hits)")
    print("=" * 82)

    style_dark()
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(14.8, 10.0), dpi=200)
    gs = gridspec.GridSpec(2, 2, wspace=0.26, hspace=0.32)

    # Panel A: Side-by-side SkyMapper DR4 cutouts of BOTH ELG-25 and ELG-26
    ax = fig.add_subplot(gs[0, 0])
    im25 = load_cutout("elg25_cutout.webp")
    im26 = load_cutout("elg26_cutout.webp")
    if im25 is not None and im26 is not None:
        w, h = im25.size
        im26_r = im26.resize((w, h))
        combo = Image.new("RGB", (w * 2 + 12, h), (13, 17, 23))
        combo.paste(im25, (0, 0))
        combo.paste(im26_r, (w + 12, 0))
        ax.imshow(combo)
        ax.text(w * 0.5, 28, "ELG-25 (24.7 pc)", color="#38bdf8", ha="center", fontweight="bold", fontsize=9.2,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#0d1117", alpha=0.8))
        ax.text(w * 1.5 + 12, 28, "ELG-26 (16.3 pc)", color="#fb923c", ha="center", fontweight="bold", fontsize=9.2,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#0d1117", alpha=0.8))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("A. SkyMapper DR4 Color Cutouts (43 arcsec each · N up, E left)", fontsize=9.8, fontweight="bold")

    # Panel B: Single-star M_K ridge vs Equal-Mass M+M Binary Track (BOTH stars plotted!)
    ax = fig.add_subplot(gs[0, 1])
    bprp_grid = np.linspace(3.2, 4.45, 100)
    # Empirical Pecaut & Mamajek (2013) / Mann+2019 single M-dwarf M_K(BP-RP) locus
    bprp_knots = np.array([3.00, 3.40, 3.868, 4.118, 4.45])
    mk_knots = np.array([7.42, 8.20, 9.097, 9.646, 10.42])
    mk_single = np.interp(bprp_grid, bprp_knots, mk_knots)
    mk_twin = mk_single - 0.7526
    ax.plot(bprp_grid, mk_single, color="#3fb950", lw=2.2, label="Single M-Dwarf M_K Ridge")
    ax.plot(bprp_grid, mk_twin, color="#f85149", lw=1.9, ls="--", label="Equal-Mass M+M Binary (-0.75 mag)")
    ax.fill_between(bprp_grid, mk_single - 0.30, mk_single + 0.30, color="#3fb950", alpha=0.12, label="Single-Star ±0.30 mag Band")
    cols = ["#38bdf8", "#fb923c"]
    for o, col in zip(objs, cols):
        ax.scatter([o["bp_rp"]], [o["M_K_obs"]], color=col, s=140, edgecolor="white", zorder=6,
                   label=f"{o['designation']} ({o['d_pc']} pc, ΔM_K={o['delta_M_K_overlum']:+.2f}m)")
    ax.invert_yaxis()
    ax.set_xlabel("Gaia BP - RP (mag)"); ax.set_ylabel("Absolute K_s Magnitude M_K (mag)")
    ax.set_title("B. Single-Star M_K Ridge Rules Out Bright Equal-Mass M+M Pairs", fontsize=9.8, fontweight="bold")
    ax.legend(fontsize=7.8, loc="lower left"); ax.grid(True)

    # Panel C: DR3 -> DR4 Proper-Motion Shift vs JerkColour Acceleration Prediction (BOTH stars!)
    ax = fig.add_subplot(gs[1, 0])
    dt = np.linspace(-2.0, 2.8, 100)
    ax.axvspan(2015.85, 2016.35, color="#8b949e", alpha=0.14, label="DR3 Effective Scan-Law Mean Epoch (~2016.0-2016.3)")
    for o, drv, col in zip(objs, derived, cols):
        a_mag, j_mag = drv[2], drv[4]
        v_shift = np.hypot(o["a_ra"]*dt + 0.5*o["j_ra"]*dt**2, o["a_dec"]*dt + 0.5*o["j_dec"]*dt**2)
        ax.plot(2017.5 + dt, v_shift, color=col, lw=2.2, label=f"{o['designation']} DR4 JerkColour (|a|={a_mag:.1f}, |j|={j_mag:.1f})")
        # Compute 2D vector alignment between obs (DR3-DR4) and JerkColour prediction at t=2016.2
        obs_dx, obs_dy = o["dr3_pmra"] - o["pmra"], o["dr3_pmdec"] - o["pmdec"]
        dt_eff = -1.30
        pr_dx = o["a_ra"]*dt_eff + 0.5*o["j_ra"]*dt_eff**2
        pr_dy = o["a_dec"]*dt_eff + 0.5*o["j_dec"]*dt_eff**2
        cos_th = max(-1.0, min(1.0, (obs_dx*pr_dx + obs_dy*pr_dy) / (math.hypot(obs_dx, obs_dy)*math.hypot(pr_dx, pr_dy))))
        ang_deg = math.degrees(math.acos(cos_th))
        ax.errorbar([2016.15], [drv[7]], xerr=[0.20], fmt="D", color=col, ms=7.5, markeredgecolor="white",
                    capsize=3, lw=1.4, zorder=6,
                    label=f"{o['designation']} Obs |Δμ(DR3→DR4)|={drv[7]:.1f} mas/yr (vec Δθ={ang_deg:.1f}°)")
    ax.axvline(2017.5, color="#6e7681", ls=":", lw=1.1)
    ax.set_xlabel("Epoch (Year)"); ax.set_ylabel("|Δμ(t)| Relative to Gaia DR4 J2017.5 (mas yr⁻¹)")
    ax.set_title("C. Independent Gaia DR3→DR4 2D Proper-Motion Vector Lock", fontsize=9.8, fontweight="bold")
    ax.legend(fontsize=7.0, loc="upper right"); ax.grid(True)

    # Panel D: Batch Verification Summary
    ax = fig.add_subplot(gs[1, 1])
    ax.axis("off")
    o1, o2 = objs
    d1, d2 = derived
    lines = [
        "ELG-25 & ELG-26 — Batch Offline Verification (N = 2)",
        "-" * 50,
        f"ELG-25: {o1['simbad_name']} (Gaia DR4 {o1['source_id']})",
        f"  d = {d1[0]:.2f} pc ({d1[1]:.0f} sig) | M5.5V | sig = {o1['significance']:.1f}, TUWE = {o1['tuwe']:.3f}",
        f"  |a| = {d1[2]:.2f} mas/yr2, |j| = {d1[4]:.2f} mas/yr3 | P_char ~ {d1[6]:.1f} yr",
        f"  dM_K = {o1['delta_M_K_overlum']:+.3f}m | Dark M2 ~ {o1['dark_M2_min_Mjup']:.0f} M_Jup @ {o1['sep_arcsec']:.2f} arcsec",
        "",
        f"ELG-26: {o2['simbad_name']} (Gaia DR4 {o2['source_id']})",
        f"  d = {d2[0]:.2f} pc ({d2[1]:.0f} sig) | M6V   | sig = {o2['significance']:.1f}, TUWE = {o2['tuwe']:.3f}",
        f"  |a| = {d2[2]:.2f} mas/yr2, |j| = {d2[4]:.2f} mas/yr3 | P_char ~ {d2[6]:.1f} yr",
        f"  dM_K = {o2['delta_M_K_overlum']:+.3f}m | Dark M2 ~ {o2['dark_M2_min_Mjup']:.0f} M_Jup @ {o2['sep_arcsec']:.2f} arcsec",
        "",
        f"Catalog Shield: 0 hits across {len(b['catalog_shield'])} archives | catalog.csv OK",
        "STATUS: PASS (100% offline reproducible)",
    ]
    ax.text(0.03, 0.96, "\n".join(lines), va="top", family="monospace", fontsize=8.6,
            bbox=dict(boxstyle="round,pad=0.6", facecolor="#161b22", edgecolor="#3fb950", lw=1.4))
    fig.suptitle("ELG-25 & ELG-26: Two <25 pc Gaia DR4 JerkColour Dark Substellar Companion Systems", fontsize=11.4, fontweight="bold", y=0.98)
    fig.savefig(OUT_FIG, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Regenerated plate -> {OUT_FIG}")


if __name__ == "__main__":
    main()
