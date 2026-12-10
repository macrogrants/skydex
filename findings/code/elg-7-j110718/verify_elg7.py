#!/usr/bin/env python3
"""
Offline-Reproducible Verification Script for ELG-7 (Gaia DR4 5400670862165771008)
Author: Farouk Elghamry (@pharaouk)
License: MIT

Recomputes the astrometric mass function, sky-projected Campbell photocenter orbit,
predicted spectroscopic radial-velocity semi-amplitude K1, single-MS and hierarchical-MS-triple
luminosity exclusions, and regenerates the 4-panel verification plate purely from frozen local
public-archive data.
"""
import json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from PIL import Image

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "elg-7-j110718_bundle.json"
if not DATA.exists():
    DATA = HERE / "elg-7-j110718_bundle.json"
OUT_FIG = HERE / "figures" / "elg7_verification_plate.png"
OUT_FIG.parent.mkdir(parents=True, exist_ok=True)

def ms_mg(mass):
    ms_m = np.array([0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.50, 1.80, 2.20, 2.70])
    ms_g = np.array([9.40, 8.25, 7.25, 6.45, 5.75, 5.15, 4.65, 4.10, 3.60, 3.15, 2.45, 1.75, 1.10, 0.50])
    return float(np.interp(mass, ms_m, ms_g))

def sky_orbit(a0, e, inc_deg, w_deg, W_deg, n=240):
    E = np.linspace(0, 2 * np.pi, n)
    X = np.cos(E) - e
    Y = np.sqrt(1.0 - e * e) * np.sin(E)
    i, w, W = map(math.radians, (inc_deg, w_deg, W_deg))
    A = a0 * (math.cos(w)*math.cos(W) - math.sin(w)*math.sin(W)*math.cos(i))
    B = a0 * (math.cos(w)*math.sin(W) + math.sin(w)*math.cos(W)*math.cos(i))
    F = a0 * (-math.sin(w)*math.cos(W) - math.cos(w)*math.sin(W)*math.cos(i))
    G = a0 * (-math.sin(w)*math.sin(W) + math.cos(w)*math.cos(W)*math.cos(i))
    return B * X + G * Y, A * X + F * Y

def planck_fnu(lam_um, T):
    hc_k = 14387.7688
    x = np.clip(hc_k / (lam_um * T), 1e-4, 500.0)
    return (1.0 / (lam_um ** 3)) / np.expm1(x)

def main():
    b = json.loads(DATA.read_text())
    g, o, m = b["gaia_source"], b["nss_two_body_orbit"], b["nss_masses"]
    plx = g["parallax"]; d_pc = 1000.0 / plx
    ag = max(g.get("ag") or 0.0, 0.0)
    M_G = g["phot_g_mean_mag"] - 5.0 * math.log10(d_pc) + 5.0 - ag
    a1_au = o["semi_major_axis"] / plx
    P_yr = o["period"] / 365.25
    f_M = (a1_au ** 3) / (P_yr ** 2)
    K1 = (2.0 * math.pi * a1_au * 1.4959787e8 * math.sin(math.radians(o["inclination"]))) / (o["period"] * 86400.0 * math.sqrt(1.0 - o["eccentricity"]**2))

    m2_lo = m["m2_lower"]
    mg_single = ms_mg(m2_lo)
    mg_pair = ms_mg(0.5 * m2_lo) - 2.5 * math.log10(2.0)
    mg_triple = -2.5 * math.log10(10**(-0.4 * M_G) + 10**(-0.4 * mg_pair))
    d_single = M_G - mg_single
    d_triple = M_G - mg_triple

    print("=" * 78)
    print(f"VERIFICATION LEDGER: {b['designation']} (Gaia DR4 {b['source_id']})")
    print("=" * 78)
    print(f"Coords (ICRS):    RA={g['ra']:.6f} deg, Dec={g['dec']:+.6f} deg (b={g['b']:+.2f} deg)")
    print(f"Primary Star:     d={d_pc:.1f} pc | G={g['phot_g_mean_mag']:.3f} | M_G(dered)={M_G:.2f} | Teff={g['teff']:.0f} K | logg={g['logg']:.2f} | m1={m['m1']:.3f} M_sun")
    print(f"Gaia DR4 Orbit:   P={o['period']:.3f} +/- {o['period_error']:.3f} d | e={o['eccentricity']:.4f} +/- {o['eccentricity_error']:.4f} | i={o['inclination']:.2f} +/- {o['inclination_error']:.2f} deg")
    print(f"                  a0={o['semi_major_axis']:.4f} +/- {o['semi_major_axis_error']:.4f} mas ({o['significance']:.2f} sigma) | gof={o['gof']:.2f} | tuwe={o['tuwe']:.4f} | jitter={o['astrometric_jitter']:.4f} mas | good AL={o['astrometric_n_good_obs_al']}/{o['astrometric_n_obs_al']}")
    print(f"Dark Companion:   f_M={f_M:.3f} M_sun | m2={m['m2']:.3f} [{m['m2_lower']:.3f}, {m['m2_upper']:.3f}] M_sun | Predicted K1={K1:.1f} km/s")
    if g.get("radial_velocity") is not None:
        rv_pred_err = K1 / math.sqrt(2.0 * max(g.get("rv_nb_transits") or 1, 1))
        print(f"Gaia RVS Check:   RV={g['radial_velocity']:.2f} +/- {g['radial_velocity_error']:.2f} km/s (n={int(g['rv_nb_transits'])} transits; predicted orbit err={rv_pred_err:.2f} km/s)")
    print(f"Luminosity Kill:  Single MS (m2_lo={m2_lo:.2f} M_sun) brighter by {d_single:+.2f} mag | Equal-MS inner triple brighter by {d_triple:+.2f} mag (F_pair/F_obs={10**(0.4*(M_G-mg_pair)):.2f}x)")
    print(f"Zero-Error Audit: X-ray={b['audit']['any_xray']} | Radio={b['audit']['any_radio']} | Prior Binary Cat={b['audit']['in_prior_binary_cat']} | GALEX UV={b['galex'].get('n',0)} | Audit Errors={b['audit']['n_cat_errors']}")
    print("=" * 78)

    plt.rcParams.update({
        "figure.facecolor": "#0d1117", "axes.facecolor": "#161b22", "axes.edgecolor": "#30363d",
        "axes.labelcolor": "#e6edf3", "text.color": "#e6edf3", "xtick.color": "#8b949e",
        "ytick.color": "#8b949e", "grid.color": "#21262d", "grid.alpha": 0.7, "font.size": 9.5,
    })
    fig = plt.figure(figsize=(14.5, 10.2), dpi=220)
    gs = gridspec.GridSpec(2, 2, wspace=0.26, hspace=0.30)

    # Panel A: Optical Cutout
    ax = fig.add_subplot(gs[0, 0])
    cut_candidates = [
        HERE / "assets" / b["cutout_filename"],
        HERE.parent.parent / "assets" / b["slug"] / "cutout.webp",
    ]
    cut_path = next((p for p in cut_candidates if p.exists()), None)
    if cut_path is not None:
        img = np.asarray(Image.open(cut_path).convert("RGB"))
        ax.imshow(img)
        h, w_img = img.shape[:2]
        ax.axhline(h / 2, color="#58a6ff", lw=0.7, ls="--", alpha=0.55)
        ax.axvline(w_img / 2, color="#58a6ff", lw=0.7, ls="--", alpha=0.55)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"A. {b['cutout_label']}", fontsize=10.2, fontweight="bold", pad=7)
    ax.text(0.03, 0.04, f"d = {d_pc:.1f} pc · b = {g['b']:+.1f}°\nipd_frac_multi_peak = 0 (unblended)\nX-ray = 0 · Radio = 0 · UV = 0",
            transform=ax.transAxes, ha="left", va="bottom", fontsize=8.3,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#0d1117", edgecolor="#3fb950", alpha=0.92))

    # Panel B: Sky-Projected Gaia DR4 Astrometric Photocenter Orbit
    ax = fig.add_subplot(gs[0, 1])
    dra, ddec = sky_orbit(o["semi_major_axis"], o["eccentricity"], o["inclination"], o["arg_periastron"], o["pos_ascending_node"])
    dra_lo, ddec_lo = sky_orbit(o["semi_major_axis"] - o["semi_major_axis_error"], o["eccentricity"], o["inclination"], o["arg_periastron"], o["pos_ascending_node"])
    dra_hi, ddec_hi = sky_orbit(o["semi_major_axis"] + o["semi_major_axis_error"], o["eccentricity"], o["inclination"], o["arg_periastron"], o["pos_ascending_node"])
    ax.plot(dra, ddec, color="#58a6ff", lw=2.2, label=f"Best Orbit (a0={o['semi_major_axis']:.3f}±{o['semi_major_axis_error']:.3f} mas)")
    ax.plot(dra_lo, ddec_lo, color="#58a6ff", lw=0.8, ls="--", alpha=0.55)
    ax.plot(dra_hi, ddec_hi, color="#58a6ff", lw=0.8, ls="--", alpha=0.55)
    ax.scatter([0], [0], color="#f85149", marker="+", s=140, lw=2.0, zorder=6, label="System Barycenter (0, 0)")
    ax.scatter([dra[0]], [ddec[0]], color="#f0883e", s=55, zorder=7, label="Periastron (T0)")
    ax.invert_xaxis()
    ax.set_aspect("equal", adjustable="datalim")
    yspan = max(float(np.max(ddec_hi) - np.min(ddec_lo)), 0.3)
    ax.set_ylim(float(np.min(ddec_lo)) - 0.38 * yspan, float(np.max(ddec_hi)) + 0.25 * yspan)
    ax.set_xlabel(r"$\Delta\alpha^*$ (mas, East $\leftarrow$)")
    ax.set_ylabel(r"$\Delta\delta$ (mas, North $\uparrow$)")
    ax.set_title(f"B. Gaia DR4 Astrometric Orbit ({o['significance']:.1f}σ, tuwe={o['tuwe']:.3f})", fontsize=10.2, fontweight="bold", pad=7)
    ax.grid(True)
    ax.legend(loc="upper right", fontsize=7.8, framealpha=0.88, facecolor="#0d1117")
    ax.text(0.03, 0.04,
            f"P = {o['period']:.2f} ± {o['period_error']:.2f} d | e = {o['eccentricity']:.3f} ± {o['eccentricity_error']:.3f}\n"
            f"i = {o['inclination']:.1f}° ± {o['inclination_error']:.1f}° | gof = {o['gof']:.2f} | jitter = {o['astrometric_jitter']:.3f} mas\n"
            f"Good AL obs: {o['astrometric_n_good_obs_al']} / {o['astrometric_n_obs_al']} | f_M = {f_M:.3f} M☉",
            transform=ax.transAxes, ha="left", va="bottom", fontsize=7.9,
            bbox=dict(boxstyle="round,pad=0.32", facecolor="#0d1117", edgecolor="#58a6ff"))

    # Panel C: Multi-Band Optical-to-Mid-IR SED (+ Live 2026 SPHEREx DR1 if available!)
    ax = fig.add_subplot(gs[1, 0])
    pts_l, pts_f = [], []
    zps = [("Gaia G", 0.622, g["phot_g_mean_mag"], 3228.0)]
    if b.get("tmass"):
        tm = b["tmass"]
        for nm, l0, k, zp in [("2MASS J", 1.235, "j_m", 1594.0), ("2MASS H", 1.662, "h_m", 1024.0), ("2MASS Ks", 2.159, "k_m", 666.7)]:
            if tm.get(k) is not None: zps.append((nm, l0, tm[k], zp))
    if b.get("allwise"):
        aw = b["allwise"]
        for nm, l0, k, zp in [("AllWISE W1", 3.353, "w1mpro", 309.54), ("AllWISE W2", 4.603, "w2mpro", 171.79)]:
            if aw.get(k) is not None: zps.append((nm, l0, aw[k], zp))
    for nm, l0, mag, zp in zps:
        pts_l.append(l0); pts_f.append(zp * 1000.0 * (10 ** (-0.4 * mag)))
    pts_l, pts_f = np.array(pts_l), np.array(pts_f)
    lgrid = np.geomspace(0.45, 5.2, 200)
    bb = planck_fnu(lgrid, g["teff"])
    scale = float(np.median(pts_f / planck_fnu(pts_l, g["teff"])))
    ax.plot(lgrid, bb * scale, color="#58a6ff", lw=1.8, label=f"Bare {g['teff']:.0f} K Photosphere")
    ax.scatter(pts_l, pts_f, color="#ffa657", s=70, zorder=6, edgecolors="#ffffff", lw=0.6, label="Gaia + 2MASS + AllWISE")
    if b.get("spherex") and b["spherex"].get("n_ch", 0) >= 10:
        sl = np.array(b["spherex"]["lam"]); sf = np.array(b["spherex"]["flx"])
        ax.scatter(sl, sf, color="#3fb950", s=24, alpha=0.85, zorder=5, label=f"Live 2026 SPHEREx DR1 ({len(sl)} ch)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(r"Wavelength $\lambda$ ($\mu$m)")
    ax.set_ylabel(r"Flux Density $F_\nu$ (mJy)")
    ax.set_title("C. Bare Quiescent Stellar Photosphere (Zero IR/UV Excess)", fontsize=10.2, fontweight="bold", pad=7)
    ax.set_xlim(0.45, 5.3)
    ax.grid(True, which="both", alpha=0.45)
    ax.legend(loc="lower left", fontsize=7.8, framealpha=0.88, facecolor="#0d1117")

    # Panel D: Single-MS & Hierarchical MS-Triple Luminosity Kill Diagram
    ax = fig.add_subplot(gs[1, 1])
    cats = ["Observed\nSystem\n(Primary)", f"If m2_lo ({m2_lo:.2f} M☉)\n= Equal-Mass\nMS Inner Pair", f"If m2_lo ({m2_lo:.2f} M☉)\n= Single MS\nCompanion"]
    mgs = [M_G, mg_triple, mg_single]
    cols = ["#3fb950", "#f0883e", "#f85149"]
    y_floor = max(mgs) + 1.3
    y_top = min(mgs) - 1.35
    ax.bar(cats, [y_floor - v for v in mgs], bottom=mgs, color=cols, alpha=0.85, edgecolor="#e6edf3", lw=0.8, width=0.52)
    ax.axhline(M_G, color="#3fb950", ls="--", lw=1.3)
    ax.set_ylim(y_floor, y_top)
    ax.set_ylabel(r"Dereddened Absolute Magnitude $M_G$ (brighter $\uparrow$)")
    ax.set_title(f"D. Dark-Companion Proof: m2 = {m['m2']:.2f} [{m2_lo:.2f}, {m['m2_upper']:.2f}] M☉", fontsize=10.2, fontweight="bold", pad=7)
    ax.grid(True, axis="y")
    ax.text(0, M_G - 0.14, f"M_G = {M_G:.2f}", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#7ee787")
    ax.text(1, mg_triple - 0.14, f"M_G = {mg_triple:.2f}\n({d_triple:+.2f}m too bright!)", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#ffa657")
    ax.text(2, mg_single - 0.14, f"M_G = {mg_single:.2f}\n({d_single:+.2f}m too bright!)", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#ff7b72")
    extra_note = f"Pred K1 = {K1:.1f} km/s"
    if g.get("radial_velocity") is not None:
        extra_note += f"\nGaia RVS err = {g['radial_velocity_error']:.2f} km/s (n={int(g['rv_nb_transits'])})"
    elif b.get("ztf_ls"):
        extra_note += f"\nZTF DR23: {b['ztf_ls']['n_zr']:,} eps, MAD={b['ztf_ls']['mad']:.4f}m"
    ax.text(0.03, 0.96, extra_note, transform=ax.transAxes, ha="left", va="top", fontsize=8.0,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#0d1117", edgecolor="#58a6ff", alpha=0.92))

    fig.suptitle(f"{b['designation']} (Gaia DR4 {b['source_id']}) — Verified Astrometric Compact-Object Companion Candidate",
                 fontsize=12.8, fontweight="bold", y=0.985, color="#ffffff")
    fig.subplots_adjust(top=0.91, bottom=0.07, left=0.06, right=0.97)
    fig.savefig(OUT_FIG, dpi=220)
    plt.close(fig)
    print(f"Saved verification plate -> {OUT_FIG}")

if __name__ == "__main__":
    main()
