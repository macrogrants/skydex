#!/usr/bin/env python3
"""
Pure Python 3 stdlib verification script for the independent follow-up audit of
`tess-prior-candidate-statistical-validations-2026`.

Recomputes and asserts all headline disposition, Gaia DR3 multiplicity/neighbor,
ExoFOP/Euclid DR1 imaging, bound-companion dilution, and TESS SPOC 2-minute
phase-shift null metrics directly from `audit_summary.json` and (when run inside
the Skydex repository) cross-checks them against the parent finding's `catalog.csv`.

Usage:
    python3 -I verify.py
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys


def main() -> int:
    here = pathlib.Path(__file__).resolve().parent
    summary_path = here / "audit_summary.json"
    if not summary_path.is_file():
        print(f"ERROR: missing {summary_path}", file=sys.stderr)
        return 1

    data = json.loads(summary_path.read_text(encoding="utf-8"))
    metrics = data["summary_metrics"]
    hosts = data["hosts"]
    spoc = data["tess_spoc_audit"]
    spotlight = data["spotlight_toi406_03"]
    comp = data["tic_404736082_bound_companion"]

    # 1. Verify host & candidate counts from per-host records
    assert len(hosts) == 39, f"Expected 39 hosts, got {len(hosts)}"
    all_candidates = [c for h in hosts.values() for c in h["candidates"]]
    assert len(all_candidates) == 52, f"Expected 52 candidates, got {len(all_candidates)}"
    assert metrics["n_candidates"] == 52
    assert metrics["n_unique_hosts"] == 39
    assert metrics["nea_already_confirmed_CP_or_KP"] == 0
    assert metrics["nea_or_exofop_FP_FA_APC_EB_BD"] == 0
    assert (
        metrics["exofop_live_PC"]
        + metrics["exofop_live_CTOI"]
        + metrics["community_or_unalerted_multi_signals"]
        == 52
    )

    # 2. Cross-check parent catalog.csv when present in repo tree
    # Supports both the original 52-row snapshot and the expanded post-PR #2044 catalog (56 rows).
    repo_root = here.parents[4] if len(here.parents) >= 5 else None
    parent_catalog = (
        repo_root / "findings" / "code" / "tess-prior-candidate-statistical-validations-2026" / "catalog.csv"
        if repo_root is not None
        else None
    )
    catalog_checked = False
    parent_total_rows = None
    parent_m20_count = None
    if parent_catalog is not None and parent_catalog.is_file():
        with parent_catalog.open(encoding="utf-8", newline="") as fh:
            cat_rows = list(csv.DictReader(fh))
        parent_total_rows = len(cat_rows)
        assert parent_total_rows >= 52, f"catalog.csv rows={parent_total_rows} < 52"
        cat_tics = {int(r["tic"]) for r in cat_rows}
        audit_tics = {int(k) for k in hosts}
        assert audit_tics.issubset(cat_tics), "Audited host TICs missing from parent catalog.csv"
        audited_rows = [r for r in cat_rows if int(r["tic"]) in audit_tics]
        assert len(audited_rows) >= 52, f"Audited TIC rows={len(audited_rows)} < 52"
        fpp_fail = [r["label"] for r in audited_rows if float(r["fpp_m1"]) >= 0.015]
        assert fpp_fail == ["TOI-6558.02"], f"Unexpected FPP_M1 >= 0.015 list: {fpp_fail}"
        toi6558_row = next(r for r in audited_rows if r["label"] == "TOI-6558.02")
        if "statistically_validated" in toi6558_row and parent_total_rows >= 56:
            assert toi6558_row["statistically_validated"].strip().lower() == "false"
        parent_m20_count = sum(1 for r in cat_rows if r.get("fpp_m20", "").strip())
        catalog_checked = True

    # 3. Verify Gaia DR3 multiplicity & neighbor screen across all 39 hosts
    nss_gt_0 = [int(k) for k, v in hosts.items() if (v["gaia_dr3"].get("non_single_star") or 0) > 0]
    ipd_ge_2 = [int(k) for k, v in hosts.items() if (v["gaia_dr3"].get("ipd_frac_multi_peak") or 0) >= 2]
    ruwe_gt_1p4 = sorted(int(k) for k, v in hosts.items() if (v["gaia_dr3"].get("ruwe") or 0.0) > 1.4)
    nbr_lt_2p5 = [int(k) for k, v in hosts.items() if v["gaia_dr3_neighbors"]["within_2p5_arcsec"]]
    nbr_lt_5_dg6 = [
        int(k)
        for k, v in hosts.items()
        if any(n["delta_g"] < 6.0 for n in v["gaia_dr3_neighbors"]["within_5_arcsec"])
    ]
    comoving = sorted(int(k) for k, v in hosts.items() if v["gaia_dr3_neighbors"]["comoving_bound"])

    assert nss_gt_0 == [], f"Unexpected NSS>0 hosts: {nss_gt_0}"
    assert ipd_ge_2 == [], f"Unexpected IPD>=2 hosts: {ipd_ge_2}"
    assert ruwe_gt_1p4 == [240968774], f"Unexpected RUWE>1.4 hosts: {ruwe_gt_1p4}"
    assert abs(hosts["240968774"]["gaia_dr3"]["ruwe"] - 1.467) < 1e-6
    assert nbr_lt_2p5 == [], f"Unexpected <2.5\" neighbors: {nbr_lt_2p5}"
    assert nbr_lt_5_dg6 == [], f"Unexpected <5\" dG<6 neighbors: {nbr_lt_5_dg6}"
    assert comoving == [404736082], f"Unexpected comoving bound hosts: {comoving}"

    # 4. Verify ExoFOP + Euclid DR1 imaging coverage
    exofop_imaged = [int(k) for k, v in hosts.items() if v["exofop"]["n_imaging"] > 0]
    exofop_unimaged = sorted(int(k) for k, v in hosts.items() if v["exofop"]["n_imaging"] == 0)
    euclid_hosts = sorted(int(k) for k, v in hosts.items() if v["euclid_dr1_in_footprint"])
    remaining_unimaged = sorted(set(exofop_unimaged) - set(euclid_hosts))

    assert len(exofop_imaged) == 35
    assert exofop_unimaged == [220555302, 235713297, 404736082, 420529106]
    assert euclid_hosts == [153065527, 220555302, 260417932, 284900292, 357048995]
    assert remaining_unimaged == [235713297, 404736082, 420529106]
    assert len(hosts["220555302"]["euclid_dr1_sources_within_12arcsec"]) == 1
    assert hosts["220555302"]["euclid_dr1_sources_within_12arcsec"][0]["sep_2024p5_arcsec"] == 0.1

    # 5. Verify TIC 404736082 bound M-dwarf companion photometry & dilution math
    sep_as = comp["sep_arcsec"]
    dist_pc = comp["dist_pc"]
    proj_au = sep_as * dist_pc
    sep_px = sep_as / 21.0
    dt_mag = comp["est_delta_t_mag"]
    flux_frac = (10.0 ** (-0.4 * dt_mag)) / (1.0 + 10.0 ** (-0.4 * dt_mag))
    assert abs(proj_au - comp["projected_sep_au"]) < 1.0
    assert abs(sep_px - comp["sep_tess_pixels"]) < 0.01
    assert abs(flux_frac * 100.0 - comp["tess_aperture_flux_fraction_pct"]) < 0.02
    for label, depth_ppm in comp["candidate_depths_ppm"].items():
        implied_pct = (depth_ppm * 1e-6) / (comp["tess_aperture_flux_ppm"] * 1e-6) * 100.0
        assert abs(implied_pct - comp["implied_companion_depths_pct"][label]) < 0.1

    # 6. Verify 9/9 TESS SPOC 2-minute light-curve audits & TOI-406.03 spotlight
    assert len(spoc) == 9
    for target, row in spoc.items():
        assert row["null_n_exceed"] == 0, f"{target} had shifted null phase exceeding real transit"
        assert row["pdc_snr_white"] > row["null_max_dip_snr"], f"{target} SNR <= max null dip SNR"
        assert row["pdc_snr_white"] > 0 and row["sap_snr_white"] > 0

    assert len(spotlight["sectors_analyzed"]) == 8
    assert spotlight["n_transits"] == 10
    assert spotlight["positive_transits_pdc_and_sap"] == "10/10"
    assert abs(spotlight["dur_2p0h"]["pdc_snr_white"] - 6.94) < 1e-6
    assert abs(spotlight["dur_2p4h_pdc_snr"] - 9.20) < 1e-6
    assert abs(spotlight["dur_2p8h_pdc_snr"] - 11.10) < 1e-6
    assert spotlight["dur_2p0h"]["null_n_exceed"] == 0

    # Print concise verification report
    print("VERIFY OK: tess-prior-candidate-statistical-validations-2026 independent follow-up audit")
    print(
        f"  Candidates / unique hosts : 52 / 39 (parent catalog.csv cross-checked: {catalog_checked}"
        + (f", parent_rows={parent_total_rows}, nonblank_fpp_m20={parent_m20_count}" if catalog_checked else "")
        + ")"
    )
    print("  Disposition hygiene       : 0/52 CP/KP, 0/52 FP/FA/APC/EB/BD, 51/52 unboosted FPP_M1 < 0.015")
    print("  Unvalidated Wave-1 row    : TOI-6558.02 (TIC 420529106, FPP_M1=0.02543, NFPP=0.007277; fixed in PR #2044)")
    print("  Gaia DR3 single-star      : 0/39 NSS>0, 0/39 IPD>=2, 0/39 <2.5\", lone RUWE>1.4 = TIC 240968774 (1.467)")
    print(
        f"  Bound companion (<21\")   : TIC 404736082 + Gaia DR3 {comp['companion_gaia_dr3_id']} "
        f"(sep={sep_as:.2f}\" = {sep_px:.2f} px = {proj_au:.0f} AU, dT~{dt_mag:.2f}, "
        f"flux_frac={comp['tess_aperture_flux_fraction_pct']:.2f}%)"
    )
    print(f"  Euclid DR1 0.195\" hosts   : {len(euclid_hosts)}/39 {euclid_hosts} (closes TIC 220555302)")
    print(f"  Remaining unimaged hosts  : {len(remaining_unimaged)}/39 {remaining_unimaged}")
    print(
        f"  TESS SPOC 2-min audit     : {len(spoc)}/9 beat 100% shifted phases; "
        f"TOI-406.03 = 10/10 transits ({spotlight['dur_2p0h']['pdc_snr_white']:.2f}s @ 2.0h, "
        f"{spotlight['dur_2p4h_pdc_snr']:.2f}s @ 2.4h, {spotlight['dur_2p8h_pdc_snr']:.2f}s @ 2.8h)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
