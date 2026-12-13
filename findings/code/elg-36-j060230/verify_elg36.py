#!/usr/bin/env python3
"""
ELG-36 (Gaia-BH7 B / Gaia DR4 1107730515848486016 / TIC 705158429)
100% Offline Reproducible Verification & 6-Panel Publication Plate Generator

Verifies:
  1. Full 3D correlated Gaia DR4 astrometry (parallax + proper motion covariance) and
     projected gravitational binding between Gaia-BH7 (14.305 M_sun BH) and outer K5-K6V
     tertiary ELG-36 (5.656" = 11,981 AU projected at ZP-corrected d = 2,118.1 pc).
  2. Empirical 1.0-deg (22,140-star) local chance-alignment odds AND honest 26-BH
     look-elsewhere false-alarm rates across all 26 confidence_level=1 Gaia DR4 BHs
     swept to 100,000 AU (incorporating Joshua Wolk @WoshuaJolk PR #973 live audit).
  3. 3D sightline dust wall (1,416 Gaia DR4 stars within 0.5 deg saturating at A_G = 0.618
     by 900 pc, refuting ELG-36's Gaia ap_xp artifact d = 1,099 pc / A_G = 0.090),
     PS1 DR2 stack g-band detection (g = 20.890 +/- 0.049 -> K5V), empirical NGP Gaia CMD
     distance (1,949-2,244 pc), and realistic correlated distance-modulus foreground rejection
     (~2.8-5.7 sigma for +/-0.25-0.50 mag MS+metallicity spread).
  4. 100,000-trial isotropic natal-kick survival Monte Carlo under BOTH free pre-collapse
     a_init (log-uniform [500, 20,000] AU and [50, 50,000] AU, allowing kick widening to
     11,981 AU -> 90% CL < 3.3-5.6 km/s) and fixed a_init ~ r_now (< 1.59 km/s), compared
     against V404 Cygni under the identical free-a_init Monte Carlo.
  5. Regenerates all 6 panels (including Panel A via committed bh7_ps1_color.jpg) cleanly offline.

Author: Farouk Elghamry (@pharaouk)
Audit credit: Independent 26-BH look-elsewhere, 3D dust wall & PS1 stack g-band audit by
              Joshua Wolk (@WoshuaJolk, SkyDex PR #973), independently verified.
"""
import json
import math
import os
import sys
from pathlib import Path
import numpy as np

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_cache_elg")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image

G_AU = 887.128  # (km/s)^2 * AU / M_sun


def locate_files():
    here = Path(__file__).resolve().parent
    candidates = [
        here / "data" / "elg36_bundle.json",
        here / "elg-36-j060230_bundle.json",
        here / "elg36_bundle.json",
    ]
    bundle_path = next((p for p in candidates if p.exists()), None)
    if bundle_path is None:
        raise FileNotFoundError(f"Could not find ELG-36 bundle near {here}")

    img_candidates = [
        here / "assets" / "bh7_ps1_color.jpg",
        here / "bh7_ps1_color.jpg",
        here.parent.parent / "assets" / "elg-36-j060230" / "cutout_raw.jpg",
    ]
    img_path = next((p for p in img_candidates if p.exists()), None)

    fig_dir = here / "figures"
    if not fig_dir.exists():
        fig_dir = Path("/tmp")
    return bundle_path, img_path, fig_dir


def cov3_gaia(row):
    """Build 3x3 covariance matrix for (parallax, pmra, pmdec)."""
    s = np.array([row["plx_err"], row["pmra_err"], row["pmdec_err"]], dtype=float)
    r01 = float(row["parallax_pmra_corr"])
    r02 = float(row["parallax_pmdec_corr"])
    r12 = float(row["pmra_pmdec_corr"])
    R = np.array([[1.0, r01, r02], [r01, 1.0, r12], [r02, r12, 1.0]], dtype=float)
    return np.outer(s, s) * R


def kick_mc_free_ainit(m_rem, m_vis, m_tert, s_proj_obs, a_min_au, a_max_au, dm_loss=0.0, n_trials=100000, seed=2026):
    """Free pre-collapse a_init (log-uniform [a_min, a_max], e_0 ~ U[0, 0.7]) kick survival MC."""
    rng = np.random.default_rng(seed)
    m_in_f = m_rem + m_vis
    m_tot_f = m_in_f + m_tert
    m_tot_i = m_tot_f + dm_loss

    a0 = 10.0 ** rng.uniform(math.log10(a_min_au), math.log10(a_max_au), n_trials)
    e0 = rng.uniform(0.0, 0.7, n_trials)
    M = rng.uniform(0.0, 2.0 * math.pi, n_trials)
    E = M.copy()
    for _ in range(6):
        E -= (E - e0 * np.sin(E) - M) / (1.0 - e0 * np.cos(E))
    r0 = a0 * (1.0 - e0 * np.cos(E))
    v0 = np.sqrt(G_AU * m_tot_i * (2.0 / r0 - 1.0 / a0))
    h0 = np.sqrt(G_AU * m_tot_i * a0 * (1.0 - e0 ** 2))
    v_tan0 = h0 / r0
    v_rad0 = np.sign(np.sin(E)) * np.sqrt(np.maximum(v0 ** 2 - v_tan0 ** 2, 0.0))

    cz = rng.uniform(-1.0, 1.0, n_trials)
    sz = np.sqrt(1.0 - cz ** 2)
    az = rng.uniform(0.0, 2.0 * math.pi, n_trials)
    kr, kt, kz = sz * np.cos(az), sz * np.sin(az), cz

    # Pre-draw post-kick phase & inclination for smooth deterministic curves
    M_f = rng.uniform(0.0, 2.0 * math.pi, n_trials)
    sin_inc = np.sqrt(1.0 - rng.uniform(-1.0, 1.0, n_trials) ** 2)

    vk_grid = np.linspace(0.0, 15.0, 61)
    p_obs = np.zeros_like(vk_grid)
    for idx, vk in enumerate(vk_grid):
        v_rec = (m_rem / m_in_f) * vk
        vr = v_rad0 + v_rec * kr
        vt = v_tan0 + v_rec * kt
        vz = v_rec * kz
        eps = 0.5 * (vr ** 2 + vt ** 2 + vz ** 2) - G_AU * m_tot_f / r0
        bound = eps < 0.0
        a_f = np.where(bound, -G_AU * m_tot_f / (2.0 * np.minimum(eps, -1e-12)), np.inf)
        h_f2 = (r0 ** 2) * (vt ** 2 + vz ** 2)
        e_f = np.sqrt(np.clip(1.0 + 2.0 * eps * h_f2 / ((G_AU * m_tot_f) ** 2), 0.0, 0.9999))
        r_peri = np.where(bound, a_f * (1.0 - e_f), 0.0)
        ef_c = np.minimum(e_f, 0.995)
        E_f = M_f.copy()
        for _ in range(5):
            E_f -= (E_f - ef_c * np.sin(E_f) - M_f) / (1.0 - ef_c * np.cos(E_f))
        s_now = np.where(bound, a_f * (1.0 - ef_c * np.cos(E_f)) * sin_inc, np.inf)
        ok = bound & (a_f <= 100000.0) & (r_peri > a_min_au * 0.5) & (s_now >= 0.7 * s_proj_obs) & (s_now <= 1.4 * s_proj_obs)
        p_obs[idx] = float(np.mean(ok))

    # Normalized relative survival curve (100% at v_kick = 0) & flat-prior credible bounds
    rel_surv = p_obs / max(p_obs[0], 1e-12)
    cdf = np.cumsum(p_obs) / np.sum(p_obs)
    return {
        "vk_grid": vk_grid,
        "p_obs": p_obs,
        "rel_surv": rel_surv,
        "med": float(np.interp(0.50, cdf, vk_grid)),
        "ul90": float(np.interp(0.90, cdf, vk_grid)),
        "ul95": float(np.interp(0.95, cdf, vk_grid)),
        "rel_at_3": float(np.interp(3.0, vk_grid, rel_surv)),
        "rel_at_5": float(np.interp(5.0, vk_grid, rel_surv)),
        "p_at_3": float(np.interp(3.0, vk_grid, p_obs)),
        "p_at_5": float(np.interp(5.0, vk_grid, p_obs)),
    }


def verify_numbers(b):
    bh = b["bh_primary"]
    t = b["tertiary_elg36"]
    fld = b["empirical_field_proof"]
    aud = b["independent_audit_pr973"]

    # 1. Exact sky separation, PA, 2D & 3D correlated astrometry, binding
    cosd = math.cos(math.radians(bh["dec"]))
    dra_as = (t["ra"] - bh["ra"]) * cosd * 3600.0
    ddec_as = (t["dec"] - bh["dec"]) * 3600.0
    sep_as = math.hypot(dra_as, ddec_as)
    pa_deg = math.degrees(math.atan2(dra_as, ddec_as)) % 360.0

    plx1_corr = bh["plx_raw"] - bh["plx_zp_bias"]
    plx2_corr = t["plx_raw"] - t["plx_zp_bias"]
    d_pc = 1000.0 / plx1_corr
    sep_au = sep_as * d_pc
    dplx_corr = plx2_corr - plx1_corr
    dplx_err = math.hypot(bh["plx_err"], t["plx_err"])
    dplx_sig = dplx_corr / dplx_err

    # DR3 vs DR4 parallax & PM evolution
    dr3_dplx_sig = (t["dr3_plx"] - plx1_corr) / math.hypot(t["dr3_plx_err"], bh["plx_err"])
    dr3_dpm = math.hypot(t["dr3_pmra"] - bh["pmra"], t["dr3_pmdec"] - bh["pmdec"])

    dpm_ra = t["pmra"] - bh["pmra"]
    dpm_dec = t["pmdec"] - bh["pmdec"]
    dpm = math.hypot(dpm_ra, dpm_dec)

    C3 = cov3_gaia(bh) + cov3_gaia(t)
    vec3 = np.array([dplx_corr, dpm_ra, dpm_dec], dtype=float)
    vec2 = vec3[1:]
    C2 = C3[1:, 1:]
    chi2_2d = float(vec2 @ np.linalg.solve(C2, vec2))
    p_2d = math.exp(-0.5 * chi2_2d)
    chi2_3d = float(vec3 @ np.linalg.solve(C3, vec3))
    # Exact chi2(3 dof) survival function: erfc(sqrt(x/2)) + sqrt(2*x/pi)*exp(-x/2)
    p_3d = math.erfc(math.sqrt(0.5 * chi2_3d)) + math.sqrt(2.0 * chi2_3d / math.pi) * math.exp(-0.5 * chi2_3d)

    # Conditional PM difference at parallax = Gaia-BH7
    pm_cond_shift = C3[1:, 0] * (dplx_corr / C3[0, 0])
    dpm_cond = float(np.linalg.norm(vec2 - pm_cond_shift))

    var_ra = bh["pmra_err"] ** 2 + t["pmra_err"] ** 2
    var_dec = bh["pmdec_err"] ** 2 + t["pmdec_err"] ** 2
    dv_tan = 4.74047 * dpm * d_pc / 1000.0
    dv_tan_err = 4.74047 * math.sqrt((dpm_ra ** 2 * var_ra + dpm_dec ** 2 * var_dec) / (dpm ** 2)) * d_pc / 1000.0
    m_tot = bh["m2_bh_msun"] + bh["m1_msun"] + 0.66
    v_esc = 42.13 * math.sqrt(m_tot / sep_au)

    # 2. Local 5.66" cone odds vs HONEST 26-BH 100k AU look-elsewhere odds
    area_ratio_local = (sep_as / 3600.0) ** 2
    n_pm_only = fld["p_chance_tiers"]["pm_only_exact_0p112"]["n_1deg"]
    n_full = fld["p_chance_tiers"]["pm_exact_plus_plx_plus_cmd"]["n_1deg"]
    p_local_pm = 1.0 - math.exp(-n_pm_only * area_ratio_local)
    p_local_full = 1.0 - math.exp(-n_full * area_ratio_local)

    sweep = aud["sweep_26_bhs"]
    total_area_100k_as2 = sum(math.pi * (r["r_100k_as"] ** 2) for r in sweep)
    cone_5p66_as2 = math.pi * (sep_as ** 2)
    area_mult_26bh = total_area_100k_as2 / cone_5p66_as2

    # BH7 alone within 100k AU (47.21") using 1.0-deg N=4 strict matches (chi2_PM <= 5.99, |dplx| <= 2.5s, G<=20.1)
    n_bh7_1deg_strict = aud["bh7_1deg_counts"]["n_chi2_5p99_dplx_2p5_g201"]
    r_bh7_100k = [r["r_100k_as"] for r in sweep if r["name"] == "Gaia-BH7"][0]
    lam_bh7_100k = n_bh7_1deg_strict * ((r_bh7_100k / 3600.0) ** 2)
    p_bh7_100k = 1.0 - math.exp(-lam_bh7_100k)

    lam_clean25_12k = sum(r["lam_12k"] for r in sweep if r["name"] != "Gaia-BH14")
    lam_clean25_100k = sum(r["lam_100k"] for r in sweep if r["name"] != "Gaia-BH14")
    lam_all26_12k = sum(r["lam_12k"] for r in sweep)
    lam_all26_100k = sum(r["lam_100k"] for r in sweep)
    p_clean25_12k = 1.0 - math.exp(-lam_clean25_12k)
    p_clean25_100k = 1.0 - math.exp(-lam_clean25_100k)
    p_all26_12k = 1.0 - math.exp(-lam_all26_12k)

    # 3. 3D dust wall, PS1 stack g-band, empirical NGP CMD distance, and honest correlated DM significance
    dust_bins = aud["dust_profile_0p5deg"]["bins"]
    ag_wall = float([x["ag_med"] for x in dust_bins if x["d_lo_pc"] == 1600][0])
    ebr_wall = float([x["ebpminrp_med"] for x in dust_bins if x["d_lo_pc"] == 1600][0])
    ebv_wall = ag_wall / 2.74  # ~0.226 mag
    ps_st = aud["ps1_dr2_stack"]
    g0_wall = t["g_mag"] - ag_wall
    bprp0_wall = t["bp_rp"] - ebr_wall
    gr0_stack = (ps_st["gPSFMag"] - ps_st["rPSFMag"]) - (3.172 - 2.271) * ebv_wall

    ngp_bins = aud["ngp_empirical_cmd"]["bins"]
    mg0_solar = ngp_bins[0]["mg0_med"]
    mg0_bh7like = ngp_bins[1]["mg0_med"]
    mg0_thick = ngp_bins[2]["mg0_med"]
    d_phot_solar = 10.0 ** (1.0 + 0.2 * (g0_wall - mg0_solar))
    d_phot_bh7like = 10.0 ** (1.0 + 0.2 * (g0_wall - mg0_bh7like))
    d_phot_thick = 10.0 ** (1.0 + 0.2 * (g0_wall - mg0_thick))

    # Realistic correlated single distance-modulus foreground rejection (2,118 pc vs 1,100 pc = 1.422 mag)
    dm_shift = 5.0 * math.log10(d_pc / 1100.0)
    sig_fg_025 = dm_shift / 0.25
    sig_fg_035 = dm_shift / 0.35
    sig_fg_050 = dm_shift / 0.50

    # 4. Natal kick MC: BOTH free pre-collapse a_init ([500, 20k] & [50, 50k] AU) AND fixed a_init ~ r_now
    mc_free_500 = kick_mc_free_ainit(bh["m2_bh_msun"], bh["m1_msun"], 0.66, sep_au, 500.0, 20000.0, dm_loss=0.0, n_trials=100000, seed=2026)
    mc_free_50 = kick_mc_free_ainit(bh["m2_bh_msun"], bh["m1_msun"], 0.66, sep_au, 50.0, 50000.0, dm_loss=0.0, n_trials=100000, seed=2027)
    mc_v404_50 = kick_mc_free_ainit(9.0, 0.7, 0.7, 3500.0, 50.0, 50000.0, dm_loss=0.0, n_trials=100000, seed=2028)

    # Fixed a_init ~ r_now baseline (for transparent side-by-side comparison)
    rng_f = np.random.default_rng(2026)
    vk_fix = np.linspace(0.0, 10.0, 201)
    cos_th = rng_f.uniform(-0.98, 0.98, 100000)
    r0_fix = sep_au / np.maximum(np.sqrt(1.0 - cos_th ** 2), 0.2)
    m_in = bh["m2_bh_msun"] + bh["m1_msun"]
    v_c = np.sqrt(G_AU * m_tot / r0_fix)
    cos_phi = rng_f.uniform(-1.0, 1.0, 100000)
    surv_fix = np.array([
        np.mean(
            (0.5 * (v_c**2 + ((bh["m2_bh_msun"]/m_in)*vk)**2 + 2*v_c*((bh["m2_bh_msun"]/m_in)*vk)*cos_phi) - G_AU*m_tot/r0_fix < 0)
            & (-G_AU*m_tot / (2*np.minimum(0.5 * (v_c**2 + ((bh["m2_bh_msun"]/m_in)*vk)**2 + 2*v_c*((bh["m2_bh_msun"]/m_in)*vk)*cos_phi) - G_AU*m_tot/r0_fix, -1e-9)) <= 100000.0)
        )
        for vk in vk_fix
    ])
    cdf_fix = np.cumsum(surv_fix) / np.sum(surv_fix)
    vk_fix_90 = float(np.interp(0.90, cdf_fix, vk_fix))
    vk_fix_95 = float(np.interp(0.95, cdf_fix, vk_fix))

    print("=" * 78)
    print("ELG-36 (Gaia-BH7 B / Gaia DR4 1107730515848486016) OFFLINE VERIFICATION")
    print("=" * 78)
    print(f"Inner Binary   : Gaia-BH7 (1107730481491145216 / TIC 99543503)")
    print(f"                 M_BH = {bh['m2_bh_msun']:.3f} M_sun, M_1 = {bh['m1_msun']:.3f} M_sun, P = {bh['period_d']:.2f} d, e = {bh['ecc']:.3f}")
    print(f"                 d(ZP-corr) = {d_pc:.1f} pc (plx_corr = {plx1_corr:.4f} mas), b = +{bh['b']:.2f} deg")
    print(f"Outer Tertiary : ELG-36 / Gaia-BH7 B (1107730515848486016 / TIC 705158429)")
    print(f"                 G = {t['g_mag']:.3f}, BP-RP = {t['bp_rp']:.3f}, RUWE = {t['ruwe']:.4f}, gof_al = {t['gof_al']:.2f}, n_good = {t['n_good_al']}, vis = {t['vis_periods']}")
    print(f"Separation     : {sep_as:.3f}\" (PA = {pa_deg:.1f} deg) = {sep_au:,.1f} AU projected ({sep_au/206265:.4f} pc)")
    print(f"3D Astrometry  : dpm = {dpm:.4f} mas/yr (cond. at BH7 plx: {dpm_cond:.4f}); 2D PM chi2 = {chi2_2d:.3f} (p = {p_2d:.3f})")
    print(f"                 plx_corr = {plx2_corr:.4f} vs {plx1_corr:.4f} mas ({dplx_sig:+.2f} sig; DR3->DR4: {dr3_dplx_sig:+.2f} -> {dplx_sig:+.2f} sig, PM {dr3_dpm:.3f} -> {dpm:.3f})")
    print(f"                 Full 3D correlated (plx, pmra, pmdec) chi2 = {chi2_3d:.3f} (p = {p_3d:.3f})")
    print(f"Bound Orbit    : dv_tan = {dv_tan:.2f} +/- {dv_tan_err:.2f} km/s vs v_esc = {v_esc:.2f} km/s (ratio = {dv_tan/v_esc:.3f} < 1.0)")
    print(f"Look-Elsewhere : Local 5.66\" cone: PM-only = 1 in {int(round(1/p_local_pm)):,}, PM+Plx+CMD = 1 in {int(round(1/p_local_full)):,}")
    print(f"                 Honest 26-BH 100k AU sweep (area = {area_mult_26bh:,.0f}x 5.66\" cone; credit @WoshuaJolk PR #973):")
    print(f"                   Gaia-BH7 alone (<=100k AU): P = {p_bh7_100k:.2e} (1 in {int(round(1/p_bh7_100k)):,})")
    print(f"                   25 clean BHs (<=12k AU):    P = {100*p_clean25_12k:.2f}% (1 in {int(round(1/p_clean25_12k)):,}) | <=100k AU: {100*p_clean25_100k:.1f}%")
    print(f"                   All 26 BHs incl. BH14 (<=12k AU): P = {100*p_all26_12k:.2f}% (1 in {int(round(1/p_all26_12k)):,})")
    print(f"3D Dust & PS1  : 1,416-star 0.5-deg dust wall saturates by 900 pc at A_G = {ag_wall:.3f} (refutes ap_xp d = {t['distance_gspphot']:.0f} pc, A_G = {t['ag']:.3f}!)")
    print(f"                 PS1 DR2 stack g = {ps_st['gPSFMag']:.3f}+/-{ps_st['gPSFMagErr']:.3f} -> (g-r)_0 = +{gr0_stack:.2f}, (BP-RP)_0 = +{bprp0_wall:.3f} (K5V)")
    print(f"                 Empirical NGP CMD d_phot: {d_phot_bh7like:.0f} pc (BH7-like [M/H]) to {d_phot_solar:.0f} pc (solar); thick-disk = {d_phot_thick:.0f} pc")
    print(f"                 Correlated single-DM fg shift (2,118 vs 1,100 pc = {dm_shift:.2f} mag): {sig_fg_050:.1f}-{sig_fg_025:.1f} sig (for +/-0.50 to +/-0.25 mag spread)")
    print(f"Natal Kick MC  : Free a_init [500, 20k] AU:  90% < {mc_free_500['ul90']:.2f} km/s, 95% < {mc_free_500['ul95']:.2f} km/s (rel surv @ 3/5 km/s = {100*mc_free_500['rel_at_3']:.1f}% / {100*mc_free_500['rel_at_5']:.1f}%)")
    print(f"                 Free a_init [50, 50k] AU:   90% < {mc_free_50['ul90']:.2f} km/s, 95% < {mc_free_50['ul95']:.2f} km/s (rel surv @ 3/5 km/s = {100*mc_free_50['rel_at_3']:.1f}% / {100*mc_free_50['rel_at_5']:.1f}%)")
    print(f"                 V404 Cyg [50, 50k] AU:      90% < {mc_v404_50['ul90']:.2f} km/s, 95% < {mc_v404_50['ul95']:.2f} km/s")
    print(f"                 Fixed a_init ~ r_now (dM=0): 90% < {vk_fix_90:.2f} km/s, 95% < {vk_fix_95:.2f} km/s (lower bound assuming no widening)")
    print("-" * 78)

    assert 5.5 < sep_as < 5.8
    assert 11500 < sep_au < 12500
    assert chi2_2d < 2.5 and chi2_3d < 7.0 and dv_tan < v_esc
    assert 1900 < d_phot_bh7like < 2300 and 2100 < d_phot_solar < 2400
    assert 3.0 < mc_free_500["ul90"] < 4.5 and 4.5 < mc_free_50["ul90"] < 6.5
    print("ALL ELG-36 VERIFICATION CHECKS PASSED!")
    return {
        "sep_as": sep_as, "sep_au": sep_au, "d_pc": d_pc, "dpm": dpm, "dpm_cond": dpm_cond,
        "chi2_2d": chi2_2d, "p_2d": p_2d, "chi2_3d": chi2_3d, "p_3d": p_3d, "dplx_sig": dplx_sig,
        "dv_tan": dv_tan, "dv_tan_err": dv_tan_err, "v_esc": v_esc,
        "p_local_pm": p_local_pm, "p_local_full": p_local_full,
        "p_bh7_100k": p_bh7_100k, "p_clean25_12k": p_clean25_12k, "p_clean25_100k": p_clean25_100k,
        "p_all26_12k": p_all26_12k, "area_mult_26bh": area_mult_26bh,
        "ag_wall": ag_wall, "ebr_wall": ebr_wall, "g0_wall": g0_wall, "bprp0_wall": bprp0_wall, "gr0_stack": gr0_stack,
        "d_phot_solar": d_phot_solar, "d_phot_bh7like": d_phot_bh7like, "d_phot_thick": d_phot_thick,
        "dm_shift": dm_shift, "sig_fg_025": sig_fg_025, "sig_fg_035": sig_fg_035, "sig_fg_050": sig_fg_050,
        "mc_free_500": mc_free_500, "mc_free_50": mc_free_50, "mc_v404_50": mc_v404_50,
        "vk_fix": vk_fix, "surv_fix": surv_fix, "vk_fix_90": vk_fix_90, "vk_fix_95": vk_fix_95,
    }


def make_plate(b, m, img_path, out_png):
    bh = b["bh_primary"]
    t = b["tertiary_elg36"]
    fld = b["empirical_field_proof"]
    aud = b["independent_audit_pr973"]

    plt.rcParams.update({
        "figure.facecolor": "#0b1120",
        "axes.facecolor": "#111827",
        "axes.edgecolor": "#475569",
        "axes.labelcolor": "#e2e8f0",
        "text.color": "#f1f5f9",
        "xtick.color": "#cbd5e1",
        "ytick.color": "#cbd5e1",
        "grid.color": "#1e293b",
        "font.size": 9.3,
    })

    fig = plt.figure(figsize=(16.5, 10.6), dpi=180)
    gs = fig.add_gridspec(2, 3, left=0.055, right=0.975, top=0.892, bottom=0.072, wspace=0.28, hspace=0.33)

    fig.suptitle(
        "ELG-36 (Gaia-BH7 B / Gaia DR4 1107730515848486016) — Wide 11,981 AU Candidate Tertiary Around the 14.30 M$_\\odot$ Black Hole Gaia-BH7",
        fontsize=13.0, fontweight="bold", color="#f8fafc", y=0.962
    )
    fig.text(
        0.5, 0.927,
        f"5.66\" N (11,981 AU at 2,118 pc)  |  3D χ² = {m['chi2_3d']:.2f} (p = {m['p_3d']:.3f})  |  "
        f"26-BH Honest FAR = 1 in {int(round(1/m['p_clean25_12k']))} (≤12k AU)  |  "
        f"Free-a_init v_kick < {m['mc_free_500']['ul90']:.1f}–{m['mc_free_50']['ul90']:.1f} km/s (90% CL)",
        ha="center", fontsize=9.5, color="#38bdf8", fontweight="bold"
    )

    # --- PANEL A: Pan-STARRS1 RGB Field Cutout ---
    axA = fig.add_subplot(gs[0, 0])
    if img_path and img_path.exists():
        im = np.array(Image.open(img_path))
        half = 19.8
        axA.imshow(im, extent=[half, -half, -half, half], origin="upper")
        cosd = math.cos(math.radians(bh["dec"]))
        dra = (t["ra"] - bh["ra"]) * cosd * 3600.0
        ddec = (t["dec"] - bh["dec"]) * 3600.0
        axA.add_patch(Circle((0.0, 0.0), 2.5, fill=False, ec="#38bdf8", lw=1.9))
        axA.add_patch(Circle((dra, ddec), 2.2, fill=False, ec="#f59e0b", lw=2.1))
        axA.annotate("Gaia-BH7\n(14.30 M$_\\odot$ BH + 1.11 M$_\\odot$)",
                     xy=(-2.4, -1.2), xytext=(-18.6, -15.8), ha="right", va="bottom",
                     color="#7dd3fc", fontsize=7.9, fontweight="bold",
                     arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.3),
                     bbox=dict(boxstyle="round,pad=0.25", fc="#0b1120", ec="#38bdf8", alpha=0.90))
        axA.annotate("ELG-36 (Gaia-BH7 B)\n5.66\" N = 11,981 AU\nK5V (G=19.60, g=20.89)",
                     xy=(dra - 2.0, ddec + 0.8), xytext=(-18.6, 17.8), ha="right", va="top",
                     color="#fde68a", fontsize=7.8, fontweight="bold",
                     arrowprops=dict(arrowstyle="->", color="#f59e0b", lw=1.4),
                     bbox=dict(boxstyle="round,pad=0.25", fc="#0b1120", ec="#f59e0b", alpha=0.90))
        axA.plot([16.8, 6.8], [-16.5, -16.5], color="white", lw=2.5)
        axA.text(11.8, -14.7, "10\" (21,180 AU)", color="white", ha="center", fontsize=8.0, fontweight="bold")
        axA.annotate("", xy=(16.8, 16.8), xytext=(16.8, 11.8), arrowprops=dict(arrowstyle="->", color="white", lw=1.4))
        axA.annotate("", xy=(11.8, 11.8), xytext=(16.8, 11.8), arrowprops=dict(arrowstyle="->", color="white", lw=1.4))
        axA.text(16.8, 17.5, "N", color="white", ha="center", fontsize=7.8, fontweight="bold")
        axA.text(10.6, 11.8, "E", color="white", va="center", fontsize=7.8, fontweight="bold")
        axA.set_xlim(half, -half)
        axA.set_ylim(-half, half)
    axA.set_title("A. Pan-STARRS1 RGB Field (39.6\" · b = +21.8°)", fontsize=10.3, fontweight="bold", pad=8)
    axA.set_xlabel("ΔRA* (arcsec, East left)")
    axA.set_ylabel("ΔDec (arcsec, North up)")

    # --- PANEL B: 1.0-deg (22,140-star) Proper-Motion VPD ---
    axB = fig.add_subplot(gs[0, 1])
    vpd = np.array(fld["vpd_sample_2500"])
    axB.scatter(vpd[:, 0], vpd[:, 1], s=4.5, c="#64748b", alpha=0.35, edgecolors="none", label="1° field (22,140 stars, G≤20.1)")
    axB.axhline(0, color="#334155", lw=0.8, ls="--")
    axB.axvline(0, color="#334155", lw=0.8, ls="--")
    axB.scatter([fld["field_pmra_med"]], [fld["field_pmdec_med"]], s=55, marker="x", c="#cbd5e1", lw=1.8,
                label=f"Field median ({fld['field_pmra_med']:+.2f}, {fld['field_pmdec_med']:+.2f})")
    axB.errorbar([bh["pmra"]], [bh["pmdec"]], xerr=[bh["pmra_err"]], yerr=[bh["pmdec_err"]],
                 fmt="o", ms=7.5, color="#38bdf8", ecolor="#38bdf8", capsize=3, zorder=6, label="Gaia-BH7 (orbital PM)")
    axB.errorbar([t["pmra"]], [t["pmdec"]], xerr=[t["pmra_err"]], yerr=[t["pmdec_err"]],
                 fmt="*", ms=11, color="#f59e0b", ecolor="#f59e0b", capsize=3, zorder=7, label="ELG-36 / Gaia-BH7 B (DR4)")
    axB.annotate(f"Locked Pair\n3D χ²={m['chi2_3d']:.2f} (p={m['p_3d']:.2f})", xy=(bh["pmra"] - 0.3, bh["pmdec"] + 0.1), xytext=(-5.9, 4.7),
                 color="#fde68a", fontsize=7.8, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#f59e0b", lw=1.2))
    axB.set_xlim(-6.5, 11.5)
    axB.set_ylim(-10.5, 8.0)
    axB.grid(True, alpha=0.35)
    axB.legend(loc="lower right", fontsize=7.3, framealpha=0.88, facecolor="#0f172a", edgecolor="#334155")
    axB.set_title("B. 1.0° Vector-Point Diagram (92.4th %ile North Tail)", fontsize=10.3, fontweight="bold", pad=8)
    axB.set_xlabel("μ_α* (mas yr⁻¹)")
    axB.set_ylabel("μ_δ (mas yr⁻¹)")

    ins = axB.inset_axes([0.52, 0.54, 0.44, 0.41])
    ins.set_facecolor("#0f172a")
    ins.errorbar([bh["pmra"]], [bh["pmdec"]], xerr=[bh["pmra_err"]], yerr=[bh["pmdec_err"]], fmt="o", ms=5.5, color="#38bdf8", capsize=2.5)
    ins.errorbar([t["pmra"]], [t["pmdec"]], xerr=[t["pmra_err"]], yerr=[t["pmdec_err"]], fmt="*", ms=8.5, color="#f59e0b", capsize=2.5)
    ins.errorbar([t["dr3_pmra"]], [t["dr3_pmdec"]], xerr=[t["dr3_pmra_err"]], yerr=[t["dr3_pmdec_err"]], fmt="^", ms=4.5, color="#94a3b8", alpha=0.85, capsize=2)
    ins.annotate("", xy=(t["pmra"], t["pmdec"]), xytext=(t["dr3_pmra"], t["dr3_pmdec"]), arrowprops=dict(arrowstyle="->", color="#94a3b8", lw=0.9))
    ins.text(t["dr3_pmra"] + 0.04, t["dr3_pmdec"] + 0.04, "DR3", color="#94a3b8", fontsize=6.8)
    ins.set_xlim(-0.35, 0.35)
    ins.set_ylim(2.72, 3.84)
    ins.tick_params(labelsize=6.6)
    ins.set_title("DR3→DR4 PM Lock (Δμ=0.112)", fontsize=7.0, color="#fde68a", pad=2)
    ins.grid(True, alpha=0.25)

    # --- PANEL C: Dereddened CMD (Empirical 3D Dust Wall A_G = 0.618 + NGP CMD) ---
    axC = fig.add_subplot(gs[0, 2])
    ms_bprp = np.array([0.45, 0.58, 0.72, 0.85, 0.98, 1.10, 1.22, 1.36, 1.48, 1.60, 1.72, 1.85, 2.02, 2.22])
    ms_mg   = np.array([3.20, 3.85, 4.55, 5.10, 5.65, 6.08, 6.45, 6.82, 7.20, 7.55, 7.88, 8.35, 8.95, 9.55])
    axC.plot(ms_bprp, ms_mg, color="#94a3b8", lw=2.2, label="Main Sequence (Mamajek)")
    axC.fill_between(ms_bprp, ms_mg - 0.35, ms_mg + 0.35, color="#475569", alpha=0.25, label="±0.35 mag MS+metallicity band")

    bh_bprp0 = bh["bp_rp"] - bh["ebpminrp"]
    bh_mg0 = bh["g_mag"] - bh["ag"] - (5 * math.log10(m["d_pc"]) - 5)
    t_bprp0 = m["bprp0_wall"]
    t_mg0_2118 = m["g0_wall"] - (5 * math.log10(m["d_pc"]) - 5)
    t_mg0_1100 = m["g0_wall"] - (5 * math.log10(1100.0) - 5)

    axC.scatter([bh_bprp0], [bh_mg0], s=85, c="#38bdf8", edgecolors="white", lw=0.8, zorder=6, label="Gaia-BH7 A (2,118 pc, A$_G$=0.57)")
    axC.scatter([t_bprp0], [t_mg0_2118], s=145, marker="*", c="#f59e0b", edgecolors="white", lw=0.7, zorder=7, label=f"ELG-36 at 2,118 pc (M$_G0$={t_mg0_2118:.2f})")
    axC.scatter([t_bprp0], [t_mg0_1100], s=78, marker="X", c="#ef4444", zorder=6, label=f"If 1,100 pc fg (M$_G0$={t_mg0_1100:.2f}, −1.42m)")
    axC.annotate("", xy=(t_bprp0, t_mg0_1100 - 0.16), xytext=(t_bprp0, t_mg0_2118 + 0.16),
                 arrowprops=dict(arrowstyle="<->", color="#ef4444", lw=1.4, ls="--"))
    axC.text(t_bprp0 - 0.08, 8.40,
             f"ΔM$_G$ = {m['dm_shift']:.2f}m (~{m['sig_fg_050']:.1f}–{m['sig_fg_025']:.1f}σ corr.)\n"
             f"PS1 g=20.89 → (g−r)$_0$={m['gr0_stack']:+.2f}\n"
             f"NGP CMD d = {m['d_phot_bh7like']:.0f}–{m['d_phot_solar']:.0f} pc",
             color="#fca5a5", ha="right", va="center", fontsize=7.4, fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.25", fc="#0b1120", ec="#ef4444", alpha=0.88))
    axC.set_xlim(0.32, 2.30)
    axC.set_ylim(10.0, 2.2)
    axC.grid(True, alpha=0.35)
    axC.legend(loc="upper right", fontsize=7.0, framealpha=0.90, facecolor="#0f172a", edgecolor="#334155")
    axC.set_title("C. Dereddened CMD (Empirical Dust A$_G$ = 0.618)", fontsize=10.3, fontweight="bold", pad=8)
    axC.set_xlabel("(BP − RP)$_0$ (mag)")
    axC.set_ylabel("M$_{G,0}$ (mag)")

    # --- PANEL D: Free-a_init vs Fixed-a_init Natal Kick Survival Curves ---
    axD = fig.add_subplot(gs[1, 0])
    m500, m50, mv = m["mc_free_500"], m["mc_free_50"], m["mc_v404_50"]
    axD.plot(m500["vk_grid"], 100 * m500["rel_surv"], color="#f59e0b", lw=2.5,
             label=f"BH7 free a_init [500, 20k] AU: <{m500['ul90']:.2f} km/s (90%)")
    axD.plot(m50["vk_grid"], 100 * m50["rel_surv"], color="#fb923c", lw=1.9, ls="--",
             label=f"BH7 free a_init [50, 50k] AU: <{m50['ul90']:.2f} km/s (90%)")
    axD.plot(mv["vk_grid"], 100 * mv["rel_surv"], color="#38bdf8", lw=2.0, ls="-.",
             label=f"V404 Cyg [50, 50k] AU: <{mv['ul90']:.2f} km/s (90%)")
    axD.plot(m["vk_fix"], 100 * m["surv_fix"], color="#94a3b8", lw=1.4, ls=":",
             label=f"BH7 fixed a_init~r_now: <{m['vk_fix_90']:.2f} km/s (no widening)")
    axD.axvline(m500["ul90"], color="#f59e0b", lw=1.0, ls=":")
    axD.axvline(m50["ul90"], color="#fb923c", lw=1.0, ls=":")
    axD.set_xlim(0.0, 10.0)
    axD.set_ylim(-2, 106)
    axD.grid(True, alpha=0.35)
    axD.legend(loc="upper right", fontsize=6.9, framealpha=0.88, facecolor="#0f172a", edgecolor="#334155")
    axD.set_title("D. 100k-Trial Natal Kick: Free vs Fixed Pre-Collapse a_init", fontsize=10.1, fontweight="bold", pad=8)
    axD.set_xlabel("Black-Hole Natal Kick Velocity v_kick (km s⁻¹)")
    axD.set_ylabel("Relative Survival Probability (Normalized to v=0, %)")

    # --- PANEL E: 1,416-Star 3D Sightline Dust Wall (Refuting Gaia ap_xp 1,099 pc) ---
    axE = fig.add_subplot(gs[1, 1])
    db = aud["dust_profile_0p5deg"]["bins"]
    d_mids = [x["d_mid_pc"] for x in db]
    ag_med = [x["ag_med"] for x in db]
    ag_q25 = [x["ag_q25"] for x in db]
    ag_q75 = [x["ag_q75"] for x in db]
    axE.fill_between(d_mids, ag_q25, ag_q75, color="#38bdf8", alpha=0.22, label="Sightline IQR (25th–75th pct)")
    axE.plot(d_mids, ag_med, "o-", color="#38bdf8", lw=2.3, ms=5.5, label="0.5° median A$_G$ (1,416 DR4 stars)")
    axE.scatter([m["d_pc"]], [bh["ag"]], s=95, c="#22c55e", edgecolors="white", lw=0.8, zorder=6,
                label=f"Gaia-BH7 (2,118 pc, A$_G$={bh['ag']:.3f})")
    axE.scatter([t["distance_gspphot"]], [t["ag"]], s=105, marker="X", c="#ef4444", zorder=7,
                label=f"ELG-36 ap_xp artifact ({t['distance_gspphot']:.0f} pc, A$_G$={t['ag']:.3f})")
    axE.annotate("Unphysical A$_G$=0.09:\nap_xp stripped dust\nto fit +2.17σ plx!",
                 xy=(t["distance_gspphot"] + 40, t["ag"] + 0.025), xytext=(1250, 0.31),
                 color="#fca5a5", fontsize=7.6, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#ef4444", lw=1.3),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#0b1120", ec="#ef4444", alpha=0.90))
    axE.set_xlim(0, 3900)
    axE.set_ylim(0.0, 0.85)
    axE.grid(True, alpha=0.35)
    axE.legend(loc="lower right", fontsize=6.9, framealpha=0.90, facecolor="#0f172a", edgecolor="#334155")
    axE.set_title("E. 1,416-Star 3D Dust Wall Refutes Gaia ap_xp (1,099 pc)", fontsize=10.1, fontweight="bold", pad=8)
    axE.set_xlabel("Distance d (pc)")
    axE.set_ylabel("Gaia Extinction A$_G$ (mag)")

    # --- PANEL F: Cluster Null Test & Honest 26-BH Look-Elsewhere Ledger ---
    axF = fig.add_subplot(gs[1, 2])
    ann = fld["cluster_overdensity_annuli"]
    dens = [a["dens_per_sqarcmin"] * 1000.0 for a in ann]
    labels_ann = ["0–1'", "1–5'", "5–15'", "15–30'", "30–60'"]
    x_pos = np.arange(len(labels_ann))
    axF.bar(x_pos, dens, width=0.56, color=["#22c55e", "#38bdf8", "#38bdf8", "#38bdf8", "#38bdf8"], edgecolor="#e2e8f0", lw=0.8)
    axF.axhline(dens[-1], color="#94a3b8", ls="--", lw=1.3, label=f"Outer baseline ({dens[-1]:.2f} / 10³ arcmin²)")
    for xp, dval, a in zip(x_pos, dens, ann):
        axF.text(xp, dval + 0.45, f"n={a['n_comov']}", ha="center", va="bottom", fontsize=7.9, color="#e2e8f0")
    axF.set_xticks(x_pos)
    axF.set_xticklabels(labels_ann)
    axF.set_ylim(0, 23.5)
    axF.grid(True, axis="y", alpha=0.35)
    axF.legend(loc="upper left", fontsize=7.2, framealpha=0.88, facecolor="#0f172a", edgecolor="#334155")
    axF.set_title("F. Cluster Null & Honest 26-BH Look-Elsewhere Ledger", fontsize=10.1, fontweight="bold", pad=8)
    axF.set_xlabel("Annulus Around Gaia-BH7 (excluding ELG-36)")
    axF.set_ylabel("Comoving Stars / 10³ arcmin²")

    ledger = (
        "HONEST EMPIRICAL FAR (26-BH SWEEP)\n"
        f"• Local 5.66\" cone: 1 in 203k (0/50k)\n"
        f"• BH7 ≤100k AU:     1 in {int(round(1/m['p_bh7_100k'])):,}\n"
        f"• 25 clean BH ≤12k: 1 in {int(round(1/m['p_clean25_12k']))} (0.67%)\n"
        f"• 25 clean ≤100k:   {100*m['p_clean25_100k']:.1f}% (all26 ≤12k: 1/25)\n"
        f"• Comoving <120\":   0 stars (no cluster)\n"
        f"• Credit: @WoshuaJolk PR #973 audit"
    )
    axF.text(
        0.34, 0.84, ledger, transform=axF.transAxes, fontsize=6.7, family="monospace",
        color="#e2e8f0", va="top",
        bbox=dict(boxstyle="round,pad=0.32", fc="#0b1120", ec="#38bdf8", alpha=0.92)
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved publication plate: {out_png} ({out_png.stat().st_size:,} bytes)")


def make_annotated_cutout(b, img_path, out_webp):
    if not img_path or not img_path.exists():
        return
    bh = b["bh_primary"]
    t = b["tertiary_elg36"]
    im = np.array(Image.open(img_path))
    half = 19.8
    cosd = math.cos(math.radians(bh["dec"]))
    dra = (t["ra"] - bh["ra"]) * cosd * 3600.0
    ddec = (t["dec"] - bh["dec"]) * 3600.0

    fig, ax = plt.subplots(figsize=(5.4, 5.4), dpi=130, facecolor="#0b1120")
    ax.imshow(im, extent=[half, -half, -half, half], origin="upper")
    ax.add_patch(Circle((0.0, 0.0), 2.5, fill=False, ec="#38bdf8", lw=2.0))
    ax.add_patch(Circle((dra, ddec), 2.2, fill=False, ec="#f59e0b", lw=2.2))
    ax.annotate("Gaia-BH7\n(14.30 M$_\\odot$ BH)", xy=(-2.4, -1.0), xytext=(-18.6, -15.8),
                ha="right", va="bottom", color="#7dd3fc", fontsize=8.8, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.5),
                bbox=dict(boxstyle="round,pad=0.25", fc="#0b1120", ec="#38bdf8", alpha=0.90))
    ax.annotate("ELG-36 / Gaia-BH7 B\n(5.66\" N · 11,981 AU)", xy=(dra - 2.0, ddec + 0.8), xytext=(-18.6, 17.8),
                ha="right", va="top", color="#fde68a", fontsize=8.8, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#f59e0b", lw=1.5),
                bbox=dict(boxstyle="round,pad=0.25", fc="#0b1120", ec="#f59e0b", alpha=0.90))
    ax.plot([16.8, 6.8], [-16.5, -16.5], color="white", lw=2.5)
    ax.text(11.8, -14.7, "10\" (21,180 AU)", color="white", ha="center", fontsize=8.3, fontweight="bold")
    ax.set_xlim(half, -half)
    ax.set_ylim(-half, half)
    ax.set_title("ELG-36 + Gaia-BH7 · Pan-STARRS1 RGB (39.6\" FOV)", color="#f8fafc", fontsize=10.3, fontweight="bold", pad=8)
    ax.set_xlabel("ΔRA* (arcsec, East left)", color="#e2e8f0")
    ax.set_ylabel("ΔDec (arcsec, North up)", color="#e2e8f0")
    ax.tick_params(colors="#cbd5e1")
    fig.tight_layout()
    tmp_png = out_webp.with_suffix(".tmp.png")
    fig.savefig(tmp_png, dpi=130, facecolor="#0b1120")
    plt.close(fig)
    Image.open(tmp_png).convert("RGB").save(out_webp, "WEBP", quality=84, method=6)
    tmp_png.unlink(missing_ok=True)
    print(f"Saved annotated cutout: {out_webp} ({out_webp.stat().st_size:,} bytes)")


def main():
    bundle_path, img_path, fig_dir = locate_files()
    b = json.loads(bundle_path.read_text())
    m = verify_numbers(b)
    out_png = fig_dir / "elg36_verification_plate.png"
    make_plate(b, m, img_path, out_png)
    if len(sys.argv) >= 3 and sys.argv[1] == "--skydex-assets-dir":
        adir = Path(sys.argv[2])
        adir.mkdir(parents=True, exist_ok=True)
        make_annotated_cutout(b, img_path, adir / "cutout.webp")
        im = Image.open(out_png).convert("RGB")
        im_small = im.resize((1650, 1060), Image.Resampling.LANCZOS)
        for q in (78, 70, 62, 55, 48):
            im_small.save(adir / "plate.webp", "WEBP", quality=q, method=6)
            sz = (adir / "plate.webp").stat().st_size
            if sz <= 145000:
                print(f"Saved SkyDex plate.webp: {sz:,} bytes (q={q})")
                break
        # Also print compact viewer_data series points (0..10 km/s step 0.5) for YAML sync
        print("\nVIEWER_DATA_POINTS:")
        for label, obj in [("bh7_500", m["mc_free_500"]), ("bh7_50", m["mc_free_50"]), ("v404_50", m["mc_v404_50"])]:
            pts = [[round(float(x), 2), round(100.0 * float(np.interp(x, obj["vk_grid"], obj["rel_surv"])), 2)] for x in np.linspace(0.0, 10.0, 21)]
            print(f"  {label}: {pts}")
        pts_fix = [[round(float(x), 2), round(100.0 * float(np.interp(x, m["vk_fix"], m["surv_fix"])), 2)] for x in np.linspace(0.0, 10.0, 21)]
        print(f"  bh7_fix: {pts_fix}")


if __name__ == "__main__":
    main()
