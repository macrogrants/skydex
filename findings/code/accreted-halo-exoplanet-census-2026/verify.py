#!/usr/bin/env python3
"""
Pure Python 3 standard-library clean-room verifier for SkyDex Hunt #2:
All-Sky 13,942-Host 6D Accreted-Halo Exoplanet Census, Blind TESS Search
Across 58 Confirmed Extragalactic Dwarfs, and Direct False-Positive Refutations.

Run in isolated mode:
    python3 -I verify.py
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path


def _check(cond: bool, msg: str, failures: list[str]) -> None:
    if not cond:
        failures.append(msg)


def _sf(val: object) -> float | None:
    if val is None or val == "":
        return None
    try:
        x = float(val)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def main() -> int:
    here = Path(__file__).resolve().parent
    csv_path = here / "catalog.csv"
    json_path = here / "summary.json"

    failures: list[str] = []
    _check(csv_path.exists(), f"Missing {csv_path.name}", failures)
    _check(json_path.exists(), f"Missing {json_path.name}", failures)
    if failures:
        for f in failures:
            print(f"[FAIL] {f}")
        return 1

    with open(csv_path, newline="", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    data = json.loads(json_path.read_text(encoding="utf-8"))

    # 1. Exact census funnel verification
    fn = data["census_funnel"]
    _check(fn["n_nea_rows"] == 6477, f"n_nea_rows={fn['n_nea_rows']} != 6477", failures)
    _check(fn["n_toi_active_rows"] == 6731, f"n_toi_active_rows={fn['n_toi_active_rows']} != 6731", failures)
    _check(fn["n_ctoi_active_rows"] == 5117, f"n_ctoi_active_rows={fn['n_ctoi_active_rows']} != 5117", failures)
    _check(
        fn["n_nea_rows"] + fn["n_toi_active_rows"] + fn["n_ctoi_active_rows"]
        == fn["n_active_rows_combined"]
        == 18325,
        "Active combined rows sum mismatch",
        failures,
    )
    _check(fn["n_unique_hosts"] == 13942, f"n_unique_hosts={fn['n_unique_hosts']} != 13942", failures)
    _check(fn["n_gaia_dr3_matched"] == 13900, f"n_gaia_dr3_matched={fn['n_gaia_dr3_matched']} != 13900", failures)
    _check(fn["n_valid_6d"] == 11538, f"n_valid_6d={fn['n_valid_6d']} != 11538", failures)
    _check(fn["n_gold_halo_6d"] == 18, f"n_gold_halo_6d={fn['n_gold_halo_6d']} != 18", failures)
    _check(fn["n_silver_boundary_6d"] == 10, f"n_silver_boundary_6d={fn['n_silver_boundary_6d']} != 10", failures)
    _check(fn["n_high_vtan_no_gaia_rv"] == 8, f"n_high_vtan_no_gaia_rv={fn['n_high_vtan_no_gaia_rv']} != 8", failures)
    _check(
        fn["n_gold_halo_6d"] + fn["n_silver_boundary_6d"] + fn["n_high_vtan_no_gaia_rv"] == 36,
        "Vein A kinematic hits sum != 36",
        failures,
    )
    gbc = fn["gold_by_catalog"]
    _check(
        gbc["EXOFOP_CTOI"] == 10 and gbc["EXOFOP_TOI"] == 6 and gbc["NEA_CONFIRMED"] == 2
        and sum(gbc.values()) == 18,
        f"gold_by_catalog mismatch: {gbc}",
        failures,
    )
    _check(fn["known_undisputed_extragalactic_planets"] == 0, "Expected 0 undisputed extragalactic planets", failures)

    # 2. Classic metal-poor disk benchmarks vs Gold Accreted Halo kinematic cuts
    benchmarks = data["classic_metal_poor_benchmarks_6d"]
    bench_by_name = {b["name"]: b for b in benchmarks}
    classic_disk_names = [
        "TOI-561", "LHS 1815", "Kepler-444", "K2-180",
        "HD 155358", "WASP-98", "HD 191939", "TOI-244", "GJ 1061",
    ]
    for nm in classic_disk_names:
        b = bench_by_name.get(nm)
        _check(b is not None, f"Missing classic disk benchmark {nm}", failures)
        if b is not None:
            _check(b["tier"] == "DISK", f"{nm} tier={b['tier']} != DISK", failures)
            _check(b["v_tot_LSR_kms"] < 180.0, f"{nm} v_tot_LSR={b['v_tot_LSR_kms']} >= 180 km/s", failures)
            _check(b["L_z_kpc_kms"] < 0.0, f"{nm} L_z={b['L_z_kpc_kms']} not prograde (< 0)", failures)
            _check(b["ecc"] <= 0.50, f"{nm} ecc={b['ecc']} > 0.50", failures)

    for nm in ("Kapteyn", "TOI-7019"):
        b = bench_by_name.get(nm)
        _check(b is not None and b["tier"] == "GOLD_HALO" and b["v_tot_LSR_kms"] >= 210.0,
               f"Halo control {nm} failed GOLD_HALO cut", failures)

    # 3. Exact refutation metrics on Ross 236 (TOI-5962.01) & BPS CS 31066-0001 (CTOI-268751095.01)
    refs = data["headline_refutations"]
    ross = refs["ross_236_toi_5962_01"]
    _check(ross["tic_id"] == 239541449, "Ross 236 TIC mismatch", failures)
    _check(ross["exofop_disposition"] == "FP (TFOP NEB)", "Ross 236 disposition mismatch", failures)
    _check(ross["refuted_preprint"] == "arXiv:2608.13895", "Ross 236 preprint tag mismatch", failures)
    _check(math.isclose(ross["comoving_companion_sep_arcsec"], 1.71, abs_tol=0.01), "Ross 236 1.71\" mismatch", failures)
    _check(math.isclose(ross["nearby_neighbor_sep_arcsec"], 9.61, abs_tol=0.01), "Ross 236 9.61\" mismatch", failures)
    _check(math.isclose(ross["blind_vein_b_period_d"] / ross["fundamental_period_d"], 3.0, abs_tol=1e-3),
           "Ross 236 3x harmonic ratio mismatch", failures)
    _check(ross["crn_snr_pdc"] >= 24.0 and ross["crn_snr_sap"] >= 25.0,
           "Ross 236 CRN SNR mismatch", failures)
    _check(ross["crn_null_exceed"] == 0, "Ross 236 null_exceed != 0", failures)

    bps = refs["bps_cs_31066_0001_ctoi_268751095_01"]
    _check(bps["tic_id"] == 268751095, "BPS CS 31066-0001 TIC mismatch", failures)
    _check(bps["sector_event"] == 30, "BPS CS 31066-0001 sector != 30", failures)
    _check(math.isclose(bps["delta_pdc_ppm"], -9060.0, abs_tol=1.0), "BPS CS 31066-0001 dPDC mismatch", failures)
    _check(math.isclose(bps["delta_sap_bkg_e_per_s"], 12.8, abs_tol=0.1), "BPS CS 31066-0001 dBKG mismatch", failures)
    _check(bps["v_tot_LSR_kms"] >= 300.0, "BPS CS 31066-0001 v_tot_LSR < 300", failures)

    # 4. Exact Vein B blind TESS search & 95% CL Poisson null upper-limit arithmetic
    vb = data["vein_b_blind_search"]
    _check(vb["n_total_nearby_accreted_halo_dwarfs"] == 305, "Vein B total != 305", failures)
    _check(vb["n_mapped_tic"] == 299, "Vein B TIC != 299", failures)
    _check(vb["n_stars_searched_spoc_2min"] == 58, "Vein B searched != 58", failures)
    _check(sum(vb["substructure_counts_searched"].values()) == 58, "Vein B substructure sum != 58", failures)
    _check(vb["n_crn_triggered"] == 20 and vb["n_crn_passed_total"] == 1 and vb["n_new_planets_detected"] == 0,
           "Vein B detection counts mismatch", failures)

    neg_ln_005 = -math.log(0.05)  # 2.995732273553991
    ul_grid = vb["injection_recovery_upper_limits_95cl"]
    _check(len(ul_grid) == 12, f"Expected 12 injection-recovery grid cells, got {len(ul_grid)}", failures)
    for key, cell in ul_grid.items():
        n_eff = float(cell["n_effective_transiting_planets"])
        n_stars = int(cell["n_stars_searched"])
        mean_p = float(cell["mean_geom_x_det_prob_pct"])
        stored_ul = float(cell["f_occ_95cl_upper_limit_pct"])
        _check(n_stars == 58, f"{key}: n_stars={n_stars} != 58", failures)
        _check(math.isclose(100.0 * n_eff / n_stars, mean_p, abs_tol=0.02),
               f"{key}: mean_geom_x_det_prob_pct mismatch ({100.0*n_eff/n_stars:.3f} vs {mean_p})", failures)
        expected_ul = min(100.0, 100.0 * neg_ln_005 / n_eff)
        _check(math.isclose(expected_ul, stored_ul, abs_tol=0.03),
               f"{key}: -ln(0.05)/N_eff={expected_ul:.2f}% vs stored {stored_ul:.2f}%", failures)

    # Explicit anchor checks for P = 1-3 d headline limits
    _check(math.isclose(ul_grid["Rp11.2_P1-3"]["f_occ_95cl_upper_limit_pct"], 33.51, abs_tol=0.05),
           "Rp11.2 P1-3 limit mismatch", failures)
    _check(math.isclose(ul_grid["Rp4.0_P1-3"]["f_occ_95cl_upper_limit_pct"], 34.43, abs_tol=0.05),
           "Rp4.0 P1-3 limit mismatch", failures)
    _check(math.isclose(ul_grid["Rp2.0_P1-3"]["f_occ_95cl_upper_limit_pct"], 35.38, abs_tol=0.05),
           "Rp2.0 P1-3 limit mismatch", failures)

    # 5. Exact 37-row CSV <-> JSON parity + Gold Halo kinematic cut on every Gold row
    cat_json = data["catalog_37_entries"]
    _check(len(csv_rows) == 37, f"CSV row count {len(csv_rows)} != 37", failures)
    _check(len(cat_json) == 37, f"JSON catalog_37_entries count {len(cat_json)} != 37", failures)

    vein_a_gold_csv = [r for r in csv_rows if r["vein"] == "VEIN_A_CATALOG_CENSUS" and r["kin_tier"] == "GOLD_HALO"]
    vein_a_silver_csv = [r for r in csv_rows if r["vein"] == "VEIN_A_CATALOG_CENSUS" and r["kin_tier"] == "SILVER_BOUNDARY"]
    vein_a_nov_csv = [r for r in csv_rows if r["vein"] == "VEIN_A_CATALOG_CENSUS" and r["kin_tier"] == "HIGH_VTAN_NO_GAIA_RV"]
    vein_b_csv = [r for r in csv_rows if r["vein"] == "VEIN_B_BLIND_TESS_HUNT"]
    _check(len(vein_a_gold_csv) == 18, f"CSV Gold count {len(vein_a_gold_csv)} != 18", failures)
    _check(len(vein_a_silver_csv) == 10, f"CSV Silver count {len(vein_a_silver_csv)} != 10", failures)
    _check(len(vein_a_nov_csv) == 8, f"CSV High-vtan count {len(vein_a_nov_csv)} != 8", failures)
    _check(len(vein_b_csv) == 1, f"CSV Vein B count {len(vein_b_csv)} != 1", failures)

    for r in vein_a_gold_csv:
        vtot = _sf(r["v_tot_LSR_kms"])
        _check(vtot is not None and vtot >= 210.0, f"Gold row {r['planet_id']} v_tot_LSR={vtot} < 210", failures)
    for r in vein_a_silver_csv:
        vtot = _sf(r["v_tot_LSR_kms"])
        _check(vtot is not None and 180.0 <= vtot < 210.0, f"Silver row {r['planet_id']} v_tot_LSR={vtot} out of [180,210)", failures)

    num_cols = [
        "gmag", "M_G", "dist_pc", "ruwe", "period_d", "rade_rearth",
        "v_R_kms", "v_phi_kms", "v_Z_kms", "v_tot_LSR_kms",
        "E_kms2", "L_z_kpc_kms", "ecc", "z_max_kpc",
        "spec_feh", "crn_snr_pdc", "crn_snr_sap", "crn_loto_min_snr",
        "triceratops_fpp", "triceratops_nfpp",
    ]
    for idx, (cr, jr) in enumerate(zip(csv_rows, cat_json)):
        _check(cr["planet_id"] == str(jr["planet_id"]), f"Row {idx} planet_id mismatch", failures)
        _check(cr["gaia_dr3_source_id"] == str(jr["gaia_dr3_source_id"]), f"Row {idx} source_id mismatch", failures)
        _check(cr["kin_tier"] == str(jr["kin_tier"]), f"Row {idx} kin_tier mismatch", failures)
        _check(cr["final_verdict"] == str(jr["final_verdict"]), f"Row {idx} verdict mismatch", failures)
        for col in num_cols:
            cv, jv = _sf(cr.get(col)), _sf(jr.get(col))
            if cv is None and jv is None:
                continue
            _check(
                cv is not None and jv is not None and math.isclose(cv, jv, rel_tol=1e-5, abs_tol=1e-4),
                f"Row {idx} ({cr['planet_id']}) {col} CSV={cv} != JSON={jv}",
                failures,
            )

    if failures:
        print(f"VERIFICATION FAILED ({len(failures)} issues):")
        for f in failures:
            print(f"  [FAIL] {f}")
        return 1

    print("=" * 74)
    print("SKYDEX HUNT #2 ACCRETED-HALO EXOPLANET CENSUS VERIFIER: ALL CHECKS PASSED")
    print("=" * 74)
    print("  Census funnel      : 18,325 active rows -> 13,942 hosts -> 13,900 Gaia DR3 -> 11,538 6D orbits")
    print("  Halo kinematic hits: 18 Gold (10 CTOI, 6 TOI, 2 NEA) + 10 Silver + 8 High-v_tan -> 0 confirmed")
    print("  Disk benchmarks    : 9/9 classic metal-poor planet hosts verified inside Disk (v_LSR < 180 km/s)")
    print("  Headline refut. #1 : Ross 236 (TOI-5962.01, arXiv:2608.13895) -> blind SNR=24.7, 1.71\"+9.61\" FP/NEB")
    print("  Headline refut. #2 : BPS CS 31066-0001 (CTOI-268751095.01) -> dPDC=-9060 ppm vs dBKG=+12.8 e-/s")
    print("  Blind TESS search  : 58 confirmed [Fe/H]_spec <= -0.8 halo dwarfs -> 0 new planets")
    print("  95% CL upper limits: P=1-3 d: <33.5% (11.2 R_E), <34.4% (4-8 R_E), <35.4% (2 R_E)")
    print("  CSV <-> JSON parity: 37/37 rows exact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
