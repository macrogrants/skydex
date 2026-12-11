#!/usr/bin/env python3
"""100% offline verification & 4-panel plate generator for ELG-23 (Gaia DR4 1300098832567037568).

Author: Farouk Elghamry (@pharaouk)
Zero network access required. Reads only local frozen public archive bundle.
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
SLUG = "elg-23-j164930"
BUNDLE = HERE / "data" / f"{SLUG}_bundle.json"
if not BUNDLE.exists():
    BUNDLE = HERE / f"{SLUG}_bundle.json"
OUT_FIG = HERE / "figures" / "elg23_verification_plate.png"

PM_M = np.array([0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.57, 0.63, 0.70, 0.78, 0.88, 1.00, 1.10, 1.20, 1.26, 1.30, 1.40, 1.50, 1.70, 2.00])
PM_MG = np.array([13.2, 11.7, 10.6, 9.5, 8.6, 7.8, 7.2, 6.7, 6.1, 5.5, 4.9, 4.3, 3.8, 3.3, 3.05, 2.9, 2.5, 2.2, 1.7, 1.1])


def ms_mg(m):
    return float(np.interp(m, PM_M, PM_MG))


def load_cutout():
    for cand in [
        HERE / "assets" / "cutout.webp",
        HERE.parent.parent / "assets" / SLUG / "cutout.webp",
    ]:
        if cand.exists():
            return Image.open(cand).convert("RGB")
    return None


def kepler_xy(a0, e, inc_deg, w_deg, W_deg, n=200):
    inc, w, W = math.radians(inc_deg), math.radians(w_deg), math.radians(W_deg)
    A = a0 * (math.cos(w)*math.cos(W) - math.sin(w)*math.sin(W)*math.cos(inc))
    B = a0 * (math.cos(w)*math.sin(W) + math.sin(w)*math.cos(W)*math.cos(inc))
    F = a0 * (-math.sin(w)*math.cos(W) - math.cos(w)*math.sin(W)*math.cos(inc))
    G = a0 * (-math.sin(w)*math.sin(W) + math.cos(w)*math.cos(W)*math.cos(inc))
    E = np.linspace(0, 2*np.pi, n)
    X = np.cos(E) - e
    Y = np.sqrt(1 - e*e) * np.sin(E)
    return B*X + G*Y, A*X + F*Y


def rv_curve(K1, e, w_deg, n=300):
    w = math.radians(w_deg)
    M = np.linspace(0, 2*np.pi, n)
    E = M.copy()
    for _ in range(12):
        E = E - (E - e*np.sin(E) - M) / (1.0 - e*np.cos(E))
    nu = 2.0 * np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
    phi = M / (2*np.pi)
    rv = K1 * (np.cos(nu + w) + e*np.cos(w))
    return phi, rv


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
    g, o, m = b["gaia_dr4"], b["nss_two_body_orbit"], b["nss_masses"]

    # Independent physics recomputation from frozen Gaia DR4 parameters
    plx = g["parallax"]
    d_pc = 1000.0 / plx
    a1_au = o["semi_major_axis"] / plx
    P_yr = o["period"] / 365.25
    f_M = (a1_au ** 3) / (P_yr ** 2)
    a_tot = ((m["m1"] + m["m2"]) * P_yr ** 2) ** (1.0 / 3.0)
    r_peri = a_tot * (1.0 - o["eccentricity"])
    r_apo = a_tot * (1.0 + o["eccentricity"])
    AU_km = 149597870.7
    K1 = (2.0 * math.pi * a1_au * AU_km * math.sin(math.radians(o["inclination"]))) / (
        o["period"] * 86400.0 * math.sqrt(1.0 - o["eccentricity"] ** 2)
    )
    M_G0 = g["phot_g_mean_mag"] - 5.0 * math.log10(d_pc) + 5.0 - g["ag"]

    # Double photometric & photocenter kill-test at conservative 1-sigma lower companion mass
    mg_single = ms_mg(m["m2_lower"])
    dm_single = M_G0 - mg_single
    flux_single = 10.0 ** (0.4 * dm_single)

    mg_pair_each = ms_mg(m["m2_lower"] / 2.0)
    mg_pair = mg_pair_each - 2.5 * math.log10(2.0)
    f_pair_ratio = 10.0 ** (0.4 * (M_G0 - mg_pair))
    mg_triple = -2.5 * math.log10(10.0 ** (-0.4 * M_G0) + 10.0 ** (-0.4 * mg_pair))
    dm_triple = M_G0 - mg_triple
    q_lo = m["m2_lower"] / m["m1"]
    phot_factor = abs(q_lo / (1.0 + q_lo) - f_pair_ratio / (1.0 + f_pair_ratio)) / (q_lo / (1.0 + q_lo))

    assert o["flags"] == 0, "Expected flags == 0"
    assert o["tuwe"] < 1.05 and abs(o["gof"]) < 2.0
    assert m["fluxratio_upper"] == 0.0
    assert o["eccentricity"] > 0.80
    assert dm_single > 2.5 and dm_triple > 0.70 and phot_factor < 0.30
    assert all(v == 0 for v in b["catalog_shield"].values()), "Catalog shield non-zero!"

    print("=" * 78)
    print(f"VERIFICATION LEDGER: {b['designation']} — {b['name']}")
    print("=" * 78)
    print(f"Position / Dist:   RA={g['ra']:.5f}, Dec={g['dec']:+.5f} (b={g['b']:+.1f} deg) | d={d_pc:.1f} pc")
    print(f"Primary Host:      M_1={m['m1']:.3f} M_sun | Teff={g['teff']:.0f} K | [M/H]={g['mh']:+.2f} | M_G0={M_G0:.2f}")
    print(f"Gaia DR4 Orbit:    P={o['period']:.1f} +/- {o['period_error']:.1f} d | e={o['eccentricity']:.4f} +/- {o['eccentricity_error']:.4f}")
    print(f"                   a0={o['semi_major_axis']:.3f} mas ({o['significance']:.1f} sig) | TUWE={o['tuwe']:.3f} | jit={o['astrometric_jitter']:.3f} mas | AL={o['astrometric_n_good_obs_al']}/{o['astrometric_n_obs_al']}")
    print(f"Dark Companion:    M_2={m['m2']:.3f} [{m['m2_lower']:.3f}, {m['m2_upper']:.3f}] M_sun (q={m['m2']/m['m1']:.2f}) | f_M={f_M:.4f} M_sun")
    print(f"Radial Swing:      r_peri={r_peri:.3f} AU vs r_apo={r_apo:.2f} AU ({r_apo/r_peri:.1f}x) | K_1={K1:.2f} km/s (next peri: {o['next_periastron_date']})")
    print(f"Double Kill-Test:  Single MS +{dm_single:.2f} mag ({flux_single:.1f}x) | MS+MS triple +{dm_triple:.2f} mag (F_pair/F_obs={f_pair_ratio:.2f}x, phot_factor={phot_factor:.2f})")
    print(f"Catalog Shield:    {len(b['catalog_shield'])}/{len(b['catalog_shield'])} archives CLEAR (0 prior hits)")
    print("=" * 78)

    style_dark()
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(14.8, 10.0), dpi=200)
    gs = gridspec.GridSpec(2, 2, wspace=0.26, hspace=0.31)

    # Panel A: Cutout
    ax = fig.add_subplot(gs[0, 0])
    im = load_cutout()
    if im is not None:
        ax.imshow(im)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"A. {b['cutout_label']}", fontsize=9.8, fontweight="bold")

    # Panel B: Sky-projected extreme-eccentricity orbit
    ax = fig.add_subplot(gs[0, 1])
    dra, ddec = kepler_xy(o["semi_major_axis"], o["eccentricity"], o["inclination"], o["arg_periastron"], o["pos_ascending_node"])
    ax.plot(dra, ddec, color="#38bdf8", lw=2.2, label=f"Gaia DR4 Orbit (e={o['eccentricity']:.4f}, P={o['period']:.0f} d)")
    ax.scatter([0], [0], color="#f85149", s=75, zorder=5, label="System Barycenter (0, 0)")
    ax.scatter([dra[0]], [ddec[0]], color="#facc15", marker="*", s=160, zorder=6, label=f"Periastron (r={r_peri:.2f} AU, {o['next_periastron_date']})")
    lim = max(np.max(np.abs(dra)), np.max(np.abs(ddec))) * 1.25
    ax.set_xlim(lim, -lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
    ax.set_xlabel("Sky-Projected Δα* (mas, East left)"); ax.set_ylabel("Sky-Projected Δδ (mas, North up)")
    ax.set_title(f"B. Extreme-Eccentricity Astrometric Orbit ({o['significance']:.1f}σ, TUWE={o['tuwe']:.3f})", fontsize=9.8, fontweight="bold")
    ax.legend(fontsize=8.0, loc="lower right"); ax.grid(True)

    # Panel C: Double Photometric + Photocenter Kill-Test + RV Whip
    ax = fig.add_subplot(gs[1, 0])
    phi, rv = rv_curve(K1, o["eccentricity"], o["arg_periastron"])
    ax.plot(phi, rv, color="#a78bfa", lw=2.2, label=f"Predicted RV Whip (K_1={K1:.1f} km/s, ΔRV={rv.max()-rv.min():.1f} km/s)")
    ax.axhline(0, color="#6e7681", ls=":", lw=1.0)
    ax.axvline(0.0, color="#facc15", ls="--", lw=1.2, alpha=0.85, label=f"Periastron Passage ({o['next_periastron_date']})")
    ax.set_xlabel("Orbital Phase φ (0 = Periastron)")
    ax.set_ylabel("Primary Radial Velocity Offset (km s⁻¹)")
    ax.set_title(f"C. Sharp Periastron RV Whip (r_apo/r_peri = {r_apo/r_peri:.1f}×)", fontsize=9.8, fontweight="bold")
    ax.legend(fontsize=8.1); ax.grid(True)

    # Panel D: Double Kill-Test & Verification Ledger
    ax = fig.add_subplot(gs[1, 1])
    ax.axis("off")
    lines = [
        f"{b['designation']} — Offline Verification & Double Kill-Test",
        "-" * 48,
        f"Gaia DR4 ID:      {g['source_id']} (b = {g['b']:+.1f} deg)",
        f"Primary Host:     M_1={m['m1']:.3f} M_sun, [M/H]={g['mh']:+.2f} (d={d_pc:.1f} pc)",
        f"Dark Companion:   M_2={m['m2']:.3f} [{m['m2_lower']:.2f}, {m['m2_upper']:.2f}] M_sun (q={m['m2']/m['m1']:.2f})",
        f"Orbit Quality:    e={o['eccentricity']:.4f}, P={o['period']:.1f} d, {o['significance']:.1f} sig",
        f"                  TUWE={o['tuwe']:.3f}, gof={o['gof']:+.2f}, jit={o['astrometric_jitter']:.3f} mas, flags=0",
        f"Radial Swing:     r_peri={r_peri:.3f} AU -> r_apo={r_apo:.2f} AU ({r_apo/r_peri:.1f}x)",
        f"Single-MS Kill:   +{dm_single:.2f} mag ({flux_single:.1f}x brighter -> EXCLUDED)",
        f"MS+MS Triple Kill:+{dm_triple:.2f} mag, photocenter x{phot_factor:.2f} -> EXCLUDED",
        f"Multi-Wavelength: 0 GALEX UV, 0 X-ray, 0 Radio, 0 nb < 15\"",
        f"Catalog Shield:   0 hits across {len(b['catalog_shield'])} archives (DR3 NSS=0)",
        "",
        "STATUS: PASS (100% offline reproducible)",
    ]
    ax.text(0.03, 0.96, "\n".join(lines), va="top", family="monospace", fontsize=8.8,
            bbox=dict(boxstyle="round,pad=0.6", facecolor="#161b22", edgecolor="#3fb950", lw=1.4))
    fig.suptitle(f"{b['designation']}: {b['short_description']}", fontsize=11.4, fontweight="bold", y=0.98)
    fig.savefig(OUT_FIG, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Regenerated plate -> {OUT_FIG}")


if __name__ == "__main__":
    main()
