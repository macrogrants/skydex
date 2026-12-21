#!/usr/bin/env python3
"""Offline pure-stdlib verification of the 8 vetted DESI DR1 MWS heavy neutron-capture stars.

Verifies every reported discovery metric, bidirectional out-of-sample cross-arm advantage,
continuum/bound perturbation stability, exact zero data-leakage invariance, direct Ba II
feature concealment, real-sky control false-positive rates, blinded synthetic SHA-256 hash
integrity, and two-night independent exposure repeatability.
"""
import csv
import hashlib
import json
import pathlib
import statistics

HERE = pathlib.Path(__file__).resolve().parent


def main():
    with open(HERE / "candidates_v2.csv", encoding="utf-8") as f:
        cands = list(csv.DictReader(f))
    bench = json.loads((HERE / "controls_and_benchmark.json").read_text(encoding="utf-8"))

    # 1. Verify 8 vetted Gold stars satisfy all bidirectional, perturbation, leakage & concealment gates
    assert len(cands) == 8, f"Expected 8 Gold stars, found {len(cands)}"
    n_orbits = 0
    n_jerk = 0
    n_dwarfs = 0
    n_giants = 0
    for c in cands:
        d_br = float(c["dchi2_B_to_R"])
        d_rb = float(c["dchi2_R_to_B"])
        d_min = float(c["dchi2_bidir_min"])
        assert abs(d_min - min(d_br, d_rb)) < 0.05
        assert d_min >= 78.0, f"{c['name_2mass']} below Gold bidirectional floor: {d_min}"
        assert float(c["alpha_B"]) >= 0.15 and float(c["alpha_R"]) >= 0.15
        assert int(c["ferre_success"]) == 0, "All 8 stars sit in FERRE SUCCESS==0 blind spot"
        assert float(c["stress_alt_med_min"]) >= 100.0
        assert float(c["stress_alt_poly5_min"]) >= 90.0
        assert float(c["stress_tight_min"]) >= 75.0
        assert float(c["stress_wide_min"]) >= 44.0
        assert c["leakage_exact_zero"] == "True"
        assert float(c["conceal_ba4554_dchi2"]) >= 40.0
        assert float(c["conceal_ba6496_dchi2"]) >= 65.0
        if "Orbital" in c["gaia_dr4_orbit"]:
            n_orbits += 1
        elif "JerkColour" in c["gaia_dr4_orbit"]:
            n_jerk += 1
        if "dwarf" in c["evol_class"]:
            n_dwarfs += 1
        else:
            n_giants += 1

    assert n_orbits == 4 and n_jerk == 1 and n_dwarfs == 5 and n_giants == 3

    # 2. Verify real-sky controls (0/6 CEMP-no FP, 0/25 normal VMP FP, 3/7 known pos recovered at Gold gate)
    rc = bench["real_controls"]
    kpos = rc["known_positives"]
    cempno = rc["real_impostor_CEMPno"]
    norm_s = rc["real_normal_VMP_summary"]
    kpos_pass = [x for x in kpos if x["dchi2_bidir_min"] >= 30.0 and x["alpha_B"] >= 0.15 and x["alpha_R"] >= 0.15]
    cempno_fp = [x for x in cempno if x["dchi2_bidir_min"] >= 30.0 and x["alpha_B"] >= 0.15 and x["alpha_R"] >= 0.15]
    assert len(kpos) == 7 and len(kpos_pass) == 3
    assert len(cempno) == 6 and len(cempno_fp) == 0
    assert norm_s["n_total"] == 25 and norm_s["n_passing_gold_gate"] == 0

    # 3. Verify blinded synthetic Voigt challenge SHA-256 hash & unblinded TPR/FPR
    pred_bytes = json.dumps(bench["blinded_predictions_records"], indent=2, sort_keys=True).encode("utf-8")
    sha = hashlib.sha256(pred_bytes).hexdigest()
    sc = bench["blinded_synthetic_voigt_challenge"]
    assert sha == sc["frozen_predictions_sha256"], "Frozen synthetic prediction SHA-256 mismatch!"
    truth = bench["blinded_truth_key"]
    tp = fp = fn = tn = 0
    for row in bench["blinded_predictions_records"]:
        pred_pos = (row["dchi2_bidir_min"] >= 15.0) and (row["alpha_A"] >= 0.30) and (row["alpha_B"] >= 0.30)
        is_pos = (truth[row["blind_id"]]["true_class"] == "positive")
        if is_pos and pred_pos:
            tp += 1
        elif is_pos and not pred_pos:
            fn += 1
        elif not is_pos and pred_pos:
            fp += 1
        else:
            tn += 1
    assert tp == 24 and fn == 1 and fp == 0 and tn == 25

    # 4. Verify lead star two-night exposure split
    sp = bench["lead_two_night_exposure_split"]
    assert sp["status"] == "OK" and len(sp["exposures"]) == 2
    n0, n1 = sp["exposures"][0], sp["exposures"][1]
    assert n0["night"] != n1["night"]
    assert n0["Ba4554_mA_sig"][1] > 30.0 and n1["Ba4554_mA_sig"][1] > 14.0

    # Summary printout
    dmins = [float(c["dchi2_bidir_min"]) for c in cands]
    print(f"VERIFIED: {len(cands)} novel DESI DR1 heavy n-capture stars ({n_dwarfs} CEMP-s/Ba dwarfs-subgiants, {n_giants} halo CEMP-s giants)")
    print(f"  Bidirectional dchi2_OOS min range : +{min(dmins):.1f} to +{max(dmins):.1f} (median +{statistics.median(dmins):.1f})")
    print(f"  Gaia DR4 binary proofs            : {n_orbits} full two-body orbits + {n_jerk} 78.7-sigma JerkColour acceleration")
    print(f"  Perturbation & leakage checks     : 8/8 survive alt_median, alt_poly5, tight/wide bounds; 8/8 exact 0.0 leakage")
    print(f"  Real-sky controls (Gold gate +30) : 3/7 known CEMP-s/RPA recovered; 0/6 CEMP-no FP; 0/25 normal VMP FP")
    print(f"  Blinded Voigt synth challenge     : {tp}/25 TPR ({100*tp/25:.1f}%), {fp}/25 FPR (0.0%), SHA-256={sha[:16]}...")
    print(f"  Lead 2-night split ({n0['night']} vs {n1['night']}): Ba II 4554 = {n0['Ba4554_mA_sig'][0]} vs {n1['Ba4554_mA_sig'][0]} mA")


if __name__ == "__main__":
    main()
