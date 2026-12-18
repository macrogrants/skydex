#!/usr/bin/env python3
"""Zero-dependency verifier for the 2026 BP17 Subaru HSC (T09) 4-opposition follow-up.

Run from repository root:
    python3 -I -W error findings/followups/four-bright-rubin-kbo-decam-recoveries/code/bp17-subaru-hsc-4opp-upgrade/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys


def rms_1d(rows: list[dict[str, float]]) -> float:
    return math.sqrt(sum(r["oc_ra_as"] ** 2 + r["oc_dec_as"] ** 2 for r in rows) / (2.0 * len(rows)))


def rms_2d(rows: list[dict[str, float]]) -> float:
    return math.sqrt(sum(r["oc_2d_as"] ** 2 for r in rows) / len(rows))


def diam_km(h_mag: float, p_v: float) -> float:
    return 1329.0 / math.sqrt(p_v) * (10.0 ** (-0.2 * h_mag))


def main() -> int:
    here = pathlib.Path(__file__).resolve().parent
    repo_root = here.parents[5]
    parent_csv = repo_root / "findings/code/four-bright-rubin-kbo-decam-recoveries/astrometry_all_obs.csv"

    with open(here / "astrometry_18obs.csv", encoding="utf-8") as f:
        raw_rows = list(csv.DictReader(f))
    with open(here / "summary.json", encoding="utf-8") as f:
        s = json.load(f)

    assert len(raw_rows) == 18, f"Expected 18 rows, got {len(raw_rows)}"
    rows = []
    for r in raw_rows:
        oc_ra = float(r["oc_ra_as"])
        oc_dec = float(r["oc_dec_as"])
        oc_2d = float(r["oc_2d_as"])
        assert abs(math.hypot(oc_ra, oc_dec) - oc_2d) < 2e-4, f"2D norm mismatch on {r['date_utc']}"
        rows.append(
            {
                "date_utc": r["date_utc"],
                "mjd_utc": float(r["mjd_utc"]),
                "year": int(r["year"]),
                "opposition": r["opposition"],
                "obscode": r["obscode"],
                "tracklet": r["tracklet"],
                "obsid": r["obsid"],
                "ra_deg": float(r["ra_deg"]),
                "dec_deg": float(r["dec_deg"]),
                "band": r["band"],
                "mag": float(r["mag"]),
                "oc_ra_as": oc_ra,
                "oc_dec_as": oc_dec,
                "oc_2d_as": oc_2d,
            }
        )

    # 1. Exact chronological order, 4 oppositions, 3 facilities, 8.191 yr arc
    mjds = [r["mjd_utc"] for r in rows]
    assert mjds == sorted(mjds), "Observations must be chronologically sorted"
    arc_yr = (mjds[-1] - mjds[0]) / 365.25
    assert abs(arc_yr - s["arc_yr"]) < 0.001, f"Arc mismatch: {arc_yr:.4f} vs {s['arc_yr']}"

    opps = sorted({r["opposition"] for r in rows})
    assert opps == ["2018", "2019", "2019/2020", "2026"], f"Unexpected oppositions: {opps}"

    by_stn = {stn: [r for r in rows if r["obscode"] == stn] for stn in ("W84", "T09", "X05")}
    assert {k: len(v) for k, v in by_stn.items()} == {"W84": 4, "T09": 4, "X05": 10}
    anchor_rows = [r for r in rows if r["obscode"] != "T09"]
    assert len(anchor_rows) == 14

    # 2. Exact match of the 14 anchor observations against parent astrometry_all_obs.csv
    if parent_csv.is_file():
        with open(parent_csv, encoding="utf-8") as f:
            parent_bp17 = [r for r in csv.DictReader(f) if r["desig"] == "2026 BP17"]
        assert len(parent_bp17) == 14, f"Expected 14 parent BP17 rows, got {len(parent_bp17)}"
        for a, p in zip(anchor_rows, parent_bp17):
            assert a["obscode"] == p["obscode"]
            assert abs(a["mjd_utc"] - float(p["mjd_utc"])) < 1e-6
            assert abs(a["ra_deg"] - float(p["ra_deg"])) < 1e-6
            assert abs(a["dec_deg"] - float(p["dec_deg"])) < 1e-6

    # 3. Recompute joint residual metrics and chi^2/dof
    jf = s["joint_fit_4opp"]
    r1_all = rms_1d(rows)
    r2_all = rms_2d(rows)
    max_2d = max(r["oc_2d_as"] for r in rows)
    r1_w84 = rms_1d(by_stn["W84"])
    r1_t09 = rms_1d(by_stn["T09"])
    r1_x05 = rms_1d(by_stn["X05"])
    r1_anc = rms_1d(anchor_rows)

    dof = 2 * len(rows) - 6
    assert dof == 30 and dof == jf["dof"]
    chi2_010 = sum(r["oc_ra_as"] ** 2 + r["oc_dec_as"] ** 2 for r in rows) / (0.10 ** 2)
    red_chi2_010 = chi2_010 / dof
    red_chi2_015 = sum(r["oc_ra_as"] ** 2 + r["oc_dec_as"] ** 2 for r in rows) / (0.15 ** 2) / dof

    assert abs(r1_all - jf["rms_1d_as"]) < 2e-4
    assert abs(r2_all - jf["rms_2d_as"]) < 2e-4
    assert abs(max_2d - jf["max_2d_as"]) < 2e-4
    assert abs(r1_w84 - jf["w84_rms_1d_as"]) < 2e-4
    assert abs(r1_t09 - jf["t09_rms_1d_as"]) < 2e-4
    assert abs(r1_x05 - jf["x05_rms_1d_as"]) < 2e-4
    assert abs(r1_anc - jf["anchor_rms_1d_as"]) < 2e-4
    assert abs(chi2_010 - jf["chi2_0p10"]) < 0.05
    assert abs(red_chi2_010 - jf["red_chi2_0p10"]) < 0.002
    assert abs(red_chi2_015 - jf["red_chi2_0p15"]) < 0.002

    # 4. Keplerian identities, Neptune period ratio, and uncertainty tightening
    el = jf["elements_bary_j2000_ecl"]
    assert abs(el["a_au"] * (1.0 - el["e"]) - el["q_au"]) < 0.001
    assert abs(el["a_au"] * (1.0 + el["e"]) - el["Q_au"]) < 0.001
    p_ratio = (el["a_au"] / 30.069) ** 1.5
    assert abs(p_ratio - jf["period_ratio_neptune"]) < 0.0002

    sig_a_shrink_emp = s["baseline_fit_3opp"]["sigma_emp"]["a_au"] / jf["sigma_emp"]["a_au"]
    sig_a_shrink_f15 = s["baseline_fit_3opp"]["sigma_fixed_0p15"]["a_au"] / jf["sigma_fixed_0p15"]["a_au"]
    assert sig_a_shrink_emp > 3.0 and sig_a_shrink_f15 > 3.0

    # 5. RL021NB intra-tracklet span & linear sky-rate check from raw coordinates
    t09 = by_stn["T09"]
    span_hr = (t09[-1]["mjd_utc"] - t09[0]["mjd_utc"]) * 24.0
    vc = s["velocity_check_RL021NB"]
    assert abs(span_hr - vc["span_hr"]) < 0.002

    t_hr = [(r["mjd_utc"] - t09[0]["mjd_utc"]) * 24.0 for r in t09]
    cos_d = math.cos(math.radians(sum(r["dec_deg"] for r in t09) / len(t09)))
    x_as = [(r["ra_deg"] - t09[0]["ra_deg"]) * cos_d * 3600.0 for r in t09]
    y_as = [(r["dec_deg"] - t09[0]["dec_deg"]) * 3600.0 for r in t09]
    t_mean = sum(t_hr) / len(t_hr)
    denom = sum((t - t_mean) ** 2 for t in t_hr)
    x_mean = sum(x_as) / len(x_as)
    y_mean = sum(y_as) / len(y_as)
    obs_vra = sum((t - t_mean) * (x - x_mean) for t, x in zip(t_hr, x_as)) / denom
    obs_vdec = sum((t - t_mean) * (y - y_mean) for t, y in zip(t_hr, y_as)) / denom
    assert abs(obs_vra - vc["obs_vra_ashr"]) < 0.01
    assert abs(obs_vdec - vc["obs_vdec_ashr"]) < 0.01
    dv_tot = math.hypot(obs_vra - vc["pred_vra_ashr"], obs_vdec - vc["pred_vdec_ashr"])
    assert abs(dv_tot - vc["dv_tot_ashr"]) < 0.01

    # 6. Cold-start 3-opp LOV blind prediction & LOOpO consistency
    lov = s["cold_lov_prediction_3opp_to_RL021NB"]
    misses = sorted(math.hypot(dx, dy) for dx, dy in zip(lov["per_obs_oc_ra_as"], lov["per_obs_oc_dec_as"]))
    med_miss = 0.5 * (misses[1] + misses[2])
    assert abs(misses[0] - lov["per_obs_2d_min_as"]) < 0.001
    assert abs(med_miss - lov["per_obs_2d_median_as"]) < 0.001
    assert abs(misses[-1] - lov["per_obs_2d_max_as"]) < 0.001
    mahal_check = math.hypot(lov["lin_along_as"] / lov["lin_sig_along_as"], lov["lin_cross_as"] / lov["lin_sig_cross_as"])
    assert abs(mahal_check - lov["lin_mahal_2d"]) < 0.02

    # 7. Diameter bounds from H_V(TNO) and H_V(MPC)
    ph = s["photometry"]
    d_tno = [round(diam_km(ph["H_V_anc_tno"], 0.20), 1), round(diam_km(ph["H_V_anc_tno"], 0.04), 1)]
    d_mpc = [round(diam_km(ph["H_V_anc_mpc"], 0.20), 1), round(diam_km(ph["H_V_anc_mpc"], 0.04), 1)]
    assert abs(d_tno[0] - ph["D_km_tno_p020_004"][0]) <= 0.2
    assert abs(d_tno[1] - ph["D_km_tno_p020_004"][1]) <= 0.2
    assert abs(d_mpc[0] - ph["D_km_mpc_p020_004"][0]) <= 0.2
    assert abs(d_mpc[1] - ph["D_km_mpc_p020_004"][1]) <= 0.2

    # 8. Live WAMO & SkyBoT receipt checks
    lv = s["live_verification_2026_12_18"]
    assert lv["wamo_n_checked"] == 4 and lv["wamo_all_status_I_and_iau_desig_null"] is True
    assert lv["skybot_tno_interlopers"] == 0 and lv["prior_claim_clear"] is True
    assert [r["obsid"] for r in t09] == lv["wamo_obsids"]

    print("ALL CHECKS PASSED — 2026 BP17 + RL021NB (4-opp, 3-facility, 8.191 yr)")
    print(f"  N=18 (W84=4, T09=4, X05=10) | RMS_1D={r1_all:.4f}\" | RMS_2D={r2_all:.4f}\" | chi2/dof(0.10\")={red_chi2_010:.3f}")
    print(f"  Facility RMS_1D: W84={r1_w84:.4f}\" | T09={r1_t09:.4f}\" | X05={r1_x05:.4f}\" | max_2D={max_2d:.4f}\"")
    print(f"  Barycentric orbit: a={el['a_au']:.5f} AU, e={el['e']:.5f}, q={el['q_au']:.5f} AU, i={el['inc_deg']:.4f} deg (P/P_N={p_ratio:.4f})")
    print(f"  Uncertainty tightening: sigma(a) {sig_a_shrink_emp:.2f}x (emp) / {sig_a_shrink_f15:.2f}x (0.15\" fixed)")
    print(f"  Cold 3-opp -> RL021NB: {misses[0]:.3f}\"–{misses[-1]:.3f}\" (median {med_miss:.3f}\", cross_LOV={lov['lin_cross_as']:.3f}\", Mahal_2D={lov['lin_mahal_2d']:.2f}s)")
    print(f"  Diameters (p_V=0.20–0.04): H_V(TNO)={ph['H_V_anc_tno']:.3f} -> {d_tno[0]:.1f}–{d_tno[1]:.1f} km | H_V(MPC)={ph['H_V_anc_mpc']:.3f} -> {d_mpc[0]:.1f}–{d_mpc[1]:.1f} km")
    return 0


if __name__ == "__main__":
    sys.exit(main())
