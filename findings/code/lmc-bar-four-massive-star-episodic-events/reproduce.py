#!/usr/bin/env python3
"""Offline pure-stdlib verifier for Four LMC Bar Massive-Star Episodic Events."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    cat = list(csv.DictReader((HERE / "catalog_4.csv").open(encoding="utf-8")))
    vetoed = list(csv.DictReader((HERE / "vetoed_impostors_12.csv").open(encoding="utf-8")))
    ctrl = json.loads((HERE / "controls_and_rates.json").read_text(encoding="utf-8"))
    lcs = json.loads((HERE / "lightcurves_4.json").read_text(encoding="utf-8"))

    assert len(cat) == 4, f"Expected 4 vetted discoveries, got {len(cat)}"
    assert len(vetoed) == 12, f"Expected 12 vetoed impostors, got {len(vetoed)}"

    print("=== LMC BAR FOUR MASSIVE-STAR EPISODIC EVENTS (OFFLINE VERIFIER) ===")
    for r in cat:
        nm = r["name"]
        lc = lcs[nm]
        assert lc["gaia_dr4_id"] == r["gaia_dr4_id"]
        assert len(lc["gaia"]["mjd"]) >= 50, f"Too few Gaia epochs for {nm}"
        assert float(r["dbic_fwd"]) > 10.0 and float(r["dbic_rev"]) > 10.0, f"Bidirectional fail on {nm}"
        assert r["perturbations_pass"] == "7/7", f"Perturbation fail on {nm}"
        assert float(r["leakage_max_diff"]) == 0.0, f"Leakage fail on {nm}"
        # Verify chromatic ordering on optical RSG dimmings vs Be disk
        abp, ag, arp = float(r["amp_bp"]), float(r["amp_g"]), float(r["amp_rp"])
        if r["hr_class"] == "RSG":
            assert abp > ag > arp > 0.0, f"Expected dust reddening BP>G>RP on {nm}"
        elif nm == "UCAC4 102-012036":
            assert arp > ag > abp > 0.0, f"Expected inverted Be-disk color RP>G>BP on {nm}"
        elif nm == "Gaia22dyn":
            aw1, aw2 = float(r["amp_w1"]), float(r["amp_w2"])
            assert aw2 < aw1 < -0.40, f"Expected warm MIR outburst |W2|>|W1| on {nm}"
            assert len(lc["neowise_visits"]["mjd"]) >= 20
        print(
            f"  OK {nm:24s} ({r['hr_class']:6s}) | G={float(r['med_g']):.2f} | "
            f"bidir dBIC={float(r['dbic_fwd']):+.1f}/{float(r['dbic_rev']):+.1f} ({r['bidir_split']}) | "
            f"gate={r['audit_verdict']}"
        )

    # Verify controls, blind challenge, and rates
    bc = ctrl["blind_synthetic_challenge"]
    assert bc["frozen_before_unblinding"] is True
    assert len(bc["predictions_sha256"]) == 64
    assert bc["tp"] == 20 and bc["n_pos"] == 20 and bc["fp"] == 0 and bc["n_neg"] == 20
    assert bc["roc_auc"] == 1.0

    rc = ctrl["real_sky_positive_controls"]
    nc = ctrl["real_sky_negative_controls"]
    assert rc["recovered"] == 7 and rc["total"] == 10
    assert nc["false_positives"] == 0 and nc["total"] == 72
    assert nc["max_min_bidir_dbic"] < 10.0

    # Verify official modeling audit verdicts
    recs = ctrl["modeling_audit_receipts"]
    assert recs["SP77_39-21"]["verdict"] == "pass" and recs["SP77_39-21"]["promotion_unlocked"] is True
    assert all(recs[k]["verdict"] in ("pass", "open_lead") for k in recs)

    # Verify Garwood rate consistency (k / (raw_star_yr * comp) * 1e3)
    rt = ctrl["calibrated_rates_per_1e3_star_yr"]
    for key in ["gaia_all_465_k3_realC", "gaia_rsg_121_k2_realC", "neowise_10yr_all_k2_realC"]:
        entry = rt[key]
        calc = entry["k"] / (entry["raw_star_yr"] * entry["comp"]) * 1e3
        assert abs(calc - entry["rate_1e3"]) < 0.05, f"Rate mismatch on {key}: {calc:.3f} vs {entry['rate_1e3']}"

    print(
        f"CONTROLS: Blind={bc['tp']}/{bc['n_pos']} TP, {bc['fp']}/{bc['n_neg']} FP (AUC={bc['roc_auc']:.3f}, sha256={bc['predictions_sha256'][:12]}...) | "
        f"Real={rc['recovered']}/{rc['total']} Magellanic TP, {nc['false_positives']}/{nc['total']} OGLE FP"
    )
    print(
        f"RATES (C_real={rt['C_real']:.2f}): All Gaia={rt['gaia_all_465_k3_realC']['rate_1e3']:.2f} "
        f"[{rt['gaia_all_465_k3_realC']['ci95_lo_1e3']:.2f}, {rt['gaia_all_465_k3_realC']['ci95_hi_1e3']:.2f}] | "
        f"RSG={rt['gaia_rsg_121_k2_realC']['rate_1e3']:.2f} [{rt['gaia_rsg_121_k2_realC']['ci95_lo_1e3']:.2f}, {rt['gaia_rsg_121_k2_realC']['ci95_hi_1e3']:.2f}] | "
        f"NEOWISE 10yr={rt['neowise_10yr_all_k2_realC']['rate_1e3']:.2f} x10^-3 star^-1 yr^-1"
    )
    print("ALL CHECKS PASSED (EXIT 0)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
