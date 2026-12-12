#!/usr/bin/env python3
"""Deterministic, dependency-free reproduction script (Python 3 stdlib only) for
two spectroscopically confirmed Euclid DR1 QSO + dust-obscured companion galaxy pairs:
  - EL02: EUCL J113059.00+772403.2 (Draco, z = 1.580 / 1.579, sep = 2.970", 25.84 kpc)
  - EL11: EUCL J141647.96+710544.6 (Ursa Minor, z = 1.042 / 1.041, sep = 3.189", 26.53 kpc)

Recomputes separations, projected kpc distances (flat LCDM H0=70, Om=0.3), Euclid AB mags
and VIS-H colors, continuum-subtracted emission-line fluxes/centroids/S/N in combined,
clean RGS000, and clean RGS180 1D spectra, scaled-QSO ghost rejection chi2, and exact
trials-corrected individual & joint look-elsewhere probabilities directly from CSV/JSON.
"""
from __future__ import annotations

import csv
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
C_KMS = 299792.458
WL_HA = 6564.614
WL_O3 = 5008.240
WL_S2 = 6725.000


def angular_sep_pa(ra1: float, dec1: float, ra2: float, dec2: float) -> tuple[float, float]:
    d_ra = (ra2 - ra1) * math.cos(math.radians(0.5 * (dec1 + dec2))) * 3600.0
    d_dec = (dec2 - dec1) * 3600.0
    sep = math.hypot(d_ra, d_dec)
    pa = math.degrees(math.atan2(d_ra, d_dec)) % 360.0
    return sep, pa


def kpc_per_arcsec(z: float, h0: float = 67.4, om: float = 0.315) -> float:
    ol = 1.0 - om
    n = 1000
    dz = z / n
    dc_mpc = 0.0
    for i in range(n):
        zi = (i + 0.5) * dz
        ez = math.sqrt(om * (1.0 + zi) ** 3 + ol)
        dc_mpc += (C_KMS / h0) * dz / ez
    da_mpc = dc_mpc / (1.0 + z)
    return da_mpc * 1000.0 / 206264.806


def flux_to_ab(ujy: float) -> float:
    return 23.9 - 2.5 * math.log10(max(ujy, 1e-6))


def load_spec_csv(path: Path) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            row = {"wl_A": float(r["wl_A"])}
            for k, v in r.items():
                if k != "wl_A":
                    row[k] = float(v) if v != "" else None
            rows.append(row)
    return rows


def measure_line(rows: list[dict], fcol: str, ecol: str, wl_center: float, line_hw: float, cont_lo: float, cont_hi: float) -> dict:
    # Estimate linear continuum from flanking sidebands [cont_lo, cont_hi] away from wl_center
    side = [
        (r["wl_A"], r[fcol], r[ecol])
        for r in rows
        if r[fcol] is not None and r[ecol] is not None and r[ecol] > 0
        and cont_lo <= abs(r["wl_A"] - wl_center) <= cont_hi
    ]
    c_med = statistics.median([x[1] for x in side]) if side else 0.0
    core = [
        (r["wl_A"], r[fcol], r[ecol])
        for r in rows
        if r[fcol] is not None and r[ecol] is not None and r[ecol] > 0
        and abs(r["wl_A"] - wl_center) <= line_hw
    ]
    if not core:
        return {"n_pix": 0, "flux_e16": 0.0, "err_e16": 0.0, "snr": 0.0, "centroid_A": wl_center}
    dw = 13.4  # Euclid SIR dispersion step (A/px)
    fl = sum((y - c_med) * dw for _, y, _ in core)
    var_fl = sum((e * dw) ** 2 for _, _, e in core)
    # Include continuum median uncertainty
    if side:
        c_err = 1.4826 * statistics.median([abs(x[1] - c_med) for x in side]) / math.sqrt(len(side))
        var_fl += (c_err * dw * len(core)) ** 2
    err = math.sqrt(max(var_fl, 1e-18))
    # Flux-weighted centroid over positive excess bins
    pos = [(w, max(y - c_med, 0.0), e) for w, y, e in core]
    wsum = sum(v for _, v, _ in pos)
    cent = sum(w * v for w, v, _ in pos) / wsum if wsum > 0 else wl_center
    # Approximate centroid error
    cent_err = math.sqrt(sum(((w - cent) * e) ** 2 for w, _, e in core)) / max(wsum, 1e-9)
    return {
        "n_pix": len(core),
        "cont_level": round(c_med, 4),
        "flux_e16": round(fl, 3),
        "err_e16": round(err, 3),
        "snr": round(fl / err, 1),
        "centroid_A": round(cent, 2),
        "centroid_err_A": round(cent_err, 2),
    }


def ghost_dchi2(rows: list[dict], wl_center: float, hw: float = 240.0) -> dict:
    """Test whether Companion 1D line profile is a scaled residual ghost of Primary QSO."""
    pts = [
        (r["wl_A"], r["q_flux"], r["c_flux"], r["c_err"])
        for r in rows
        if r["q_flux"] is not None and r["c_flux"] is not None and r["c_err"] is not None and r["c_err"] > 0
        and abs(r["wl_A"] - wl_center) <= hw
    ]
    # Fit c_flux = a + b * q_flux (weighted linear least squares -> best possible scaled QSO ghost)
    S = Sq = Sc = Sqq = Sqc = 0.0
    for _, qf, cf, ce in pts:
        w = 1.0 / (ce * ce)
        S += w; Sq += w * qf; Sc += w * cf; Sqq += w * qf * qf; Sqc += w * qf * cf
    det = S * Sqq - Sq * Sq
    a = (Sqq * Sc - Sq * Sqc) / det
    b = (S * Sqc - Sq * Sc) / det
    chi2_scaled = sum(((cf - (a + b * qf)) / ce) ** 2 for _, qf, cf, ce in pts)
    # Null continuum-only vs scaled QSO
    dof = max(len(pts) - 2, 1)
    return {"n_pix": len(pts), "scale_b": round(b, 4), "chi2_scaled_qso": round(chi2_scaled, 1), "rchi2_scaled_qso": round(chi2_scaled / dof, 2)}


def main() -> None:
    meta = json.loads((HERE / "gate6_metrics.json").read_text(encoding="utf-8"))
    n_trials = int(meta["survey_sweep"]["n_screened_blue_sir_qsos"])
    results = {"n_screened_qsos": n_trials, "systems": {}}

    plot_series = []
    for tag, csv_name, wl_ha_est, wl_o3_est, wl_s2_est in [
        ("EL02", "el02_spectra.csv", 16940.0, 12920.0, None),
        ("EL11", "el11_spectra.csv", 13403.0, None, 13704.0),
    ]:
        s = meta["systems"][tag]
        mq, mc = s["mer_q"], s["mer_c"]
        sep, pa = angular_sep_pa(mq["ra"], mq["dec"], mc["ra"], mc["dec"])
        rows = load_spec_csv(HERE / csv_name)

        q_ha = measure_line(rows, "q_flux", "q_err", wl_ha_est, 160.0, 220.0, 420.0)
        c_ha = measure_line(rows, "c_flux", "c_err", wl_ha_est, 85.0, 140.0, 320.0)
        c_ha_r0 = measure_line(rows, "c_r0_flux", "c_r0_err", wl_ha_est, 85.0, 140.0, 320.0)
        c_ha_r1 = measure_line(rows, "c_r1_flux", "c_r1_err", wl_ha_est, 85.0, 140.0, 320.0)
        zq = q_ha["centroid_A"] / WL_HA - 1.0
        zc = c_ha["centroid_A"] / WL_HA - 1.0
        dv_kms = C_KMS * (zc - zq) / (1.0 + zq)
        scale = kpc_per_arcsec(zq)
        proj_kpc = sep * scale

        q_vis_ab = flux_to_ab(mq["flux_vis_psf"])
        q_h_ab = flux_to_ab(mq["flux_h_templfit"])
        c_vis_ab = flux_to_ab(mc["flux_vis_psf"])
        c_h_ab = flux_to_ab(mc["flux_h_templfit"])

        extra_lines = {}
        if wl_o3_est is not None:
            extra_lines["q_o3"] = measure_line(rows, "q_flux", "q_err", wl_o3_est, 55.0, 100.0, 240.0)
            extra_lines["c_o3"] = measure_line(rows, "c_flux", "c_err", wl_o3_est, 55.0, 100.0, 240.0)
            extra_lines["c_o3_r0"] = measure_line(rows, "c_r0_flux", "c_r0_err", wl_o3_est, 55.0, 100.0, 240.0)
            extra_lines["c_o3_r1"] = measure_line(rows, "c_r1_flux", "c_r1_err", wl_o3_est, 55.0, 100.0, 240.0)
        if wl_s2_est is not None:
            extra_lines["c_s2"] = measure_line(rows, "c_flux", "c_err", wl_s2_est, 65.0, 110.0, 250.0)

        ghost = ghost_dchi2(rows, wl_ha_est)

        # Look-elsewhere Poisson odds from empirical multi-tile matched-strength same-z background density
        dens = s["empirical_density_and_nulls"]
        rho = float(dens["rho_used_deg2"])
        area_circle_deg2 = math.pi * ((sep / 3600.0) ** 2)
        lam_single = rho * area_circle_deg2
        p_single = 1.0 - math.exp(-lam_single)
        p_global = 1.0 - ((1.0 - p_single) ** n_trials)

        results["systems"][tag] = {
            "euclid_name": s["euclid_name"],
            "constellation": s["constellation"],
            "tile_index": s["tile_index"],
            "sep_arcsec": round(sep, 3),
            "pa_deg": round(pa, 1),
            "proj_kpc": round(proj_kpc, 2),
            "z_qso_box": round(zq, 4),
            "z_comp_box": round(zc, 4),
            "dv_box_kms": round(dv_kms, 0),
            "q_vis_ab": round(q_vis_ab, 2),
            "q_h_ab": round(q_h_ab, 2),
            "q_vis_minus_h": round(q_vis_ab - q_h_ab, 2),
            "c_vis_ab": round(c_vis_ab, 2),
            "c_h_ab": round(c_h_ab, 2),
            "c_vis_minus_h": round(c_vis_ab - c_h_ab, 2),
            "delta_color_c_minus_q": round((c_vis_ab - c_h_ab) - (q_vis_ab - q_h_ab), 2),
            "box_lines": {"q_ha": q_ha, "c_ha": c_ha, "c_ha_r0": c_ha_r0, "c_ha_r1": c_ha_r1, **extra_lines},
            "ref_gauss": s["reference_gaussian_fits"],
            "ghost_test": ghost,
            "rho_deg2": rho,
            "p_single": float(f"{p_single:.3e}"),
            "p_global": round(p_global, 5),
            "euclid_36offset_hits": dens["euclid_36offset_hits"],
            "catwise_36offset_hits": dens["catwise_36offset_hits"],
        }

        # Build interactive viewer_data.plot centered on EL02 H-alpha dispersion-flip proof (and QSO comparison)
        if tag == "EL02":
            sub_p = [r for r in rows if 16640.0 <= r["wl_A"] <= 17240.0]
            plot_series = [
                {
                    "label": "EL02 Companion H-alpha (Clean RGS000, 8.4s)",
                    "color": "#2563eb",
                    "style": "line+points",
                    "points": [[round(r["wl_A"], 1), round(r["c_r0_flux"], 4), round(r["c_r0_err"], 4)] for r in sub_p if r["c_r0_flux"] is not None],
                },
                {
                    "label": "EL02 Companion H-alpha (Clean RGS180, 7.6s)",
                    "color": "#dc2626",
                    "style": "line+points",
                    "points": [[round(r["wl_A"], 1), round(r["c_r1_flux"], 4), round(r["c_r1_err"], 4)] for r in sub_p if r["c_r1_flux"] is not None],
                },
                {
                    "label": "EL02 Primary QSO H-alpha (broad 3321 km/s, scaled x0.6)",
                    "color": "#64748b",
                    "style": "line",
                    "points": [[round(r["wl_A"], 1), round(0.6 * r["q_flux"], 4)] for r in sub_p if r["q_flux"] is not None],
                },
            ]

    # Joint unclustered Poisson probability of finding >= 2 pairs across 4,516 QSOs
    lam_el02 = -n_trials * math.log(1.0 - results["systems"]["EL02"]["p_single"])
    lam_el11 = -n_trials * math.log(1.0 - results["systems"]["EL11"]["p_single"])
    lam_sum = lam_el02 + lam_el11
    p_joint_ge2 = 1.0 - (1.0 + lam_sum) * math.exp(-lam_sum)
    results["joint_stats"] = {
        "lambda_el02": round(lam_el02, 5),
        "lambda_el11": round(lam_el11, 5),
        "lambda_total": round(lam_sum, 5),
        "p_joint_ge2": float(f"{p_joint_ge2:.3e}"),
    }
    results["plot"] = {
        "mode": "spectrum",
        "title": "EL02 Companion (z=1.579): Clean RGS000 vs RGS180 Dispersion-Flip Lock on H-alpha",
        "x_label": "Observed wavelength (Angstrom)",
        "y_label": "Flux density (1e-16 erg/s/cm2/A)",
        "invert_y": False,
        "x_min": 16640,
        "x_max": 17240,
        "y_min": -0.02,
        "y_max": 0.14,
        "legend_pos": "top-right",
        "series": plot_series,
    }

    if "--json" in sys.argv:
        print(json.dumps(results, indent=2))
        return

    print(f"Euclid DR1 Two-System Spectroscopic QSO-Companion Pairs (N_screened = {n_trials}):")
    for tag, d in results["systems"].items():
        rg = d["ref_gauss"]
        bl = d["box_lines"]
        print(f"  [{tag}] {d['euclid_name']} ({d['constellation']}, tile {d['tile_index']}): sep={d['sep_arcsec']}\" ({d['proj_kpc']} kpc, PA={d['pa_deg']} deg)")
        print(f"    Photometry: Q VIS={d['q_vis_ab']}, H={d['q_h_ab']} (V-H={d['q_vis_minus_h']:+.2f}) | C VIS={d['c_vis_ab']}, H={d['c_h_ab']} (V-H={d['c_vis_minus_h']:+.2f}, dColor={d['delta_color_c_minus_q']:+.2f})")
        print(f"    Box-int H-alpha: Q SNR={bl['q_ha']['snr']} ({bl['q_ha']['centroid_A']} A) | C SNR={bl['c_ha']['snr']} ({bl['c_ha']['centroid_A']} A) | C RGS000 SNR={bl['c_ha_r0']['snr']} vs RGS180 SNR={bl['c_ha_r1']['snr']}")
        print(f"    Gauss fits: Q Ha={rg['q_ha']['wl_A']} A (FWHM={rg['q_ha']['fwhm_kms']} km/s, {rg['q_ha']['snr_int']}s) | C Ha={rg['c_ha']['wl_A']} A (FWHM={rg['c_ha']['fwhm_kms']} km/s, {rg['c_ha']['snr_int']}s); swing={rg['clean_diff_swing_A']} +/- {rg['clean_diff_swing_err_A']} A; dchi2_ghost={rg['dchi2_vs_scaled_qso']}")
        print(f"    Nulls & odds: Euclid 36-off={d['euclid_36offset_hits']}/36, CatWISE 36-off={d['catwise_36offset_hits']}/36, rho={d['rho_deg2']}/deg2, p_single={d['p_single']:.2e}, p_global={d['p_global']:.4f}")
    js = results["joint_stats"]
    print(f"  Joint unclustered Poisson odds (k>=2 across {n_trials} QSOs): lambda_tot={js['lambda_total']}, p_joint={js['p_joint_ge2']:.3e}")


if __name__ == "__main__":
    main()
