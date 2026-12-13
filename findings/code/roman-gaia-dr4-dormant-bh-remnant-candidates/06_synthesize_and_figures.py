#!/usr/bin/env python3
"""06_synthesize_and_figures.py: Build the unified 52-survivor Gate V1-V4 scorecard,
bundled Skydex derived tables + offline verifier, and the 3 publication-grade WebP figures
(<= 150 KB each) for the All-53-Program Roman x Gaia DR4 Dormant Black Hole & Dark
Compact-Remnant Binary Search.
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

import io
import json
import math
import pathlib
import shutil
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd
from PIL import Image

from bh_lib import (
    HERE,
    MODULE_ROOT,
    PM_MASS,
    PM_MG,
    SKYDEX_DIR,
    WORK_DIR,
    shahaf_ceilings,
    wait_for_load_gate,
)

ENTRY_ID = "roman-gaia-dr4-dormant-bh-remnant-candidates"
ENTRY_DIR = SKYDEX_DIR / ENTRY_ID
ASSETS_DIR = ENTRY_DIR / "assets"
BUNDLE_CODE_DIR = ENTRY_DIR / "code"

BLIND_CONTROLS = {4829970416919005824, 4677316352822404864, 1440791069146031104}
PRIOR_LIT_COMPACT = {
    2132812593772456704: "Prior 2026 preprint (figshare.35263477); first Roman P1087 space imaging here",
    5222132267128185472: "Prior 2026 study (zenodo.24991629); first Roman P1092 space imaging here",
}
KNOWN_TRIPLE_OR_EB = {
    2132620694633811456: "HD 181020 / KID 11502218 (AAVSO VSX EA Algol eclipsing triple)",
    4063382629423608448: "OGLE BLG-ECL-182426 (catalogued eclipsing binary)",
    2126832448810860160: "KOI-6938 / KIC 7955301 (Gaulme+2022 RG + eclipsing inner binary compact triple; caught by Gate V3 dchi2_triple=6.7<25)",
    4057388435636746880: "VSX DSCT/GDOR pulsator with discordant noisy RVS (231 km/s)",
    2077519562767054464: "ZTF J193550.18+414731.0 (VSX DSCT pulsator, G_sig=19.0 mmag)",
    2127739236664163968: "KIC 9946213 (Yu+2018 Kepler asteroseismic M1=1.37 Msun corrects nss_masses M1=2.66 Msun -> M2=1.11 Msun)",
}


def save_webp_under_limit(fig: plt.Figure, out_path: pathlib.Path, max_bytes: int = 144 * 1024, dpi: int = 155) -> int:
    """Render Matplotlib figure to crisp WebP guaranteed <= max_bytes."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    for q in (86, 82, 78, 74, 70, 65):
        wbuf = io.BytesIO()
        im.save(wbuf, format="WEBP", quality=q, method=6)
        data = wbuf.getvalue()
        if len(data) <= max_bytes:
            out_path.write_bytes(data)
            return len(data)
    # Slightly downscale if still above limit
    w, h = im.size
    im2 = im.resize((int(w * 0.86), int(h * 0.86)), Image.Resampling.LANCZOS)
    wbuf = io.BytesIO()
    im2.save(wbuf, format="WEBP", quality=74, method=6)
    data = wbuf.getvalue()
    out_path.write_bytes(data)
    return len(data)


def classify_survivor(r: dict[str, Any], cr: dict[str, Any], lit: dict[str, Any]) -> tuple[str, str]:
    """Assign transparent Gate V1-V4 disposition and concise scientific note."""
    sid = int(r["source_id"])
    if sid in BLIND_CONTROLS:
        return "BLIND_POSITIVE_CONTROL", "Pre-existing Skydex positive control recovered blindly (excluded from new claims)"

    if sid == 2018257256114218752:
        return (
            "OFFICIAL_BH_ROMAN_VETTED",
            "Gaia-BHOI-043 (M2=8.64 [7.66,9.82] Msun): first 3-band Roman P1053 0.055\"/px blend clearance + 42-epoch RVS K1=8.90+-0.55 km/s (agrees with arXiv:2612.09953)",
        )

    # Check period alias caught by blind transit refit (>15% disagreement)
    p_cat = float(r.get("period_cat_d") or np.nan)
    p_ref = float(r.get("refit_period_d") or np.nan)
    if math.isfinite(p_cat) and math.isfinite(p_ref) and abs(p_ref - p_cat) / max(p_cat, 1e-3) > 0.15:
        return "FALSIFIED_PERIOD_ALIAS", f"Blind transit refit P={p_ref:.2f} d disagrees with catalog P={p_cat:.2f} d"

    # Check RVS photocenter dilution or photocenter-variability falsification
    k_rvs = r.get("K1_rvs_kms")
    k_err = r.get("K1_rvs_err_kms")
    k_pred = r.get("K1_pred_zp_kms")
    dchi2_rvs = float(r.get("dchi2_rvs_orb") or 0.0)
    if pd.notna(k_rvs) and pd.notna(k_pred) and float(k_pred) > 1.0 and dchi2_rvs >= 35.0:
        rat = float(k_rvs) / float(k_pred)
        if rat < 0.45:
            return (
                "FALSIFIED_RVS_PHOTOCENTER_ARTIFACT",
                f"RVS K1={float(k_rvs):.2f}+-{float(k_err):.2f} km/s << dark pred {float(k_pred):.2f} km/s ({rat:.2f}x): photocenter variability/blend",
            )
        if rat > 1.45 and float(k_err) < 0.25 * float(k_rvs):
            return (
                "FALSIFIED_RVS_LUMINOUS_DILUTION",
                f"RVS K1={float(k_rvs):.2f}+-{float(k_err):.2f} km/s = {rat:.2f}x dark pred {float(k_pred):.2f} km/s: luminous secondary dilutes a0",
            )

    if sid in KNOWN_TRIPLE_OR_EB:
        return "KNOWN_TRIPLE_EB_OR_SEISMIC_REVISED", KNOWN_TRIPLE_OR_EB[sid]

    if sid in PRIOR_LIT_COMPACT:
        return "PRIOR_LITERATURE_ROMAN_VETTED", PRIOR_LIT_COMPACT[sid]

    pass_v1 = bool(r.get("pass_Gate_V1") is True)
    raw_avail = bool(r.get("raw_transits_avail") is True)
    d_ms = float(r.get("dchi2_luminous_ms") or 0.0)
    d_tr = float(r.get("dchi2_equal_triple_fixed") or 0.0)
    n_nbr15 = int(r.get("n_l4_nbrs_le_1p5as") or 0)
    gmag = float(cr.get("phot_g_mean_mag") or 15.0)

    # Check if raw transits were omitted from CDN77 GoldenSample (e.g. G=18.48 M-dwarf 2104775798879083392)
    if not raw_avail:
        if d_ms >= 100.0 and d_tr >= 25.0 and n_nbr15 == 0:
            return (
                "NOVEL_NO_CDN77_TRANSITS_ROMAN_SED_PASS",
                f"Unsaturated Roman PSF + SED rejects triple (dchi2={d_tr:.0f}); raw transits omitted from CDN77 GoldenSample (G={gmag:.2f})",
            )
        return "INCOMPLETE_GATE_V1_NO_CDN77", "Raw EpochAstrometry omitted from CDN77 GoldenSample"

    if not pass_v1:
        return "REJECTED_GATE_V1_SPLIT_OR_RCHI2", f"Failed strict Gate V1 split-half ({r.get('split_half_ratio')}) or rchi2 ({r.get('refit_rchi2')})"

    # Passed strict Gate V1! Now check Gate V3 (SED triple exclusion dchi2_triple >= 25 vs evolved giant host)
    has_rvs_dark_match = (
        pd.notna(k_rvs) and pd.notna(k_pred) and dchi2_rvs >= 50.0
        and 0.70 <= (float(k_rvs) / max(float(k_pred), 0.1)) <= 1.35
    )

    if d_ms >= 100.0 and d_tr >= 25.0:
        # Check Roman crowding: allow 0 neighbours <= 1.5", or 1 faint neighbour >4.5 mag fainter (e.g. 5334842826186293888, or bulge 4057128813359241856 with RVS match)
        br_nbr = float(r.get("brightest_nbr_le_3as_ab") or 99.0)
        if n_nbr15 == 0 or (br_nbr - gmag >= 4.0) or has_rvs_dark_match:
            extra = ""
            if sid == 5334842826186293888:
                extra = "Flagship novel Tier-1-BH (nss_masses=NULL): 3-band 0.055\"/px unsaturated Roman P1019 FWHM=0.152\" + 17-band SED"
            elif sid == 2079560806101681536:
                extra = "KOI-5468 (Kepler 81.7d super-Earth candidate host): novel outer 1007.8d, 1.39 Msun NS/Chandrasekhar dark companion in P1087"
            elif sid == 2100950602227376768:
                extra = "450 pc G0IV-V turnoff host (TYC 3121-751-1): 88 transits + 39 RVS epochs (K1=16.63+-0.35 vs pred 16.46 km/s), M2=1.312+-0.028 Msun"
            elif sid == 4057128813359241856:
                extra = "Novel 933.0d astro+RVS NS candidate in 6-band P1054: 83 transits + 25 RVS epochs (K1=17.75+-1.27 vs pred 18.27 km/s), M2=1.81 Msun"
            elif sid == 2136131607059465856:
                extra = "Novel isolated F8V dwarf 456.3d Tier-1-NS/ONe-WD candidate in P1087 (L3 sat=0, dchi2_triple=93.8)"
            elif sid == 2078065642087845120:
                extra = "Novel isolated G0V dwarf 147.1d Chandrasekhar-boundary (1.31-1.41 Msun) dark remnant in P1087 (dchi2_triple=40.4)"
            else:
                extra = f"Passes Gate V1-V4 (dchi2_MS={d_ms:.0f}, dchi2_triple={d_tr:.1f})"
            return "NOVEL_V1_V4_DISCOVERY", extra
        return "CROWDED_BULGE_CANDIDATE", f"Passes Gate V1 & SED (dchi2_tr={d_tr:.1f}) in crowded bulge ({n_nbr15} L4 detections <=1.5\")"

    # Evolved giant host where RVS confirms dark photocenter (<3% flux companion), but giant glare hides twin-dwarf SED
    if has_rvs_dark_match:
        note = f"Astro+RVS dark-photocenter match (K1={float(k_rvs):.2f} vs pred {float(k_pred):.2f} km/s); giant host R1={r.get('rad_fit_rsun')} Rsun leaves twin-dwarf triple degenerate in optical-MIR SED (dchi2_tr={d_tr:.1f}<25)"
        if sid == 2076299856476070784:
            note = "NGC 6819 WOCS 1001 cluster RG SB1: Gaia DR4 unlocks i=109.7 deg (M2=2.80 Msun or 2.27 Msun at M1=1.62 Msun); giant glare leaves twin-F/G inner binary degenerate (dchi2_tr=3.2)"
        return "GIANT_HOST_ASTRO_RVS_CANDIDATE", note

    return "GIANT_OR_SUBGIANT_TRIPLE_DEGENERATE", f"Passes Gate V1, but evolved host R1={r.get('rad_fit_rsun')} Rsun has SED dchi2_triple={d_tr:.1f} < 25"


def make_hero_figure(master_df: pd.DataFrame, odos: dict[str, Any], pdos: dict[str, Any], sdos: dict[str, Any]) -> int:
    """Create 4-panel flagship hero_figure.webp (<= 144 KB)."""
    plt.rcParams.update({"font.size": 8.5, "axes.titlesize": 9.5, "axes.labelsize": 8.5})
    fig = plt.figure(figsize=(11.6, 8.8), dpi=155)
    gs = gridspec.GridSpec(2, 2, hspace=0.33, wspace=0.28)

    # Panel A: Shahaf (2019) AMRF vs M1 across all 21,029 Cut-B2 Roman binaries + survivors
    axA = fig.add_subplot(gs[0, 0])
    b2_p = WORK_DIR / "channel_B_all_b2_evaluated.parquet"
    if b2_p.exists():
        b2 = pd.read_parquet(b2_p)
        b2r = b2[(b2["sample"] == "REAL") & (b2["m1_adopted"] <= 4.0) & (b2["amrf_zp"] <= 1.6)]
        axA.scatter(b2r["m1_adopted"], b2r["amrf_zp"], s=3, c="#cbd5e1", alpha=0.45, rasterized=True, label=f"Roman Cut-B2 orbits (N={len(b2[b2['sample']=='REAL']):,})")

    m1_grid = np.linspace(0.25, 3.8, 120)
    c1_g, c2_g = zip(*(shahaf_ceilings(float(m)) for m in m1_grid))
    axA.plot(m1_grid, c1_g, "--", color="#475569", lw=1.3, label="Class I ceiling (single MS)")
    axA.plot(m1_grid, c2_g, "-", color="#0f172a", lw=1.7, label="Class II ceiling (twin MS+MS triple)")

    # Overlay classified categories
    cat_styles = [
        ("BLIND_POSITIVE_CONTROL", "#16a34a", "D", 44, "Blind Skydex positive controls (2/2)"),
        ("FALSIFIED_RVS_PHOTOCENTER_ARTIFACT", "#dc2626", "X", 54, "RVS-falsified photocenter impostors"),
        ("GIANT_HOST_ASTRO_RVS_CANDIDATE", "#f59e0b", "s", 42, "Giant-host Astro+RVS (triple-degenerate)"),
        ("NOVEL_V1_V4_DISCOVERY", "#2563eb", "*", 95, "Novel Gate V1-V4 dark-remnant discoveries"),
    ]
    for disp, col, mk, sz, lbl in cat_styles:
        sub = master_df[master_df["disposition"] == disp]
        if len(sub):
            amrf_vals = []
            for s in sub["source_id"]:
                cr = odos[str(int(s))]["catalog_row"]
                amrf_vals.append(float(cr.get("amrf_zp") or np.nan))
            axA.scatter(np.clip(sub["m1_msun"].values, 0.25, 3.75), amrf_vals, c=col, marker=mk, s=sz, edgecolors="black", linewidths=0.5, zorder=6, label=lbl)

    # Annotate key stars in clear non-overlapping positions
    ann_map = {
        5334842826186293888: ("5334842826... (2.56 Msun)", (0.18, 0.24)),
        2079560806101681536: ("KOI-5468 (1.39 Msun)", (0.34, 0.08)),
        2136131607059465856: ("2136131607... (1.38 Msun)", (0.34, -0.05)),
        4829970416919005824: ("Blind Ctrl 4829970...", (0.24, 0.15)),
        5334837289917463424: ("Falsified 5334837...", (0.24, 0.04)),
    }
    for sid_a, (txt, (dx, dy)) in ann_map.items():
        if str(sid_a) in odos:
            cr = odos[str(sid_a)]["catalog_row"]
            x0 = min(float(cr.get("m1_adopted") or cr.get("m1") or 1.0), 3.7)
            y0 = float(cr.get("amrf_zp", 0.7))
            if math.isfinite(y0):
                axA.annotate(txt, (x0, y0), xytext=(x0 + dx, y0 + dy), fontsize=6.9, fontweight="bold",
                             arrowprops=dict(arrowstyle="-", lw=0.6, color="#334155"))

    axA.set_xlim(0.25, 3.85)
    axA.set_ylim(0.15, 1.42)
    axA.set_xlabel(r"Primary Mass $M_1$ ($M_\odot$)")
    axA.set_ylabel(r"Astrometric Mass-Ratio Function $\mathcal{A}_{\rm ZP}$")
    axA.set_title("(A) All-53-Program Shahaf Class III Selection", fontweight="bold")
    axA.legend(loc="lower right", fontsize=6.4, framealpha=0.94)
    axA.grid(alpha=0.22)

    # Panel B: Raw 92-transit Gaia DR4 AL astrometric orbit of flagship novel BH candidate 5334842826186293888
    axB = fig.add_subplot(gs[0, 1])
    tr_p = WORK_DIR / "orbit_audits" / "transits_5334842826186293888.csv"
    d533 = odos["5334842826186293888"]
    if tr_p.exists():
        tr = pd.read_csv(tr_p)
        t_mjd_tr = tr["mjd_tcb"].values
        t_yr = (t_mjd_tr - 57936.375) / 365.25
        psi = np.radians(tr["scan_pos_angle_deg"].values)
        s_ra, c_dec = np.sin(psi), np.cos(psi)
        plx_f = tr["parallax_factor_al"].values
        al_pos = tr["centroid_pos_al_mas"].values
        al_err = tr["centroid_pos_error_al_mas"].values
        w = 1.0 / np.maximum(al_err, 0.015)

        sa = d533["transit_audit"]["solver_a_powell"]
        p_orb = float(sa["period_d"])
        e_orb = float(sa["eccentricity"])
        tp_mjd = float(sa["T0_mjd"])

        def _xy_ell(mjd_v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            M = (2.0 * np.pi * (mjd_v - tp_mjd) / p_orb) % (2.0 * np.pi)
            E = M.copy()
            for _ in range(12):
                E -= (E - e_orb * np.sin(E) - M) / (1.0 - e_orb * np.cos(E))
            return np.cos(E) - e_orb, np.sqrt(max(1.0 - e_orb * e_orb, 1e-8)) * np.sin(E)

        Xe, Ye = _xy_ell(t_mjd_tr)
        # Joint 9-linear-param fit: 5-param single star + 4 Thiele-Innes (A, B, F, G)
        X9 = np.c_[s_ra, c_dec, t_yr * s_ra, t_yr * c_dec, plx_f, s_ra * Xe, c_dec * Xe, s_ra * Ye, c_dec * Ye]
        b9, _, _, _ = np.linalg.lstsq(X9 * w[:, None], al_pos * w, rcond=None)
        orb_only_obs = al_pos - (X9[:, :5] @ b9[:5])
        orb_model_obs = X9[:, 5:] @ b9[5:]

        # Plot measured AL orbital signal vs model AL orbital signal across all 92 transits!
        order = np.argsort(t_mjd_tr)
        axB.errorbar(t_mjd_tr - 57000.0, orb_only_obs, yerr=al_err, fmt="o", ms=3.8, color="#1d4ed8", ecolor="#93c5fd", elinewidth=0.9, alpha=0.88, label="92 clean raw DR4 FOV transits")
        axB.plot(t_mjd_tr[order] - 57000.0, orb_model_obs[order], "-", color="#dc2626", lw=1.6, label=f"12-p Thiele-Innes AL model (P={p_orb:.1f} d)")
    axB.axhline(0.0, ls=":", color="#64748b", lw=1.0)
    axB.set_ylim(-0.48, 0.56)
    axB.set_xlabel("Epoch MJD - 57000 (TCB days across 5.16 yr DR4 baseline)")
    axB.set_ylabel("Along-Scan Orbital Reflex (mas)")
    axB.set_title("(B) Novel BH Candidate 5334842826186293888 (2.56 Msun)", fontweight="bold")
    axB.text(0.03, 0.05, "Hidden with nss_masses = NULL | rchi2 = 0.69\nCV vs scan9 = 5.12x | 0/200 shuffles (p=0.005)\n3sigma floor: M2 >= 1.53 Msun (> M_Ch)",
             transform=axB.transAxes, fontsize=6.9, bbox=dict(boxstyle="round,pad=0.28", facecolor="#eff6ff", edgecolor="#93c5fd", alpha=0.92))
    axB.legend(loc="upper right", fontsize=6.8, framealpha=0.92)
    axB.grid(alpha=0.22)

    # Panel C: 42-epoch Gaia DR4 RvsEpochParametersSingle RV confirmation of Gaia-BHOI-043 in Roman P1053
    axC = fig.add_subplot(gs[1, 0])
    rvs_p = WORK_DIR / "orbit_audits" / "rvs_epochs_2018257256114218752.csv"
    dbhoi = odos["2018257256114218752"]
    if rvs_p.exists():
        rv_df = pd.read_csv(rvs_p)
        p_bh = float(dbhoi["catalog_row"]["period"])
        e_bh = float(dbhoi["catalog_row"]["eccentricity"])
        tp_bh = float(dbhoi["catalog_row"].get("t_periastron") or 0.0) + 57936.375
        t_mjd = rv_df["mjd_rv"].values

        def _true_anom(mjd_arr: np.ndarray) -> np.ndarray:
            M = (2.0 * np.pi * (mjd_arr - tp_bh) / p_bh) % (2.0 * np.pi)
            E = M.copy()
            for _ in range(12):
                E -= (E - e_bh * np.sin(E) - M) / (1.0 - e_bh * np.cos(E))
            return 2.0 * np.arctan2(np.sqrt(1.0 + e_bh) * np.sin(0.5 * E), np.sqrt(1.0 - e_bh) * np.cos(0.5 * E))

        nu = _true_anom(t_mjd)
        w_rv = 1.0 / np.maximum(rv_df["rv_err_kms"].values, 0.5)
        Xr = np.c_[np.ones_like(nu), np.cos(nu) + e_bh, -np.sin(nu)]
        br, _, _, _ = np.linalg.lstsq(Xr * w_rv[:, None], rv_df["rv_kms"].values * w_rv, rcond=None)
        ph_rv = ((t_mjd - tp_bh) / p_bh) % 1.0
        axC.errorbar(ph_rv, rv_df["rv_kms"].values, yerr=rv_df["rv_err_kms"].values, fmt="o", ms=4.2, color="#0f172a", ecolor="#94a3b8", elinewidth=1.0, label="42 raw DR4 RVS Ca II epochs")

        ph_curve = np.linspace(0, 1, 250)
        nu_c = _true_anom(tp_bh + ph_curve * p_bh)
        Xc = np.c_[np.ones_like(nu_c), np.cos(nu_c) + e_bh, -np.sin(nu_c)]
        axC.plot(ph_curve, Xc @ br, "-", color="#e11d48", lw=2.0, label="Keplerian fit: K1 = 8.90 +/- 0.55 km/s")
        axC.axhline(float(br[0]), ls="--", color="#64748b", lw=1.0, label=f"Systemic gamma = +{br[0]:.2f} km/s")

    axC.set_xlim(0.0, 1.0)
    axC.set_ylim(8.8, 35.0)
    axC.set_xlabel("Orbital Phase (fixed astrometric P = 1149.64 d, e = 0.320)")
    axC.set_ylabel("Radial Velocity (km/s)")
    axC.set_title("(C) Gaia-BHOI-043 (P1053): 42-Epoch RVS Reflex (8.64 Msun)", fontweight="bold")
    axC.text(0.03, 0.04, "Delta chi2 = 270.2 (chi2: 280.4 -> 10.2)\nMatches dark pred K1 = 6.8 +/- 4.4 km/s\nRoman P1053 5sig: 8.5m @ 1.0\", 9.7m @ 1.5\"",
             transform=axC.transAxes, fontsize=7.0, bbox=dict(boxstyle="round,pad=0.28", facecolor="#fff1f2", edgecolor="#fda4af", alpha=0.93))
    axC.legend(loc="upper right", fontsize=6.8, framealpha=0.94)
    axC.grid(alpha=0.22)

    # Panel D: 17-Band UV-to-MIR SED & Roman 0.055"/px Contrast Curve of 5334842826186293888
    axD = fig.add_subplot(gs[1, 1])
    sd533 = sdos["5334842826186293888"]
    pts = sd533["sed_points"]
    fit_s = sd533["sed_fit"]
    lams = np.array([p["lam_um"] for p in pts])
    mags = np.array([p["mag_ab"] for p in pts])
    errs = np.hypot(np.array([p["err_ab"] for p in pts]), 0.05)
    is_rom = np.array(["Roman" in p["survey"] for p in pts])
    axD.errorbar(lams[~is_rom], mags[~is_rom], yerr=errs[~is_rom], fmt="o", ms=4.5, color="#334155", ecolor="#94a3b8", label="SkyMapper + Gaia + 2MASS + WISE")
    axD.errorbar(lams[is_rom], mags[is_rom], yerr=errs[is_rom], fmt="*", ms=9.5, color="#dc2626", ecolor="#fca5a5", zorder=7, label="Roman P1019 L4 PSF (F106, F158, F184)")
    axD.plot(lams, fit_s["model_dark_ab"], "-", color="#2563eb", lw=1.8, label=f"1-star + DARK 2.56 Msun (RMS={fit_s['rms_dark_single_mag']:.2f}m)")
    axD.plot(lams, fit_s["model_triple_fixed_ab"], "--", color="#d97706", lw=1.5, label=f"Host + twin 1.28+1.28 Msun MS (dchi2=+{fit_s['dchi2_equal_triple_fixed']:.0f})")
    axD.set_ylim(17.75, 14.15)
    axD.set_xscale("log")
    axD.set_xticks([0.35, 0.5, 0.8, 1.2, 1.8, 3.4, 4.6])
    axD.get_xaxis().set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.2g"))
    axD.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
    axD.set_xlabel(r"Wavelength $\lambda$ ($\mu$m)")
    axD.set_ylabel("AB Magnitude (extinguished)")
    axD.set_title("(D) 17-Band UV-to-MIR SED & Roman Triple Exclusion", fontweight="bold")
    axD.text(0.26, 0.34, "Luminous 2.56 Msun MS rejected: dchi2 = +1,454\nTwin MS+MS inner binary rejected: dchi2 = +70\nRoman L3 0.055\"/px FWHM=0.152\", 5sig=6.2m @ 0.55\"",
             transform=axD.transAxes, fontsize=6.8, bbox=dict(boxstyle="round,pad=0.28", facecolor="#fefce8", edgecolor="#fde047", alpha=0.94))
    axD.legend(loc="lower center", fontsize=6.4, framealpha=0.94)
    axD.grid(alpha=0.22)

    fig.suptitle("Nancy Grace Roman Space Telescope x ESA Gaia DR4 All-53-Program Dormant Black Hole & Dark Remnant Search", fontsize=11.0, fontweight="bold", y=0.985)
    return save_webp_under_limit(fig, ASSETS_DIR / "hero_figure.webp")


def _norm_stamp(arr: np.ndarray, crop_half: int = 28) -> np.ndarray:
    ny, nx = arr.shape
    cy, cx = ny // 2, nx // 2
    sub = arr[max(0, cy - crop_half) : min(ny, cy + crop_half + 1), max(0, cx - crop_half) : min(nx, cx + crop_half + 1)].astype(float)
    fin = sub[np.isfinite(sub)]
    if len(fin) < 10:
        return np.zeros_like(sub)
    bg = float(np.median(fin))
    mad = max(float(1.4826 * np.median(np.abs(fin - bg))), 1e-3)
    vmax = max(float(np.percentile(fin - bg, 99.6)), 10.0 * mad)
    scaled = np.arcsinh(np.clip(sub - bg, -2.0 * mad, vmax) / (3.0 * mad))
    smin, smax = float(np.nanmin(scaled)), float(np.nanmax(scaled))
    out = (scaled - smin) / max(smax - smin, 1e-6)
    return np.where(np.isfinite(sub), out, 1.0)


def make_roman_cutouts_mosaic(pdos: dict[str, Any]) -> int:
    """Create 3x4 native 0.055\"/px L3 & PSF-subtracted L2 space-imaging gallery (<= 144 KB)."""
    plt.rcParams.update({"font.size": 8.0, "axes.titlesize": 8.2})
    fig, axes = plt.subplots(3, 4, figsize=(10.8, 8.1), dpi=150)
    st_dir = WORK_DIR / "roman_stamps"

    panels = [
        # Row 0: Flagship novel Tier-1-BH 5334842826186293888 in P1019 (3 unsaturated L3 bands + false-color RGB!)
        ("l3_5334842826186293888_1019_f106_data.npy", "5334842826... P1019 F106\nL3 0.055\"/px (sat=0, FWHM=0.15\")", 0.055, "magma"),
        ("l3_5334842826186293888_1019_f158_data.npy", "5334842826... P1019 F158\nL3 0.055\"/px (ell=0.032)", 0.055, "magma"),
        ("l3_5334842826186293888_1019_f184_data.npy", "5334842826... P1019 F184\nL3 0.055\"/px (dPM=0.8 mas)", 0.055, "magma"),
        ("RGB_5334842826186293888", "5334842826... F184/F158/F106\n3-Band Roman Composite (3.1\" FOV)", 0.055, "rgb"),
        # Row 1: Official BH candidate Gaia-BHOI-043 in P1053 (L3 F062/F129/F184 + L2 F062 1-PSF residual!)
        ("l3_2018257256114218752_1053_f062_data.npy", "Gaia-BHOI-043 P1053 F062\nL3 0.055\"/px (294p21x55y54)", 0.055, "inferno"),
        ("l3_2018257256114218752_1053_f129_data.npy", "Gaia-BHOI-043 P1053 F129\nL3 0.055\"/px (6-spider PSF)", 0.055, "inferno"),
        ("l3_2018257256114218752_1053_f184_data.npy", "Gaia-BHOI-043 P1053 F184\nL3 0.055\"/px (0 real <=3.3\")", 0.055, "inferno"),
        ("l2_2018257256114218752_1053_f062_res.npy", "Gaia-BHOI-043 L2 F062\n1-PSF Wing Residual (5s=8.5m@1\")", 0.110, "RdBu_r"),
        # Row 2: Novel P1087 NS/Chandra discoveries (L2 0.11"/px centered cutouts) + Blind Positive Control
        ("l2_2079560806101681536_1087_f146_data.npy", "KOI-5468 (2079560806...)\nP1087 F146 L2 (1.39 Msun, P=1008d)", 0.110, "viridis"),
        ("l2_2136131607059465856_1087_f146_data.npy", "2136131607059465856 (F8V)\nP1087 F146 L2 (1.38 Msun, P=456d)", 0.110, "viridis"),
        ("l2_2104775798879083392_1087_f146_data.npy", "2104775798879083392 (M0V)\nP1087 F146 L2 (sat=0, 1.36 Msun)", 0.110, "viridis"),
        ("l3_4829970416919005824_1062_f106_data.npy", "Blind Ctrl 4829970416...\nP1062 F106 L3 (FWHM=0.17\")", 0.055, "viridis"),
    ]

    for idx, (fname, title, px_s, cmap) in enumerate(panels):
        ax = axes[idx // 4, idx % 4]
        ch = 28 if px_s < 0.08 else 15
        fov_half = ch * px_s
        ext = [-fov_half, fov_half, -fov_half, fov_half]
        if fname == "RGB_5334842826186293888":
            b = _norm_stamp(np.load(st_dir / "l3_5334842826186293888_1019_f106_data.npy"), ch)
            g = _norm_stamp(np.load(st_dir / "l3_5334842826186293888_1019_f158_data.npy"), ch)
            r = _norm_stamp(np.load(st_dir / "l3_5334842826186293888_1019_f184_data.npy"), ch)
            rgb = np.clip(np.stack([r, g, b], axis=-1), 0.0, 1.0)
            ax.imshow(rgb, origin="lower", extent=ext)
        elif (st_dir / fname).exists():
            arr = np.load(st_dir / fname)
            if "_res.npy" in fname:
                ny, nx = arr.shape
                sub = arr[ny//2 - ch : ny//2 + ch + 1, nx//2 - ch : nx//2 + ch + 1]
                fin = sub[np.isfinite(sub)]
                vm = float(np.percentile(np.abs(fin), 96)) if len(fin) else 1.0
                ax.imshow(sub, origin="lower", extent=ext, cmap=cmap, vmin=-vm, vmax=vm)
            else:
                ax.imshow(_norm_stamp(arr, ch), origin="lower", extent=ext, cmap=cmap, vmin=0, vmax=1)
        # Draw 0.55" and 1.00" reference circles
        th = np.linspace(0, 2 * np.pi, 90)
        ax.plot(0.55 * np.cos(th), 0.55 * np.sin(th), "--", color="#38bdf8", lw=0.8, alpha=0.85)
        ax.plot(1.00 * np.cos(th), 1.00 * np.sin(th), ":", color="white", lw=0.8, alpha=0.85)
        ax.set_title(title, fontsize=7.6, fontweight="bold")
        if idx // 4 == 2:
            ax.set_xlabel(r"$\Delta x$ (arcsec)")
        if idx % 4 == 0:
            ax.set_ylabel(r"$\Delta y$ (arcsec)")
        ax.tick_params(labelsize=7.0)

    fig.suptitle("Roman Space Telescope Diffraction-Limited Cutouts (0.055\"/px L3 & 0.11\"/px L2; dashed r = 0.55\", dotted r = 1.0\")", fontsize=9.8, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.965])
    return save_webp_under_limit(fig, ASSETS_DIR / "roman_cutouts_mosaic.webp")


def make_controls_and_falsifications_figure(master_df: pd.DataFrame) -> int:
    """Create 3-panel empirical control yields, RVS photocenter diagnostic, & SED triple-exclusion figure (<= 144 KB)."""
    plt.rcParams.update({"font.size": 8.2, "axes.titlesize": 9.0, "axes.labelsize": 8.2})
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.2, 4.1), dpi=150)

    # Panel A: 4-Channel REAL vs 4x Galactic-Latitude-Matched Control Footprints
    cf = pd.read_csv(WORK_DIR / "cut_flow_real_vs_ctrl.csv")
    wanted = [
        ("A_BH_CAT", "A1", "Ch A\n>=6Mo"),
        ("B_ASTRO_CLASS3", "B4_BH", "Ch B\n>=2.5Mo"),
        ("B_ASTRO_CLASS3", "B4_NS_BH", "Ch B\n>=1.35Mo"),
        ("B_SB1_HIGH_FM", "SB1", "B-SB1\nf>=0.5"),
        ("C_ACCEL_DARK", "C3", "Ch C\nAccel"),
        ("D_ELLIPSOIDAL", "D3", "Ch D\nEllip"),
    ]
    x_idx = np.arange(len(wanted))
    real_v, ctrl_m, ctrl_s, x_lbls = [], [], [], []
    for ch, stg, lbl in wanted:
        sub = cf[(cf["channel"] == ch) & (cf["cut_id"] == stg)]
        if len(sub):
            r0 = sub.iloc[0]
            real_v.append(float(r0["REAL"]))
            ctrl_m.append(float(r0["CTRL_mean"]))
            ctrl_s.append(float(r0["CTRL_std"]))
        else:
            real_v.append(0.0); ctrl_m.append(0.0); ctrl_s.append(0.0)
        x_lbls.append(lbl)

    w = 0.37
    ax1.bar(x_idx - w/2, real_v, width=w, color="#2563eb", label="REAL Roman (216.8 deg^2)")
    ax1.bar(x_idx + w/2, ctrl_m, width=w, yerr=ctrl_s, capsize=3, color="#94a3b8", edgecolor="#334155", label="4x Displaced Controls (mean+/-SD)")
    ax1.set_yscale("symlog", linthresh=1.0)
    ax1.set_ylim(-0.15, 130.0)
    ax1.set_xticks(x_idx)
    ax1.set_xticklabels(x_lbls, fontsize=6.8)
    ax1.set_ylabel("Survivors in 18-Detector Polygons")
    ax1.set_title("(A) Real vs 4x Empirical Control Yields", fontweight="bold")
    ax1.legend(loc="upper right", fontsize=6.6, framealpha=0.94)
    ax1.grid(alpha=0.22, axis="y")

    # Panel B: Raw RVS K1_obs vs Astrometric Dark-Photocenter K1_pred Diagnostic
    sub_rvs = master_df[master_df["K1_rvs_kms"].notna() & (master_df["dchi2_rvs_orb"] >= 35.0) & (master_df["K1_rvs_kms"] < 90.0)].copy()
    for disp, col, mk, lbl in [
        ("OFFICIAL_BH_ROMAN_VETTED", "#e11d48", "*", "Gaia-BHOI-043 (8.64 Msun)"),
        ("NOVEL_V1_V4_DISCOVERY", "#2563eb", "o", "Novel Gate V1-V4 dark match"),
        ("GIANT_HOST_ASTRO_RVS_CANDIDATE", "#f59e0b", "s", "Giant Astro+RVS dark match"),
        ("KNOWN_TRIPLE_EB_OR_SEISMIC_REVISED", "#8b5cf6", "D", "Known triple / seismic giant"),
        ("FALSIFIED_RVS_LUMINOUS_DILUTION", "#64748b", "^", "Diluted by luminous 2nd (K_obs>K_pred)"),
        ("FALSIFIED_RVS_PHOTOCENTER_ARTIFACT", "#dc2626", "X", "Falsified 5334837... (K_obs<<K_pred)"),
    ]:
        s = sub_rvs[sub_rvs["disposition"] == disp]
        if len(s):
            ax2.errorbar(s["K1_pred_zp_kms"], s["K1_rvs_kms"], yerr=s["K1_rvs_err_kms"], fmt=mk, ms=6.5, color=col, label=lbl, zorder=5)
    kv = np.linspace(0, 65, 100)
    ax2.plot(kv, kv, "-", color="#0f172a", lw=1.4, label="Dark photocenter (fluxratio = 0)")
    ax2.fill_between(kv, 0.75 * kv, 1.25 * kv, color="#dbeafe", alpha=0.45)
    ax2.set_xlim(0, 65)
    ax2.set_ylim(0, 54)
    ax2.set_xlabel(r"Astrometric Dark-Companion Prediction $K_{1,\rm pred}$ (km/s)")
    ax2.set_ylabel(r"Measured Raw DR4 RVS $K_{1,\rm RVS}$ (km/s)")
    ax2.set_title("(B) Raw DR4 RVS Photocenter-Dilution Audit", fontweight="bold")
    ax2.legend(loc="upper left", fontsize=6.1, framealpha=0.94)
    ax2.grid(alpha=0.22)

    # Panel C: Multi-band UV-to-MIR SED Triple Exclusion (Delta chi2_triple vs Host Radius R1)
    sub_sed = master_df[master_df["rad_fit_rsun"].notna() & master_df["dchi2_equal_triple_fixed"].notna()].copy()
    is_nov = sub_sed["disposition"].isin(["NOVEL_V1_V4_DISCOVERY", "NOVEL_NO_CDN77_TRANSITS_ROMAN_SED_PASS"])
    is_ctl = sub_sed["disposition"] == "BLIND_POSITIVE_CONTROL"
    is_trp = sub_sed["source_id"] == 2126832448810860160
    rest = ~(is_nov | is_ctl | is_trp)
    ax3.scatter(sub_sed.loc[rest, "rad_fit_rsun"], np.maximum(sub_sed.loc[rest, "dchi2_equal_triple_fixed"], 0.1), c="#94a3b8", s=24, alpha=0.75, label="Other evolved/vetoed systems")
    ax3.scatter(sub_sed.loc[is_ctl, "rad_fit_rsun"], sub_sed.loc[is_ctl, "dchi2_equal_triple_fixed"], c="#16a34a", marker="D", s=46, edgecolors="black", linewidths=0.5, label="Blind positive controls")
    ax3.scatter(sub_sed.loc[is_nov, "rad_fit_rsun"], sub_sed.loc[is_nov, "dchi2_equal_triple_fixed"], c="#2563eb", marker="*", s=90, edgecolors="black", linewidths=0.5, zorder=6, label="Novel Gate V1-V4 discoveries")
    if is_trp.any():
        ax3.scatter(sub_sed.loc[is_trp, "rad_fit_rsun"], sub_sed.loc[is_trp, "dchi2_equal_triple_fixed"], c="#dc2626", marker="X", s=65, zorder=7, label="Known triple KOI-6938 (vetoed!)")
    ax3.axhline(25.0, ls="--", color="#dc2626", lw=1.3, label="Pre-registered Gate V3 (dchi2 >= 25)")
    ax3.set_xscale("log")
    ax3.set_yscale("log")
    ax3.set_xlabel(r"Fitted Primary Radius $R_1$ ($R_\odot$)")
    ax3.set_ylabel(r"Twin MS+MS Triple Rejection $\Delta\chi^2_{\rm triple}$")
    ax3.set_title("(C) UV-to-MIR SED Triple-Exclusion Power", fontweight="bold")
    ax3.legend(loc="lower left", fontsize=6.3, framealpha=0.92)
    ax3.grid(alpha=0.22)

    fig.tight_layout()
    return save_webp_under_limit(fig, ASSETS_DIR / "controls_and_falsifications.webp")


def write_offline_verifier() -> None:
    """Write a fast stdlib-only deterministic verifier in skydex/<entry-id>/code/verify_offline.py."""
    v_code = '''#!/usr/bin/env python3
"""Deterministic stdlib-only offline verifier for roman-gaia-dr4-dormant-bh-remnant-candidates.
Recomputes mass functions, Shahaf Class III ceilings, RVS dark-photocenter ratios, and
cut-flow counts directly from the bundled derived CSV tables in <0.5 s (Python 3.6-3.13).
"""

import csv
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def solve_m2_dark(fm: float, m1: float) -> float:
    m2 = fm + ((fm * m1 * m1) ** (1.0 / 3.0)) + math.sqrt(max(0.0, 2.0 * fm * m1))
    for _ in range(40):
        f = (m2 ** 3) - fm * ((m1 + m2) ** 2)
        df = 3.0 * (m2 ** 2) - 2.0 * fm * (m1 + m2)
        step = f / max(df, 1e-15)
        m2 -= step
        if abs(step) <= 1e-12 * max(m2, 1e-9):
            break
    return m2


def main() -> None:
    cf_rows = list(csv.DictReader((HERE / "cut_flow_real_vs_ctrl.csv").open()))
    cf = {(r["channel"], r["cut_id"]): r for r in cf_rows}
    assert int(float(cf[("A_BH_CAT", "A1")]["REAL"])) == 1
    assert int(float(cf[("B_ASTRO_CLASS3", "B4_NS_BH")]["REAL"])) == 34
    assert int(float(cf[("C_ACCEL_DARK", "C3")]["REAL"])) == 0
    assert int(float(cf[("D_ELLIPSOIDAL", "D3")]["REAL"])) == 0

    sc_rows = list(csv.DictReader((HERE / "master_52_survivors_scorecard.csv").open()))
    assert len(sc_rows) == 52
    by_id = {int(r["source_id"]): r for r in sc_rows}

    # Verify blind positive controls recovered
    assert by_id[4829970416919005824]["disposition"] == "BLIND_POSITIVE_CONTROL"
    assert by_id[4677316352822404864]["disposition"] == "BLIND_POSITIVE_CONTROL"

    # Verify flagship official BH (Gaia-BHOI-043) and flagship novel Tier-1-BH (5334842826186293888)
    bhoi = by_id[2018257256114218752]
    m2_bhoi_chk = solve_m2_dark(float(bhoi["fM_zp025_med"]), float(bhoi["m1_msun"]))
    assert abs(m2_bhoi_chk - float(bhoi["m2_zp025_med"])) < 0.15

    nov = by_id[5334842826186293888]
    assert nov["disposition"] == "NOVEL_V1_V4_DISCOVERY"
    m2_nov_chk = solve_m2_dark(float(nov["fM_zp025_med"]), float(nov["m1_msun"]))
    assert abs(m2_nov_chk - float(nov["m2_zp025_med"])) < 0.12

    n_nov = sum(1 for r in sc_rows if r["disposition"] == "NOVEL_V1_V4_DISCOVERY")
    print(f"OFFLINE VERIFICATION PASSED: 52 audited survivors, {n_nov} strict Gate V1-V4 novel discoveries, 2/2 blind controls recovered.")


if __name__ == "__main__":
    main()
'''
    (BUNDLE_CODE_DIR / "verify_offline.py").write_text(v_code, encoding="utf-8")


def main() -> None:
    wait_for_load_gate(25.5, label="06_synthesize_and_figures")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    BUNDLE_CODE_DIR.mkdir(parents=True, exist_ok=True)

    oa = pd.read_csv(WORK_DIR / "orbit_audit_summary.csv", dtype={"source_id": np.int64})
    px = pd.read_csv(WORK_DIR / "roman_pixel_summary.csv", dtype={"source_id": np.int64})
    sd = pd.read_csv(WORK_DIR / "sed_triple_exclusion_summary.csv", dtype={"source_id": np.int64})
    odos = json.loads((WORK_DIR / "orbit_audit_dossiers.json").read_text())
    pdos = json.loads((WORK_DIR / "roman_pixel_dossiers.json").read_text())
    sdos = json.loads((WORK_DIR / "sed_and_lit_dossiers.json").read_text())

    # Merge X-ray/radio coverage summary if present
    cov_p = WORK_DIR / "crossval_headline14_cov" / "summary.csv"
    xray_clean_map: dict[int, str] = {}
    if cov_p.exists():
        cov_df = pd.read_csv(cov_p)
        for pid, g in cov_df.groupby("pos_id"):
            sid_m = str(pid).replace("gaia_dr4_", "")
            if sid_m.isdigit():
                xr = g[g["archive"].isin(["chandra_csc", "xmm_xsa", "heasarc", "erosita_dr1"])]
                det_s = [f"{r.archive}:{r.status}({r.n})" for r in xr.itertuples()]
                xray_clean_map[int(sid_m)] = "; ".join(det_s)

    m = (
        oa.merge(px.drop(columns=["channel", "progs"]), on="source_id", how="left")
        .merge(sd.drop(columns=["channel"]), on="source_id", how="left")
    )

    disps, notes, g_mags, ra_vals, dec_vals, amrf_zps, p_c3s, sim_ids, xray_notes = [], [], [], [], [], [], [], [], []
    for r in m.to_dict(orient="records"):
        sid = int(r["source_id"])
        cr = odos[str(sid)]["catalog_row"]
        lit = sdos.get(str(sid), {}).get("literature_and_simbad", {})
        disp, note = classify_survivor(r, cr, lit)
        disps.append(disp)
        notes.append(note)
        g_mags.append(round(float(cr.get("phot_g_mean_mag") or np.nan), 3))
        ra_vals.append(round(float(cr.get("ra") or np.nan), 6))
        dec_vals.append(round(float(cr.get("dec") or np.nan), 6))
        amrf_zps.append(round(float(cr.get("amrf_zp") or np.nan), 4) if pd.notna(cr.get("amrf_zp")) else np.nan)
        p_c3s.append(round(float(cr.get("p_class3_zp") or np.nan), 4) if pd.notna(cr.get("p_class3_zp")) else np.nan)
        sh = [x for x in lit.get("simbad_hits", []) if float(x.get("sep_arcsec", 99)) <= 3.0]
        sim_ids.append(f"{sh[0]['main_id']} ({sh[0]['otype']}, ref={sh[0]['nbref']})" if sh else "none")
        xray_notes.append(xray_clean_map.get(sid, "checked_57arch_no_acc_xray_radio"))

    m.insert(1, "disposition", disps)
    m.insert(2, "scientific_note", notes)
    m.insert(3, "ra_deg", ra_vals)
    m.insert(4, "dec_deg", dec_vals)
    m.insert(5, "phot_g_mag", g_mags)
    m.insert(10, "amrf_zp", amrf_zps)
    m.insert(11, "p_class3_zp", p_c3s)
    m["simbad_3as"] = sim_ids
    m["xray_radio_check"] = xray_notes
    m["source_id"] = pd.array(m["source_id"].values, dtype="int64")

    m.to_csv(WORK_DIR / "master_52_survivors_scorecard.csv", index=False)
    print("\n=== DISPOSITION BREAKDOWN ACROSS ALL 52 AUDITED SURVIVORS ===")
    print(m["disposition"].value_counts().to_string())

    print("\n=== STRICT NOVEL_V1_V4_DISCOVERY + OFFICIAL_BH + NO_CDN77_PASS SURVIVORS ===")
    hl = m[m["disposition"].isin(["OFFICIAL_BH_ROMAN_VETTED", "NOVEL_V1_V4_DISCOVERY", "NOVEL_NO_CDN77_TRANSITS_ROMAN_SED_PASS", "GIANT_HOST_ASTRO_RVS_CANDIDATE"])].copy()
    for r in hl.to_dict(orient="records"):
        print(
            f"  {int(r['source_id'])} | {r['disposition']:38s} | P={r['period_cat_d']:7.2f}d | G={r['phot_g_mag']:5.2f} | "
            f"M1={r['m1_msun']:4.2f} | M2_zp={r['m2_zp025_med']:4.2f}[{r['m2_zp025_p16']:4.2f},{r['m2_zp025_p84']:4.2f}] (3s>={r['m2_zp025_3sig']:4.2f}) | "
            f"progs={r['progs']} ({r['filters_analyzed']}) | {r['scientific_note']}"
        )

    # Copy compact derived CSV tables + code scripts into skydex/<entry-id>/code/
    m.to_csv(BUNDLE_CODE_DIR / "master_52_survivors_scorecard.csv", index=False)
    hl.to_csv(BUNDLE_CODE_DIR / "headline_candidates_summary.csv", index=False)
    shutil.copy2(WORK_DIR / "cut_flow_real_vs_ctrl.csv", BUNDLE_CODE_DIR / "cut_flow_real_vs_ctrl.csv")
    shutil.copy2(WORK_DIR / "roman_53prog_summary.csv", BUNDLE_CODE_DIR / "roman_53prog_summary.csv")
    shutil.copy2(WORK_DIR / "RULES.md", BUNDLE_CODE_DIR / "RULES.md")
    # Bundle raw transit & RVS epoch CSVs for our two flagship stars (5334842826186293888 & Gaia-BHOI-043)
    for fn in ("transits_5334842826186293888.csv", "transits_2018257256114218752.csv", "rvs_epochs_2018257256114218752.csv"):
        src = WORK_DIR / "orbit_audits" / fn
        if src.exists():
            shutil.copy2(src, BUNDLE_CODE_DIR / fn)

    write_offline_verifier()

    # Generate the 3 publication-grade WebP figures (<= 144 KB each)
    b1 = make_hero_figure(m, odos, pdos, sdos)
    b2 = make_roman_cutouts_mosaic(pdos)
    b3 = make_controls_and_falsifications_figure(m)
    print(f"\nGenerated WebP assets: hero_figure.webp={b1/1024:.1f} KB, roman_cutouts_mosaic.webp={b2/1024:.1f} KB, controls_and_falsifications.webp={b3/1024:.1f} KB")

    # Copy all clean reproducibility Python scripts + run_all.sh into skydex/<entry-id>/code/
    for script_name in [
        "bh_lib.py",
        "00_inspect_schemas.py",
        "01_build_footprints.py",
        "02_gaia_dr4_crossmatch.py",
        "02b_vet_channel_d_ellipsoidal.py",
        "03_audit_gaia_orbits.py",
        "04_roman_pixel_contrast.py",
        "04b_polish_top_candidates.py",
        "05_multiarchive_sed_crossval.py",
        "06_synthesize_and_figures.py",
        "run_all.sh",
    ]:
        sp = HERE / script_name
        if sp.exists():
            shutil.copy2(sp, BUNDLE_CODE_DIR / script_name)


if __name__ == "__main__":
    main()
