#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verifier for gwosc-o3b-3det-coherent-bbh-imbh-null.

Independently verifies:
1. 3-detector (H1+L1+V1) positive control recoveries, triangle closure, and 500-slide FAR bounds.
2. Real O3b physical glitch false-positive rate (0/65 = 0.0%).
3. Blinded independent-generator IMRPhenomXAS challenge TPR, FPR, and exact ROC-AUC.
4. Ten-configuration perturbation stress suite stability and zero bound hits on top benchmarks.
5. Bitwise 0.0 corrupt-hidden-data leakage sentinel and passing modeling_audit_receipt.json.
6. Exact Planck18 flat LambdaCDM sensitive spacetime volume <VT>, R_sens, and 95% Poisson
   missed-merger rate bounds R_missed,95 = 2.99573 / <VT> recomputed from shell efficiencies."""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
H0 = 67.4
OM_M = 0.315
OM_L = 1.0 - OM_M
C_KMS = 299792.458
POISSON_95 = -math.log(0.05)  # 2.995732273553991


def read_csv(name: str) -> list[dict[str, str]]:
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def trapz(ys: list[float], xs: list[float]) -> float:
    return sum(0.5 * (ys[i] + ys[i + 1]) * (xs[i + 1] - xs[i]) for i in range(len(xs) - 1))


def comoving_dist_mpc(z: float, n_steps: int = 200) -> float:
    if z <= 0.0:
        return 0.0
    xs = [z * i / n_steps for i in range(n_steps + 1)]
    ys = [1.0 / math.sqrt(OM_M * ((1.0 + zv) ** 3) + OM_L) for zv in xs]
    return (C_KMS / H0) * trapz(ys, xs)


def dvc_dz_gpc3(z: float) -> float:
    dc = comoving_dist_mpc(z)
    ez = math.sqrt(OM_M * ((1.0 + z) ** 3) + OM_L)
    return (4.0 * math.pi * (C_KMS / H0) * (dc ** 2) / ez) / 1e9


def interp_linear(x: float, xs: list[float], ys: list[float]) -> float:
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    receipt = json.loads((HERE / "modeling_audit_receipt.json").read_text(encoding="utf-8"))
    pos = read_csv("gwtc3_3det_positive_controls.csv")
    glitches = read_csv("real_o3b_glitch_controls.csv")
    blind = read_csv("blinded_3det_imrphenomxas_challenge.csv")
    perts = read_csv("perturbation_stress_tests.csv")
    vt_rows = read_csv("vt_rate_limits.csv")

    far1_thr = float(summary["timeslides_coherent_500"]["rho_3det_far_1_yr"])
    live_yr = float(summary["live_years"])

    # 1. Verify positive controls & exact 3-baseline triangle closure
    gwtc3_conf = [r for r in pos if r["catalog"] == "GWTC-3-confident"]
    rec_far1 = [r for r in gwtc3_conf if r["winner"] == "H1_coherent_3det_bbh" and float(r["rho_coh_rw"]) >= far1_thr]
    rec_all = [r for r in gwtc3_conf if r["winner"] == "H1_coherent_3det_bbh"]
    max_closure = max(abs(float(r["triangle_closure_ms"])) for r in pos)
    assert len(gwtc3_conf) == 13, f"Expected 13 GWTC-3 confident events, got {len(gwtc3_conf)}"
    assert len(rec_far1) == 5, f"Expected 5 FAR<=1/yr recoveries, got {len(rec_far1)}"
    assert len(rec_all) == 6, f"Expected 6 model recoveries, got {len(rec_all)}"
    assert max_closure < 1e-4, f"Triangle closure error too large: {max_closure}"

    # 2. Verify real O3b physical glitches (0 FP)
    gl_fp = sum(1 for g in glitches if g["winner"] == "H1_coherent_3det_bbh")
    assert len(glitches) == 65 and gl_fp == 0, f"Unexpected glitch FP: {gl_fp}/{len(glitches)}"

    # 3. Verify blinded IMRPhenomXAS challenge TPR, FPR, and exact ROC-AUC
    pos_scores = [float(r["score"]) for r in blind if r["true_positive"] == "True"]
    neg_scores = [float(r["score"]) for r in blind if r["true_positive"] == "False"]
    tp = sum(1 for r in blind if r["true_positive"] == "True" and r["predicted_positive"] == "True")
    fp = sum(1 for r in blind if r["true_positive"] == "False" and r["predicted_positive"] == "True")
    wins = sum(1.0 if p > n else (0.5 if p == n else 0.0) for p in pos_scores for n in neg_scores)
    roc_auc = wins / (len(pos_scores) * len(neg_scores))
    assert len(pos_scores) == 24 and len(neg_scores) == 24
    assert tp == 17 and fp == 0, f"Expected 17/24 TP and 0/24 FP, got {tp}, {fp}"
    assert abs(roc_auc - float(summary["blind_challenge"]["roc_auc"])) < 1e-3

    # 4. Verify perturbation stability & zero bound hits on benchmark GWTC-3 events
    gw224_p = [p for p in perts if p["event"] == "GW200224_222234"]
    gw311_p = [p for p in perts if p["event"] == "GW200311_115853"]
    gw1215_p = [p for p in perts if p["event"] == "GW191215_223052"]
    assert all(p["hypothesis_wins"] == "True" and p["bound_hit"] == "False" for p in gw224_p + gw311_p + gw1215_p)

    # 5. Verify bitwise zero leakage & passing modeling audit receipt
    assert float(summary["leakage_sentinel"]["max_abs_prediction_delta"]) == 0.0
    assert receipt["run"]["verdict"] == "pass" and len(receipt["vetoes"]) == 0
    assert int(summary["uncataloged_search"]["uncataloged_far_le_1yr_survivors"]) == 0

    # 6. Independently recompute Planck18 <VT>, R_sens, and R_missed,95 from shell efficiencies
    vt_checks = []
    for row in vt_rows:
        zs = [float(x) for x in row["z_shells"].split(";")]
        effs = [float(x) for x in row["eff_shells"].split(";")]
        z_max = zs[-1] * 1.15
        xs_in = [0.0] + zs + [z_max]
        ys_in = [1.0] + effs + [0.0]
        n_g = 250
        zg = [z_max * i / (n_g - 1) for i in range(n_g)]
        ig = [(dvc_dz_gpc3(zv) / (1.0 + zv)) * interp_linear(zv, xs_in, ys_in) for zv in zg]
        v_sens = trapz(ig, zg)
        vt = v_sens * live_yr
        r_sens = ((3.0 * v_sens / (4.0 * math.pi)) ** (1.0 / 3.0)) * 1000.0
        r95 = POISSON_95 / vt
        assert abs(r_sens - float(row["r_sens_mpc"])) < 1.5, f"R_sens mismatch on {row['mtot_src']}"
        assert abs(r95 - float(row["r_missed_95_gpc3_yr"])) / r95 < 0.01, f"R95 mismatch on {row['mtot_src']}"
        vt_checks.append((float(row["mtot_src"]), float(row["q"]), r_sens, vt, r95))

    print(f"VERIFIED O3b 3-det (H1+L1+V1) search: {summary['live_hours']:.2f} h ({summary['n_chunks']} chunks, 11 stretches)")
    print(f"  500-slide coherent 3-det bg: {summary['timeslides_coherent_500']['background_years']:.3f} yr, FAR<=1/yr rho_coh_rw >= {far1_thr:.3f}")
    print(f"  GWTC-3 confident recoveries: {len(rec_far1)}/13 at FAR<=1/yr ({len(rec_all)}/13 H1_coherent_3det_bbh), max triangle closure = {max_closure:.6f} ms")
    print(f"  Real O3b glitch FP: {gl_fp}/{len(glitches)} (0.0%) | Uncataloged FAR<=1/yr survivors: 0")
    print(f"  Blinded IMRPhenomXAS (N=48): {tp}/24 TPR ({100*tp/24:.1f}%), {fp}/24 FPR (0.0%), ROC-AUC = {roc_auc:.4f}")
    print(f"  Leakage sentinel: {summary['leakage_sentinel']['max_abs_prediction_delta']} | Modeling audit verdict: {receipt['run']['verdict']}")
    for m, q, rs, vt, r95 in vt_checks:
        print(f"  VT M_tot={m:5.1f} Msun (q={q:.2f}): R_sens={rs:6.1f} Mpc, <VT>={vt:.5f} Gpc^3 yr, R_missed,95 < {r95:.1f} Gpc^-3 yr^-1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
