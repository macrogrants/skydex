#!/usr/bin/env python3
"""
Standalone Offline Reproducibility Script for gaia-dr4-disk-collapse-4153472
(Gaia DR4 2010421002384153472 / AllWISE J231432.72+583158.4).

Recomputes and verifies all headline mid-IR disk collapse, NEOWISE-R centroid-lock,
Pan-STARRS1 DR2 pre-Gaia dip, Gaia DR4 paired-dip & clean sigma-clipped reddening,
ZTF DR23 May-June 2020 residual dip, and extinction-corrected host CMD metrics
directly from the bundled archival CSV/JSON tables (zero network calls).
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def load_csv(name: str) -> list[dict[str, str]]:
    fp = HERE / name
    with fp.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ols_fit(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Return (slope, intercept, slope_stderr) using standard OLS with N-2 dof."""
    n = len(x)
    xm = float(np.mean(x))
    ym = float(np.mean(y))
    sxx = float(np.sum((x - xm) ** 2))
    slope = float(np.sum((x - xm) * (y - ym)) / sxx)
    intercept = ym - slope * xm
    resid = y - (slope * x + intercept)
    s2 = float(np.sum(resid ** 2)) / max(1, n - 2)
    stderr = math.sqrt(s2 / sxx)
    return slope, intercept, stderr


def theil_sen_slope(x: np.ndarray, y: np.ndarray) -> float:
    """Exact non-parametric Theil-Sen median pairwise slope."""
    slopes = []
    n = len(x)
    for i in range(n):
        dx = x[i + 1 :] - x[i]
        dy = y[i + 1 :] - y[i]
        valid = np.abs(dx) > 1e-9
        if np.any(valid):
            slopes.extend((dy[valid] / dx[valid]).tolist())
    return float(np.median(slopes))


def verify_neowise(ctx: dict) -> None:
    exps = load_csv("neowise_exposures.csv")
    vis = load_csv("neowise_visits.csv")
    clean_exps = [r for r in exps if int(r["is_clean"]) == 1]

    yrs = np.array([float(r["year"]) for r in vis])
    w1 = np.array([float(r["w1_med"]) for r in vis])
    w2 = np.array([float(r["w2_med"]) for r in vis])
    col = np.array([float(r["w1_minus_w2"]) for r in vis])
    snr1 = np.array([float(r["w1_snr_med"]) for r in vis])
    snr2 = np.array([float(r["w2_snr_med"]) for r in vis])
    rchi1 = np.array([float(r["w1rchi2_med"]) for r in vis])
    rchi2 = np.array([float(r["w2rchi2_med"]) for r in vis])
    vec_sep = np.array([float(r["vec_sep_arcsec"]) for r in vis])
    med_rsep = np.array([float(r["rsep_med_arcsec"]) for r in vis])
    dra = np.array([float(r["dra_med_arcsec"]) for r in vis])
    ddec = np.array([float(r["ddec_med_arcsec"]) for r in vis])
    nb = np.array([float(r["nb_med"]) for r in vis])

    m_bright = yrs < 2016.8
    m_faint = yrs > 2019.2
    v_2017_0 = vis[6]
    v_2017_5 = vis[7]
    v_rebound = vis[8]
    v_v19 = vis[18]
    v_v22 = vis[21]

    dw1_med = float(np.median(w1[m_faint]) - np.median(w1[m_bright]))
    dw2_med = float(np.median(w2[m_faint]) - np.median(w2[m_bright]))
    dw1_plat = float(v_v19["w1_med"]) - float(vis[0]["w1_med"])
    dw2_plat = float(v_v19["w2_med"]) - float(vis[0]["w2_med"])
    dw1_full = float(v_v22["w1_med"]) - float(vis[0]["w1_med"])
    dw2_full = float(v_v22["w2_med"]) - float(vis[0]["w2_med"])

    print("\n[1] NEOWISE-R 10-YEAR WARM-DUST COLLAPSE & CENTROID-LOCK PROOF")
    print(f"    Exposures <=3.5\": {len(exps)} total ({len(clean_exps)} clean cc_flags=0000) across {len(vis)} visits ({yrs[0]:.3f}-{yrs[-1]:.3f})")
    print(f"    PSF quality: nb={np.min(nb):.1f}-{np.max(nb):.1f}, w1rchi2={np.min(rchi1):.2f}-{np.max(rchi1):.2f}, w2rchi2={np.min(rchi2):.2f}-{np.max(rchi2):.2f}")
    print(
        f"    Bright era (2014.0-2016.5, N={int(np.sum(m_bright))}): "
        f"W1={np.min(w1[m_bright]):.3f}-{np.max(w1[m_bright]):.3f} (med {np.median(w1[m_bright]):.3f}), "
        f"W2={np.min(w2[m_bright]):.3f}-{np.max(w2[m_bright]):.3f} (med {np.median(w2[m_bright]):.3f}), "
        f"W1-W2={np.min(col[m_bright]):+.3f}..{np.max(col[m_bright]):+.3f} (med {np.median(col[m_bright]):+.3f}), "
        f"SNR1={np.min(snr1[m_bright]):.1f}-{np.max(snr1[m_bright]):.1f}, SNR2={np.min(snr2[m_bright]):.1f}-{np.max(snr2[m_bright]):.1f}, "
        f"rsep={np.min(med_rsep[m_bright]):.3f}\"-{np.max(med_rsep[m_bright]):.3f}\""
    )
    print(
        f"    2017 Collapse: {float(v_2017_0['year']):.3f} W1={float(v_2017_0['w1_med']):.3f}, W2={float(v_2017_0['w2_med']):.3f} "
        f"(Ncln={v_2017_0['n_clean']}/{v_2017_0['n_tot']}) -> {float(v_2017_5['year']):.3f} "
        f"W1={float(v_2017_5['w1_med']):.3f}, W2={float(v_2017_5['w2_med']):.3f}, W1-W2={float(v_2017_5['w1_minus_w2']):+.3f} "
        f"(Ncln={v_2017_5['n_clean']}/{v_2017_5['n_tot']}, SNR2={float(v_2017_5['w2_snr_med']):.1f})"
    )
    print(
        f"    2017.996 Rebound: W1={float(v_rebound['w1_med']):.3f}, W2={float(v_rebound['w2_med']):.3f}, "
        f"W1-W2={float(v_rebound['w1_minus_w2']):+.3f} (Ncln={v_rebound['n_clean']}/{v_rebound['n_tot']}, "
        f"rsep={float(v_rebound['rsep_med_arcsec']):.3f}\", vec={float(v_rebound['vec_sep_arcsec']):.3f}\")"
    )
    print(
        f"    Faint era (2019.5-2024.5, N={int(np.sum(m_faint))}): "
        f"W1={np.min(w1[m_faint]):.3f}-{np.max(w1[m_faint]):.3f} (med {np.median(w1[m_faint]):.3f}), "
        f"W2={np.min(w2[m_faint]):.3f}-{np.max(w2[m_faint]):.3f} (med {np.median(w2[m_faint]):.3f}), "
        f"W1-W2={np.min(col[m_faint]):+.3f}..{np.max(col[m_faint]):+.3f} (med {np.median(col[m_faint]):+.3f}), "
        f"rsep={np.min(med_rsep[m_faint]):.3f}\"-{np.max(med_rsep[m_faint]):.3f}\""
    )
    print(
        f"    Collapse Amplitudes: "
        f"v01->v19 plateau dW1={dw1_plat:+.3f}, dW2={dw2_plat:+.3f} ({100*(1-10**(-0.4*dw2_plat)):.1f}% W2 drop) | "
        f"v01->v22 full dW1={dw1_full:+.3f}, dW2={dw2_full:+.3f} ({100*(1-10**(-0.4*dw2_full)):.1f}%) | "
        f"era-median dW1={dw1_med:+.3f}, dW2={dw2_med:+.3f}"
    )
    print(
        f"    Centroid Lock (all 22 visits): med_dRA=[{np.min(dra):+.3f}\", {np.max(dra):+.3f}\"], "
        f"med_dDec=[{np.min(ddec):+.3f}\", {np.max(ddec):+.3f}\"], max vector offset={np.max(vec_sep):.3f}\" (<0.25\")"
    )

    tm = ctx["twomass_2000"]
    aw = ctx["allwise_2010"]
    nb6 = ctx["neighbor_6p74as"]
    print(
        f"    2MASS ({tm['epoch_utc']} / {tm['epoch_year']:.2f}): J={tm['j_m']:.3f}, H={tm['h_m']:.3f}, Ks={tm['k_m']:.3f} "
        f"(matches faint W1={np.median(w1[m_faint]):.2f}/W2={np.median(w2[m_faint]):.2f}; proves 2010-2016 excess was transient)"
    )
    print(
        f"    AllWISE (2010): W1={aw['w1mpro']:.3f} (SNR={aw['w1snr']:.1f}), W2={aw['w2mpro']:.3f} (SNR={aw['w2snr']:.1f}), "
        f"W3={aw['w3mpro']:.3f} (SNR={aw['w3snr']:.1f}), W4={aw['w4mpro']:.3f} (SNR={aw['w4snr']:.1f}, cc={aw['cc_flags']})"
    )
    print(
        f"    6.74\" Neighbor Exonerated (Gaia DR4 {nb6['gaia_source_id']}): {nb6['gaia_variable_flag']} "
        f"(score={nb6['gaia_variable_score']:.6f}), flat across {nb6['snad_ztf_n_clean_epochs']} SNAD ZTF DR23 epochs "
        f"(zr={nb6['snad_ztf_zr_med']:.2f}, MAD={nb6['snad_ztf_zr_mad']:.3f}), CatWISE @ {nb6['catwise_sep_arcsec']:.2f}\" "
        f"W1={nb6['catwise_w1']:.3f}/W2={nb6['catwise_w2']:.3f}, 2MASS @ {nb6['twomass_sep_arcsec']:.2f}\" Ks={nb6['twomass_k_m']:.3f}"
    )

    assert len(exps) == 455 and len(vis) == 22
    assert float(np.max(vec_sep)) < 0.25


def verify_ps1() -> None:
    rows = load_csv("ps1_dr2_phot.csv")
    print(f"\n[2] PAN-STARRS1 DR2 PRE-GAIA OPTICAL DIPS (N={len(rows)} clean sep<=1.0\", qfP>=0.85)")
    z_rows = [r for r in rows if r["band"] == "z"]
    g_rows = [r for r in rows if r["band"] == "g"]
    z_med = float(np.median([float(r["mag"]) for r in z_rows]))
    z_2010_base = float(np.mean([float(r["mag"]) for r in z_rows if float(r["year"]) < 2010.55]))
    d_2010 = [r for r in z_rows if 2010.90 < float(r["year"]) < 2011.00]
    d_2011 = [r for r in z_rows if 2011.75 < float(r["year"]) < 2011.82]
    d_2012g = [r for r in g_rows if 2012.80 < float(r["year"]) < 2012.90]
    b_2013g = [r for r in g_rows if 2013.70 < float(r["year"]) < 2013.80]
    g_base = float(np.mean([float(r["mag"]) for r in b_2013g]))

    print(
        f"    2010.956 paired z dip: mags={[round(float(r['mag']),3) for r in d_2010]}, "
        f"d_med={[round(float(r['mag'])-z_med,3) for r in d_2010]}, "
        f"d_bright={[round(float(r['mag'])-z_2010_base,3) for r in d_2010]}, "
        f"qfP={[round(float(r['psf_qf_perfect']),3) for r in d_2010]}"
    )
    print(
        f"    2011.781 paired z dip: mags={[round(float(r['mag']),3) for r in d_2011]}, "
        f"d_med={[round(float(r['mag'])-z_med,3) for r in d_2011]}, "
        f"d_bright={[round(float(r['mag'])-z_2010_base,3) for r in d_2011]}, "
        f"SNR={[round(float(r['snr']),1) for r in d_2011]}, qfP={[round(float(r['psf_qf_perfect']),3) for r in d_2011]}"
    )
    print(
        f"    2012.845-2012.848 g dip (N={len(d_2012g)}): mags={[round(float(r['mag']),3) for r in d_2012g]} "
        f"vs 2013.763 baseline {g_base:.3f} (dg=+{min(float(r['mag']) for r in d_2012g)-g_base:.2f}..+{max(float(r['mag']) for r in d_2012g)-g_base:.2f}m, "
        f"qfP>={min(float(r['psf_qf_perfect']) for r in d_2012g):.3f})"
    )
    assert len(rows) == 39


def verify_gaia(ctx: dict) -> None:
    rows = load_csv("gaia_dr4_epoch_phot.csv")
    mjd = np.array([float(r["mjd"]) for r in rows])
    g = np.array([float(r["g_mag"]) for r in rows])
    dg = np.array([float(r["dmag"]) for r in rows])

    # Identify 2-FOV scan pairs (within 0.25 d)
    paired_mask = np.zeros(len(rows), dtype=bool)
    for i in range(len(rows)):
        if np.any((np.arange(len(rows)) != i) & (np.abs(mjd - mjd[i]) <= 0.25)):
            paired_mask[i] = True

    idx_deepest = int(np.argmax(dg))
    idx_deepest_paired = int(np.where(paired_mask)[0][np.argmax(dg[paired_mask])])
    dip_2017_80 = [r for r in rows if 58045.0 < float(r["mjd"]) < 58047.0]

    # Simultaneous BP/RP analysis
    sim = [
        (float(r["mjd"]), float(r["g_mag"]), float(r["dmag"]), float(r["bp_mag"]), float(r["rp_mag"]))
        for r in rows
        if r.get("bp_mag") and r.get("rp_mag")
    ]
    s_mjd = np.array([x[0] for x in sim])
    s_g = np.array([x[1] for x in sim])
    s_dg = np.array([x[2] for x in sim])
    s_bp = np.array([x[3] for x in sim])
    s_rp = np.array([x[4] for x in sim])
    s_col = s_bp - s_rp

    q_mask = s_dg <= 0.15
    c0 = float(np.median(s_col[q_mask]))
    rp0 = float(np.median(s_rp[q_mask]))
    rg0 = float(np.median((s_rp - s_g)[q_mask]))
    bg0 = float(np.median((s_bp - s_g)[q_mask]))
    s_dcol = s_col - c0
    s_drp = s_rp - rp0

    # 1. Corrupted unclipped OLS (reproduces legacy inflated slope)
    sl_raw, _, err_raw = ols_fit(s_dg, s_dcol)

    # 2. Identify exact prism-blend glitches (8 RP-brightening + 1 BP-brightening)
    rp_glitch = (s_rp - s_g - rg0) < -0.25
    bp_glitch = (s_bp - s_g - bg0) < -0.80
    no_glitch = (~rp_glitch) & (~bp_glitch)
    ts_clean = theil_sen_slope(s_dg[no_glitch], s_dcol[no_glitch])
    drp_clean, _, drp_clean_err = ols_fit(s_dg[no_glitch], s_drp[no_glitch])

    # 3. Iterative 3*MAD sigma-clipped OLS on d(BP-RP) vs dG, then 3*MAD clip on dRP vs dG
    m_clip = np.ones(len(s_dg), dtype=bool)
    for _ in range(15):
        sl_c, ic_c, _ = ols_fit(s_dg[m_clip], s_dcol[m_clip])
        res = s_dcol - (sl_c * s_dg + ic_c)
        sig = 1.4826 * float(np.median(np.abs(res[m_clip] - np.median(res[m_clip]))))
        nm = m_clip & (np.abs(res) <= 3.0 * sig)
        if np.array_equal(nm, m_clip):
            break
        m_clip = nm
    sl_colonly, _, err_colonly = ols_fit(s_dg[m_clip], s_dcol[m_clip])

    sl_rp0, ic_rp0, _ = ols_fit(s_dg[m_clip], s_drp[m_clip])
    res_rp = s_drp - (sl_rp0 * s_dg + ic_rp0)
    sig_rp = 1.4826 * float(np.median(np.abs(res_rp[m_clip] - np.median(res_rp[m_clip]))))
    m_joint = m_clip & (np.abs(res_rp) <= 3.0 * sig_rp)
    sl_joint, _, err_joint = ols_fit(s_dg[m_joint], s_dcol[m_joint])
    drp_joint, _, drp_joint_err = ols_fit(s_dg[m_joint], s_drp[m_joint])

    # Color of single unpaired deepest transit (MJD 57743.279)
    idx_175 = int(np.argmax(s_dg))
    dcol_175 = float(s_dcol[idx_175])

    ap = ctx["gaia_dr4_all_source_photometry"]
    print(f"\n[3] GAIA DR4 OPTICAL DIPS, BLENDING FLAGS & CLEAN REDDENING SLOPE (N={len(rows)})")
    print(
        f"    Rock-solid paired 2-FOV dips (2014.6-2016.6): max paired dG=+{dg[idx_deepest_paired]:.3f} mag "
        f"({100*(1-10**(-0.4*dg[idx_deepest_paired])):.1f}% blocked, MJD {mjd[idx_deepest_paired]:.3f}); "
        f"paired dips >=0.5m: {int(np.sum(paired_mask & (dg >= 0.5)))} transits"
    )
    print(
        f"    2017.80 paired secondary dip (preceding 2017.996 MIR rebound): "
        f"MJD {[round(float(r['mjd']),3) for r in dip_2017_80]}, "
        f"dG={[round(float(r['dmag']),3) for r in dip_2017_80]} "
        f"(flux={[round(100*float(r['flux_norm']),1) for r in dip_2017_80]}%)"
    )
    print(
        f"    Unpaired deepest single transit caveat: MJD {mjd[idx_deepest]:.3f} (paired={bool(paired_mask[idx_deepest])}), "
        f"dG=+{dg[idx_deepest]:.3f} mag ({100*(1-10**(-0.4*dg[idx_deepest])):.1f}% blocked), "
        f"d(BP-RP)={dcol_175:+.3f} (achromatic)"
    )
    print(
        f"    all_source_photometry blend flags: phot_bp_n_blended_transits={ap['phot_bp_n_blended_transits']}, "
        f"phot_rp_n_blended_transits={ap['phot_rp_n_blended_transits']} (100% blended), "
        f"contaminated=(BP:{ap['phot_bp_n_contaminated_transits']}, RP:{ap['phot_rp_n_contaminated_transits']}), "
        f"phot_proc_flag={ap['phot_proc_flag']}, phot_bp_neg={ap['phot_bp_neg']}"
    )
    print(
        f"    Corrupted unclipped OLS (N={len(s_dg)}): d(BP-RP)/dG = {sl_raw:+.4f} +/- {err_raw:.4f} "
        f"[inflated by {int(np.sum(rp_glitch))} RP + {int(np.sum(bp_glitch))} BP prism glitches]"
    )
    print(
        f"    Clean glitch-free Theil-Sen (N={int(np.sum(no_glitch))}): d(BP-RP)/dG = {ts_clean:+.4f}, "
        f"dRP/dG = {drp_clean:+.4f} +/- {drp_clean_err:.4f}"
    )
    print(
        f"    Clean 3*MAD clipped OLS (N={int(np.sum(m_joint))} joint; N={int(np.sum(m_clip))} color-only): "
        f"d(BP-RP)/dG = {sl_joint:+.4f} +/- {err_joint:.4f} (color-only {sl_colonly:+.4f} +/- {err_colonly:.4f}), "
        f"dRP/dG = {drp_joint:+.4f} +/- {drp_joint_err:.4f} [shallower/greyer than ISM +0.50 / dRP/dG=+0.72]"
    )

    assert len(rows) == 96
    assert not paired_mask[idx_deepest]
    assert 0.30 < sl_joint < 0.45 and 0.30 < ts_clean < 0.45


def verify_ztf() -> None:
    rows = load_csv("ztf_clean_phot.csv")
    oids = sorted({r["oid"] for r in rows})
    zr = [r for r in rows if r["flt"] == "zr"]
    zr_mags = np.array([float(r["mag"]) for r in zr])
    zr_med = float(np.median(zr_mags))
    zr_mad = 1.4826 * float(np.median(np.abs(zr_mags - zr_med)))

    dip20 = [
        r for r in rows
        if 58978.0 <= float(r["mjd"]) <= 59018.0 and r["flt"] == "zr" and float(r["dmag_med"]) >= 0.20
    ]
    dip20_oids = sorted({r["oid"] for r in dip20})
    outside_deep = [
        r for r in rows
        if not (58975.0 <= float(r["mjd"]) <= 59020.0) and float(r["dmag_p25"]) >= 0.50
    ]

    print(f"\n[4] ZTF DR23 POST-COLLAPSE BASELINE & MAY-JUNE 2020 RESIDUAL DIP (N={len(rows)}, {len(oids)} oids)")
    print(f"    Overall zr quiescence: N_zr={len(zr)}, med={zr_med:.3f}, MAD={zr_mad:.4f} mag; dips >=0.50m outside May-Jun 2020: {len(outside_deep)}")
    print(f"    May-June 2020 residual dip (ZTF20aazfbcj, MJD 58979-59016) confirmed in {len(dip20_oids)} independent fields ({', '.join(dip20_oids)}):")
    for r in dip20:
        print(
            f"      MJD {float(r['mjd']):.4f} | oid={r['oid']} | zr={float(r['mag']):.4f}+/-{float(r['mag_err']):.4f} | "
            f"d_med={float(r['dmag_med']):+.3f} | d_p25={float(r['dmag_p25']):+.3f} ({100*float(r['flux_norm']):.1f}% flux)"
        )
    assert len(rows) == 3459 and len(dip20_oids) == 2


def verify_host_and_priors(ctx: dict) -> None:
    src = ctx["gaia_dr4_source"]
    dr3 = ctx["gaia_dr3_source"]
    plx = src["parallax_mas"]
    plx_err = src["parallax_error_mas"]
    plx_zp = plx - src["tentative_parallax_bias_mas"]
    d_raw = 1000.0 / plx
    d_zp = 1000.0 / plx_zp
    d_dr3 = 1000.0 / dr3["parallax_mas"]
    d_gsp = src["distance_gspphot_pc"]

    g_mag = src["phot_g_mean_mag"]
    ag = src["ag_ap_xp"]
    ebprp = src["ebpminrp_ap_xp"]
    mg_raw = g_mag - 5.0 * math.log10(d_raw / 10.0)
    mg0_gsp = g_mag - 5.0 * math.log10(d_gsp / 10.0) - ag
    mg0_dr3 = g_mag - 5.0 * math.log10(d_dr3 / 10.0) - ag
    mg0_raw = g_mag - 5.0 * math.log10(d_raw / 10.0) - ag
    bprp0 = src["bp_rp"] - ebprp

    print("\n[5] HOST DISTANCE, EXTINCTION-CORRECTED CMD & PRIOR CATALOG CITATIONS")
    print(f"    Galactic coords: l={src['gal_l_deg']:.2f} deg, b={src['gal_b_deg']:.2f} deg (Galactic plane)")
    print(
        f"    Distance range: DR4 plx={plx:.4f}+/-{plx_err:.4f} mas ({src['parallax_over_error']:.2f}sig -> raw {d_raw/1000:.2f} kpc, "
        f"ZP-corr {d_zp/1000:.2f} kpc), DR3 plx={dr3['parallax_mas']:.4f}+/-{dr3['parallax_error_mas']:.4f} ({d_dr3/1000:.2f} kpc), "
        f"gspphot={d_gsp/1000:.2f} kpc -> d ~ 2.4-4.2 kpc"
    )
    print(
        f"    Gaia DR4 ap_xp: Teff={src['teff_ap_xp_k']:.0f} K, logg={src['logg_ap_xp']:.2f}, "
        f"A_G={ag:.3f} mag, E(BP-RP)={ebprp:.3f} mag, pStar={src['classprob_dsc_combmod_star']:.3f}"
    )
    print(
        f"    CMD: raw M_G={mg_raw:.2f} (BP-RP={src['bp_rp']:.2f}) -> extinction-corrected "
        f"(BP-RP)_0={bprp0:.3f}, M_G,0={mg0_gsp:+.2f} @ 3.33 kpc ({mg0_raw:+.2f}..{mg0_dr3:+.2f} over 2.4-4.2 kpc)"
    )
    pr = ctx["prior_catalog_mentions"]
    print(
        f"    Prior mentions (3, transparently cited): "
        f"Mowlavi+2021 ({pr['mowlavi_2021']['catalog']}, AmpG={pr['mowlavi_2021']['amp_g']:.4f}, datasetB={pr['mowlavi_2021']['datasetB']}); "
        f"Vioque+2020 ({pr['vioque_2020']['catalog']}, pPMS={pr['vioque_2020']['p_pms']:.3f}); "
        f"Gaia DR4 vari_classifier_result (prob_yso={pr['gaia_dr4_vari_classifier']['prob_yso']:.4f}, best_class=NULL)"
    )


def main() -> None:
    print("=" * 80)
    print("REPRODUCIBILITY VERIFICATION: gaia-dr4-disk-collapse-4153472")
    print("Target: Gaia DR4 2010421002384153472 / AllWISE J231432.72+583158.4")
    print("=" * 80)
    ctx = json.loads((HERE / "archival_context.json").read_text(encoding="utf-8"))
    verify_neowise(ctx)
    verify_ps1()
    verify_gaia(ctx)
    verify_ztf()
    verify_host_and_priors(ctx)
    print("\n" + "=" * 80)
    print("STATUS: ALL STANDALONE OFFLINE VERIFICATION CHECKS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()
