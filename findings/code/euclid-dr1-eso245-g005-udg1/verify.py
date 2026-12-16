#!/usr/bin/env python3
"""Pure Python 3 standard-library verifier for ESO 245-G005-Euclid-UDG1 (Euclid J014548.2-433346).

Run with:
    python3 -I findings/code/euclid-dr1-eso245-g005-udg1/verify.py

Independently recomputes from the bundled CSV and JSON files (no third-party packages,
no network calls):
  1. Host separation (8.337'), East-of-North PA (75.3 deg), projected physical separation
     (4.43 & 4.56 Mpc), exact MER mask RA <-> x conversion (raw 26.358653 deg / -240.63"
     and +3.00" buffered fit edge 26.359803 deg / -237.63" / 4.10' E of host), and HI
     envelope ratios (LVHIS 009; Cote+2000, Koribalski+2018).
  2. Masked-footprint unbinned 2D Elliptical Plummer, Exponential, and Free Sersic
     log-likelihood test statistics (TS, sigma), circularized half-light radii, physical
     kpc sizes, and total member counts directly from the 1,537 unmasked Euclid DR1 MER
     RGB star positions in c01_mer_rgb.csv, plus the tentative +1.68 sigma Western tidal
     wing asymmetry (W=81 vs E=61).
  3. Four-band Euclid TRGB differential luminosity functions, exact Poisson-variance Sobel
     edge responses across every interior bin of all 4 bands, and Bellazzini & Pascale
     (2024, A&A 691, A42) TRGB distance moduli directly from trgb_lfs.json.
  4. Unfiltered raw 9x9 VIS Gaussian FWHM medians, <0.24" point-source fractions, and
     exact two-sample Kolmogorov-Smirnov D statistic directly from the bundled FWHM arrays
     in vis_strips_summary.json.
  5. Symmetric r = 8.34' control ratios, 1D bridge trough contrast (3.26x / 3.3x), and
     MER 12-azimuth ring contrast.
  6. 6-DOF elliptical and 20 fixed-center blank-sky control statistics (exact median 0.075),
     blue-null low-SNR H_E RGB scatter audit, empirical correlated-noise DECam DR10
     extinction and SB limits, and M_V / <mu_V>_e surface brightness consistency.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent


def angsep_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    sd = math.sin(0.5 * (d2 - d1))
    sr = math.sin(0.5 * (r2 - r1))
    a = sd * sd + math.cos(d1) * math.cos(d2) * sr * sr
    return 2.0 * math.degrees(math.asin(min(1.0, math.sqrt(max(0.0, a)))))


def sersic_bn(n: float) -> float:
    """Ciotti & Bertin (1999) asymptotic expansion for Sersic b_n (exact to <1e-4 for n >= 0.36)."""
    return 2.0 * n - 1.0 / 3.0 + 4.0 / (405.0 * n) + 46.0 / (25515.0 * n * n)


def eval_masked_2d_ts(
    stars: list[tuple[float, float]],
    hole_x_max: float,
    r_max: float,
    model: str,
    f_star: float,
    r_h_maj: float,
    eps: float,
    pa_deg: float,
    dx0: float = 0.0,
    dy0: float = 0.0,
    sersic_n: float = 1.0,
    grid_step: float = 6.0,
) -> tuple[float, float, float]:
    """Evaluate exact masked-footprint unbinned 2D Poisson log-likelihood TS = 2*(ln L - ln L_null)."""
    q = 1.0 - eps
    pa_rad = math.radians(pa_deg)
    cp, sp = math.cos(pa_rad), math.sin(pa_rad)
    r_max2 = r_max * r_max
    dA = grid_step * grid_step
    inv_rh = 1.0 / r_h_maj
    inv_q = 1.0 / q
    bn = sersic_bn(sersic_n) if model in ("exponential", "sersic") else 0.0
    inv_n = 1.0 / sersic_n if model in ("exponential", "sersic") else 1.0

    n_steps = int(round(2.0 * r_max / grid_step)) + 1
    coords = [-r_max + i * grid_step for i in range(n_steps)]
    valid_cells = 0
    norm_int = 0.0
    for gy in coords:
        gy2 = gy * gy
        yd = gy - dy0
        for gx in coords:
            if gx < hole_x_max or gx * gx + gy2 > r_max2:
                continue
            valid_cells += 1
            xd = gx - dx0
            ux = xd * sp + yd * cp
            vy = (-xd * cp + yd * sp) * inv_q
            r_ell2 = ux * ux + vy * vy
            if model == "plummer":
                t = 1.0 + r_ell2 * (inv_rh * inv_rh)
                norm_int += 1.0 / (t * t)
            else:
                r_ell = math.sqrt(r_ell2)
                norm_int += math.exp(-bn * ((r_ell * inv_rh) ** inv_n))
    norm_int *= dA
    valid_area = valid_cells * dA
    inv_area = 1.0 / valid_area

    if model == "plummer":
        full_int = math.pi * q * r_h_maj * r_h_maj
    else:
        full_int = (
            2.0
            * math.pi
            * q
            * r_h_maj
            * r_h_maj
            * sersic_n
            * math.gamma(2.0 * sersic_n)
            / (bn ** (2.0 * sersic_n))
        )
    frac_in_mask = norm_int / full_int

    dll = 0.0
    n_used = 0
    for sx, sy in stars:
        if sx < hole_x_max or sx * sx + sy * sy > r_max2:
            continue
        n_used += 1
        xd = sx - dx0
        yd = sy - dy0
        ux = xd * sp + yd * cp
        vy = (-xd * cp + yd * sp) * inv_q
        r_ell2 = ux * ux + vy * vy
        if model == "plummer":
            t = 1.0 + r_ell2 * (inv_rh * inv_rh)
            sprof = (1.0 / (t * t)) / norm_int
        else:
            r_ell = math.sqrt(r_ell2)
            sprof = math.exp(-bn * ((r_ell * inv_rh) ** inv_n)) / norm_int
        val = (1.0 - f_star) + f_star * (sprof / inv_area)
        dll += math.log(val)

    ts = max(0.0, 2.0 * dll)
    bg_per_am2 = (1.0 - f_star) * n_used / (valid_area / 3600.0)
    return ts, frac_in_mask, bg_per_am2


def ks_2samp_stat(a: list[float], b: list[float]) -> float:
    """Exact two-sample Kolmogorov-Smirnov D statistic (pure stdlib)."""
    sa = sorted(a)
    sb = sorted(b)
    na, nb = len(sa), len(sb)
    ia = ib = 0
    max_d = 0.0
    while ia < na and ib < nb:
        va, vb = sa[ia], sb[ib]
        if va <= vb:
            while ia < na and sa[ia] == va:
                ia += 1
        if vb <= va:
            while ib < nb and sb[ib] == vb:
                ib += 1
        d = abs(ia / na - ib / nb)
        if d > max_d:
            max_d = d
    return max_d


def assert_close(label: str, got: float, expected: float, tol: float) -> None:
    if abs(got - expected) > tol:
        raise AssertionError(f"MISMATCH {label}: got {got:.6f}, expected {expected:.6f} (tol {tol})")


def main() -> int:
    vis = json.loads((HERE / "vis_strips_summary.json").read_text(encoding="utf-8"))
    trgb = json.loads((HERE / "trgb_lfs.json").read_text(encoding="utf-8"))
    ctrl = json.loads((HERE / "controls_and_models.json").read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # 1. Host geometry, MER mask RA <-> x parity, and HI envelope ratios
    # ------------------------------------------------------------------
    host = vis["host"]
    tgt = vis["target"]
    sep_am = angsep_deg(host["ra_deg"], host["dec_deg"], tgt["ra_deg"], tgt["dec_deg"]) * 60.0
    cosd_h = math.cos(math.radians(host["dec_deg"]))
    cosd_c = math.cos(math.radians(tgt["dec_deg"]))
    pa_from_host = math.degrees(
        math.atan2((tgt["ra_deg"] - host["ra_deg"]) * cosd_h, tgt["dec_deg"] - host["dec_deg"])
    ) % 360.0
    dx_c01_eso_am = (tgt["ra_deg"] - host["ra_deg"]) * cosd_h * 60.0
    r_proj_lvg = host["d_mpc_lvg"] * 1000.0 * math.radians(sep_am / 60.0)
    r_proj_edd = host["d_mpc_edd"] * 1000.0 * math.radians(sep_am / 60.0)
    ratio_rhi = sep_am / host["hi_r_hi_arcmin"]
    ratio_rmax_lo = sep_am / host["hi_r_max_arcmin"][1]
    ratio_rmax_hi = sep_am / host["hi_r_max_arcmin"][0]

    # Exact MER mask eastern edge RA <-> tangent-x conversion (raw edge & +3.00" fit buffer)
    x_raw_calc = (tgt["mer_mask_raw_east_edge_ra_deg"] - tgt["ra_deg"]) * cosd_c * 3600.0
    x_fit_calc = x_raw_calc + tgt["mer_mask_buffer_arcsec"]
    ra_fit_calc = tgt["ra_deg"] + x_fit_calc / (3600.0 * cosd_c)
    dx_raw_eso_am = (tgt["mer_mask_raw_east_edge_ra_deg"] - host["ra_deg"]) * cosd_h * 60.0
    dx_fit_eso_am = (ra_fit_calc - host["ra_deg"]) * cosd_h * 60.0

    assert_close("sep_arcmin", sep_am, 8.337, 0.002)
    assert_close("pa_from_host", pa_from_host, 75.3, 0.05)
    assert_close("dx_c01_eso_am", dx_c01_eso_am, tgt["c01_eastward_dx_eso_arcmin"], 0.002)
    assert_close("r_proj_lvg_kpc", r_proj_lvg, 10.74, 0.02)
    assert_close("r_proj_edd_kpc", r_proj_edd, 11.06, 0.02)
    assert_close("sep_over_R_HI", ratio_rhi, 1.98, 0.02)
    assert_close("mer_mask_raw_x", x_raw_calc, tgt["mer_mask_raw_east_edge_x_arcsec"], 0.002)
    assert_close("mer_mask_fit_x", x_fit_calc, tgt["mer_mask_fit_east_edge_x_arcsec"], 0.002)
    assert_close("mer_mask_fit_ra", ra_fit_calc, tgt["mer_mask_fit_east_edge_ra_deg"], 1e-5)
    assert_close("mer_mask_raw_dx_eso", dx_raw_eso_am, tgt["mer_mask_raw_east_edge_dx_eso_arcmin"], 0.002)
    assert_close("mer_mask_fit_dx_eso", dx_fit_eso_am, tgt["mer_mask_fit_east_edge_dx_eso_arcmin"], 0.002)
    print(
        f"[1/6 PASS] Host geometry (ESO 245-G005 / LVHIS 009): sep={sep_am:.3f}' (PA={pa_from_host:.1f} deg, "
        f"dx_E={dx_c01_eso_am:.3f}'), R_proj={r_proj_lvg:.2f}/{r_proj_edd:.2f} kpc, "
        f"{ratio_rhi:.2f}x R_HI ({ratio_rmax_lo:.2f}-{ratio_rmax_hi:.2f}x R_max); "
        f"MER mask raw={x_raw_calc:.2f}\" ({dx_raw_eso_am:.2f}' E) / fit={x_fit_calc:.2f}\" ({dx_fit_eso_am:.2f}' E)"
    )

    # ------------------------------------------------------------------
    # 2. Masked-footprint 2D MLE & Western tidal wing from c01_mer_rgb.csv
    # ------------------------------------------------------------------
    stars_all: list[tuple[float, float]] = []
    n_r320_flag = 0
    with (HERE / "c01_mer_rgb.csv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            stars_all.append((float(row["dx_arcsec"]), float(row["dy_arcsec"])))
            n_r320_flag += int(row["in_r320"])
    if len(stars_all) != 1537 or n_r320_flag != 1134:
        raise AssertionError(f"Unexpected RGB counts: total={len(stars_all)}, r320={n_r320_flag}")

    hole_x_max = float(tgt["mer_mask_fit_east_edge_x_arcsec"])
    print("[2/6] Recomputing masked-footprint 2D unbinned MLE likelihoods from 1,537 MER RGB stars:")
    for key in ("plummer_r320", "plummer_r400", "exponential_r320", "exponential_r400", "sersic_r320", "sersic_r400"):
        m = ctrl["mle_fits"][key]
        f_star = m["n_star_in_mask"] / m["n_valid"]
        ts_calc, frac_calc, bg_calc = eval_masked_2d_ts(
            stars=stars_all,
            hole_x_max=hole_x_max,
            r_max=m["r_max"],
            model=m["model"],
            f_star=f_star,
            r_h_maj=m["r_h_maj"],
            eps=m["eps"],
            pa_deg=m["PA"],
            dx0=m["dx"],
            dy0=m["dy"],
            sersic_n=m.get("sersic_n", 1.0),
        )
        rh_circ_calc = m["r_h_maj"] * math.sqrt(1.0 - m["eps"])
        sigma_calc = math.sqrt(ts_calc)
        n_tot_calc = m["n_star_in_mask"] / frac_calc
        assert_close(f"{key}.TS", ts_calc, m["TS"], 0.05)
        assert_close(f"{key}.sigma", sigma_calc, m["sigma"], 0.01)
        assert_close(f"{key}.r_h_circ", rh_circ_calc, m["r_h_circ"], 0.01)
        assert_close(f"{key}.n_tot", n_tot_calc, m["n_star_total_inf"], 0.08)
        assert_close(f"{key}.bg", bg_calc, m["bg_per_am2"], 0.02)
        assert_close(f"{key}.frac_in_mask", frac_calc, m["frac_profile_in_mask"], 0.002)
        rh_kpc_lvg = host["d_mpc_lvg"] * 1000.0 * math.radians(rh_circ_calc / 3600.0)
        rh_kpc_edd = host["d_mpc_edd"] * 1000.0 * math.radians(rh_circ_calc / 3600.0)
        print(
            f"      {key:16s}: TS={ts_calc:6.2f} ({sigma_calc:5.2f} sigma), r_h,circ={rh_circ_calc:5.2f}\" "
            f"({rh_kpc_lvg:.2f}/{rh_kpc_edd:.2f} kpc), N*_tot={n_tot_calc:5.1f}, PA={m['PA']:.1f} deg"
        )

    # Recompute tentative Western tidal wing two-sample Poisson Z directly from c01_mer_rgb.csv
    wing_cfg = ctrl["western_tidal_wing_check"]
    x_lo, x_hi = wing_cfg["strip_x_arcsec"]
    y_lim = wing_cfg["strip_abs_dy_arcsec_max"]
    n_west = sum(1 for sx, sy in stars_all if -x_hi <= sx <= -x_lo and abs(sy) <= y_lim)
    n_east = sum(1 for sx, sy in stars_all if x_lo <= sx <= x_hi and abs(sy) <= y_lim)
    z_wing = (n_west - n_east) / math.sqrt(n_west + n_east)
    assert n_west == wing_cfg["n_west"] and n_east == wing_cfg["n_east"]
    assert_close("western_wing_Z", z_wing, wing_cfg["two_sample_poisson_z"], 0.005)
    print(
        f"[2/6 PASS] All 6 masked-footprint 2D likelihoods match exact decimal parity; "
        f"Western wing ([100\", 237.6\"] x |dy|<=60\"): W={n_west} vs E={n_east} (two-sample Poisson Z=+{z_wing:.2f} sigma)"
    )

    # ------------------------------------------------------------------
    # 3. 4-Band Euclid TRGB Sobel Parity (EVERY interior bin) & Bellazzini+2024 DM
    # ------------------------------------------------------------------
    area_ratio = float(trgb["sobel_area_ratio"])
    n_sobel_checked = 0
    for bname, bins in trgb["bands"].items():
        for i, row in enumerate(bins):
            assert_close(f"{bname}[{i}].net", row["core"] - row["bg"], row["net"], 0.06)
        for i in range(1, len(bins) - 1):
            num = bins[i + 1]["net"] - bins[i - 1]["net"]
            den = math.sqrt(
                max(
                    bins[i + 1]["core"]
                    + bins[i - 1]["core"]
                    + area_ratio * (bins[i + 1]["bg"] + bins[i - 1]["bg"]),
                    1e-6,
                )
            )
            sobel_calc = num / den
            assert_close(f"{bname}[{i}].sobel_snr", sobel_calc, bins[i]["sobel_snr"], 0.01)
            n_sobel_checked += 1

    tsum = trgb["trgb_summary"]
    ie_s = tsum["I_E,0"]
    dm_ie = ie_s["m_trgb_ab"] - ie_s["M_trgb_ab"]
    dm_ie_err = math.hypot(ie_s["m_trgb_err"], ie_s["M_trgb_err"])
    d_ie_mpc = 10.0 ** ((dm_ie - 25.0) / 5.0)
    d_ie_err = d_ie_mpc * (math.log(10.0) / 5.0) * dm_ie_err
    assert_close("DM_TRGB(I_E)", dm_ie, ie_s["dm"], 0.005)
    assert_close("DM_TRGB_err", dm_ie_err, ie_s["dm_err"], 0.005)
    assert_close("D_TRGB_Mpc", d_ie_mpc, ie_s["d_mpc"], 0.01)
    assert_close("D_TRGB_err_Mpc", d_ie_err, ie_s["d_mpc_err"], 0.01)

    dm_ye = tsum["Y_E,0"]["m_trgb_ab"] - tsum["Y_E,0"]["M_trgb_ab"]
    dm_je_lo = tsum["J_E,0"]["m_trgb_ab_range"][0] - tsum["J_E,0"]["M_trgb_ab"]
    dm_je_hi = tsum["J_E,0"]["m_trgb_ab_range"][1] - tsum["J_E,0"]["M_trgb_ab"]
    dm_je_mid = math.floor(0.5 * (dm_je_lo + dm_je_hi) * 100.0 + 0.5) / 100.0
    dm_he_lo = tsum["H_E,0"]["m_trgb_ab_range"][0] - tsum["H_E,0"]["M_trgb_ab"]
    dm_he_hi = tsum["H_E,0"]["m_trgb_ab_range"][1] - tsum["H_E,0"]["M_trgb_ab"]
    dm_he_mid = math.floor(0.5 * (dm_he_lo + dm_he_hi) * 100.0 + 0.5) / 100.0

    assert_close("DM_TRGB(Y_E)", dm_ye, tsum["Y_E,0"]["dm"], 0.005)
    assert_close("DM_TRGB(J_E)_lo", dm_je_lo, tsum["J_E,0"]["dm_range"][0], 0.005)
    assert_close("DM_TRGB(J_E)_hi", dm_je_hi, tsum["J_E,0"]["dm_range"][1], 0.005)
    assert_close("DM_TRGB(J_E)_mid", dm_je_mid, tsum["J_E,0"]["dm_mid"], 0.005)
    assert_close("DM_TRGB(H_E)_lo", dm_he_lo, tsum["H_E,0"]["dm_range"][0], 0.005)
    assert_close("DM_TRGB(H_E)_hi", dm_he_hi, tsum["H_E,0"]["dm_range"][1], 0.005)
    assert_close("DM_TRGB(H_E)_mid", dm_he_mid, tsum["H_E,0"]["dm_mid"], 0.005)
    print(
        f"[3/6 PASS] 4-band Euclid TRGB ({n_sobel_checked} interior Sobel bins exact to <=0.01; "
        f"Bellazzini & Pascale 2024 M_IE=-3.30+/-0.05): DM(I_E)={dm_ie:.2f}+/-{dm_ie_err:.2f} "
        f"(D={d_ie_mpc:.2f}+/-{d_ie_err:.2f} Mpc); NISP DM(Y/J/H)={dm_ye:.2f} / "
        f"{dm_je_lo:.2f}-{dm_je_hi:.2f} (mid {dm_je_mid:.2f}) / {dm_he_lo:.2f}-{dm_he_hi:.2f} (mid {dm_he_mid:.2f})"
    )

    # ------------------------------------------------------------------
    # 4. Raw 9x9 VIS FWHM medians & exact two-sample KS D statistic
    # ------------------------------------------------------------------
    fraw = vis["fwhm_raw_arrays_100as_cutout"]
    med_core = statistics.median(fraw["core_23p5_26p8"])
    med_fld = statistics.median(fraw["field_23p5_26p8"])
    med_psf = statistics.median(fraw["psf_stars"])
    med_rgb = statistics.median(fraw["core_rgb"])
    frac_rgb_lt024 = sum(1 for x in fraw["core_rgb"] if x < 0.24) / len(fraw["core_rgb"])
    ks_d = ks_2samp_stat(fraw["core_23p5_26p8"], fraw["field_23p5_26p8"])
    assert_close("FWHM_med_core", med_core, 0.206, 0.002)
    assert_close("FWHM_med_field", med_fld, 0.289, 0.002)
    assert_close("FWHM_med_psf", med_psf, 0.189, 0.002)
    assert_close("FWHM_med_rgb", med_rgb, 0.196, 0.002)
    assert_close("KS_D_core_vs_field", ks_d, 0.2344, 0.001)
    print(
        f"[4/6 PASS] Raw 0.10\"/px VIS 9x9 FWHM: unfiltered core={med_core:.3f}\" (N={len(fraw['core_23p5_26p8'])}) "
        f"vs field={med_fld:.3f}\" (N={len(fraw['field_23p5_26p8'])}, KS D={ks_d:.4f}); "
        f"PSF stars={med_psf:.3f}\" (N={len(fraw['psf_stars'])}); core RGB={med_rgb:.3f}\" ({frac_rgb_lt024*100:.1f}% < 0.24\")"
    )

    # ------------------------------------------------------------------
    # 5. Symmetric r = 8.34' controls, 1D bridge trough (3.26x / 3.3x) & MER ring
    # ------------------------------------------------------------------
    sym = vis["symmetric_83am"]
    n_peak = sym["C01_Peak_8.3amE"]["local_5sig"]["n_pt_012_025"]
    ctrl_counts = [sym[k]["local_5sig"]["n_pt_012_025"] for k in ("Sym_N_8.3am", "Sym_S_8.3am", "Sym_W_8.3am", "Sym_OppWSW_8.3am", "Outer_E_13.5amE")]
    trough_pts = [p["n_pt_local"] for p in vis["east_axis_profile_dec_m43p5629"] if 4.4 <= p["dx_eso_am"] <= 5.3]
    trough_ratio = n_peak / min(trough_pts)
    ring = vis["mer_azimuthal_ring_r8p337am"]
    for r in ring:
        assert_close(f"ring.{r['label']}", r["n_rgb"] / r["unmasked_area_arcmin2"], r["density_per_arcmin2"], 0.02)
    ring_c01 = [r["n_rgb"] / r["unmasked_area_arcmin2"] for r in ring if r["label"] == "C01"][0]
    ring_non = [r["n_rgb"] / r["unmasked_area_arcmin2"] for r in ring if r["label"] != "C01"]
    assert n_peak == 75 and min(ctrl_counts) == 4 and max(ctrl_counts) == 15
    assert_close("bridge_trough_ratio", trough_ratio, 3.2609, 0.005)
    assert_close("mer_ring_c01", ring_c01, 30.91, 0.05)
    print(
        f"[5/6 PASS] Detachment proof: raw VIS peak={n_peak} vs symmetric controls={ctrl_counts} "
        f"({n_peak/max(ctrl_counts):.1f}x-{n_peak/min(ctrl_counts):.1f}x); "
        f"1D bridge trough={trough_pts} ({trough_ratio:.2f}x / 3.3x drop); "
        f"MER ring C01={ring_c01:.1f} vs 12 azimuths={min(ring_non):.1f}-{max(ring_non):.1f} /arcmin^2"
    )

    # ------------------------------------------------------------------
    # 6. Null controls (exact 0.075 median), blue-null H_E scatter, DECam SB & <mu_V>_e
    # ------------------------------------------------------------------
    c6 = ctrl["null_controls"]["ellip_6dof_blank_sky_10"]
    c20 = ctrl["null_controls"]["circ_fixed_blank_sky_20"]
    med_c6 = statistics.median(c6)
    med_c20 = statistics.median(c20)
    assert_close("6dof_max_TS", max(c6), ctrl["null_controls"]["ellip_6dof_blank_sky_10_max"], 0.001)
    assert_close("6dof_med_TS", med_c6, ctrl["null_controls"]["ellip_6dof_blank_sky_10_median"], 0.001)
    assert_close("20ctrl_max_TS", max(c20), ctrl["null_controls"]["circ_fixed_blank_sky_20_max"], 0.001)
    assert_close("20ctrl_med_TS", med_c20, ctrl["null_controls"]["circ_fixed_blank_sky_20_median"], 0.001)

    bn_stars = ctrl["null_controls"]["blue_null_core_stars_r35as"]
    max_h_snr = max(s["h_snr"] for s in bn_stars)
    min_h_snr = min(s["h_snr"] for s in bn_stars)
    n_red_ij = sum(1 for s in bn_stars if s["ij0"] is not None and 0.59 <= s["ij0"] <= 0.80)
    assert len(bn_stars) == 10 and max_h_snr <= 2.25 and n_red_ij == 6

    decam = ctrl["decam_dr10_empirical_sb"]
    for b in ("g", "r", "z"):
        assert_close(f"A_{b}", decam["ext_coeff_sfd"][b] * decam["ebv_sfd"], decam[b]["A_band"], 0.0005)

    lum = ctrl["luminosity_and_sb"]
    rh_c = ctrl["mle_fits"]["plummer_r320"]["r_h_circ"]
    mu_lvg = lum["M_V_adopted"] + host["dm_lvg"] + 2.5 * math.log10(2.0 * math.pi * rh_c * rh_c)
    mu_edd = lum["M_V_adopted"] + host["dm_edd"] + 2.5 * math.log10(2.0 * math.pi * rh_c * rh_c)
    assert_close("mu_V_eff_4p43", mu_lvg, lum["mu_V_eff_at_4p43Mpc"], 0.01)
    assert_close("mu_V_eff_4p56", mu_edd, lum["mu_V_eff_at_4p56Mpc"], 0.01)
    print(
        f"[6/6 PASS] Controls & physics: 6-DOF blank max={max(c6):.2f} (med={med_c6:.2f}), "
        f"20-ctrl blank max={max(c20):.2f} (med={med_c20:.3f}), "
        f"blue-null r<=35\" H_E SNR={min_h_snr:.2f}-{max_h_snr:.2f} ({n_red_ij}/10 RGB in I-J), "
        f"DECam 10\"x10\" 3sig g/r/z > {decam['g']['mu_3sig_10x10_emp']}/{decam['r']['mu_3sig_10x10_emp']}/{decam['z']['mu_3sig_10x10_emp']}, "
        f"M_V={lum['M_V_adopted']:.1f}+/-{lum['M_V_err']:.1f} -> <mu_V>_e={mu_lvg:.2f}/{mu_edd:.2f} mag/arcsec^2"
    )
    print("\nALL 6 VERIFICATION CHECKS PASSED WITH ZERO DISCREPANCIES.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
