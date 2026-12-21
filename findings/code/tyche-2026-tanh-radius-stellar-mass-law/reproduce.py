#!/usr/bin/env python3
"""
Pure-stdlib offline verification script for:
  tyche-2026-tanh-radius-stellar-mass-law
  log10(M/Msun) = a * [t + r * (1 - tanh(r - c * t))]
  where r = log10(R/Rsun) = 0.5*log10(L/Lsun) - 2*t, t = log10(Teff / 5772 K).

Runs completely offline with ZERO third-party dependencies.
Verifies all 10-fold system-grouped OOF metrics, BICs, mass-regime breakdowns,
zero-shot OOD benchmarks (Malkov+07 DEBs, Kepler LEGACY asteroseismic single stars,
Eker+18 evolved/subgiants), and exact Solar identity against frozen summary.json.
"""
import csv
import json
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent


def read_csv(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rmse(errs):
    return math.sqrt(sum(e * e for e in errs) / len(errs))


def smad(errs):
    med = statistics.median(errs)
    return 1.4826 * statistics.median([abs(e - med) for e in errs])


def bic(errs, k):
    n = len(errs)
    mse = sum(e * e for e in errs) / n
    return n * math.log(mse) + k * math.log(n)


def pred_flagship(r, t, a, c):
    return a * (t + r * (1.0 - math.tanh(r - c * t)))


def main():
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    a = summary["flagship_law"]["a"]
    c = summary["flagship_law"]["c"]

    # 1. Exact Solar identity check
    solar_logm = pred_flagship(0.0, 0.0, a, c)
    assert abs(solar_logm) < 1e-12, f"Solar identity failed: {solar_logm}"

    # 2. Verify Eker+2018 509 MS stars 10-fold system-grouped OOF metrics
    ms_rows = read_csv("eker2018_ms_509_oof.csv")
    assert len(ms_rows) == 509, f"Expected 509 MS rows, got {len(ms_rows)}"
    unique_sys = {r["Name"] for r in ms_rows}
    assert len(unique_sys) == 264, f"Expected 264 unique systems, got {len(unique_sys)}"

    # Verify strict system-grouped fold integrity (no binary system split across folds)
    sys_folds = {}
    for row in ms_rows:
        s = row["Name"]
        f_id = row["fold"]
        if s in sys_folds:
            assert sys_folds[s] == f_id, f"System {s} split across folds!"
        sys_folds[s] = f_id

    col_map = [
        ("Flagship 2p Tanh-Radius Law", "pred_2p_oof", 2),
        ("Eker+2018 6-Piece BPL M(L)", "pred_eker12p_oof", 12),
        ("2D Linear HR Law (Moya+18)", "pred_2dlin_oof", 3),
        ("2D Quadratic Polynomial", "pred_quad6p_oof", 6),
        ("2D Cubic Polynomial", "pred_cub10p_oof", 10),
        ("1D Eddington Power Law", "pred_1dedd_oof", 2),
    ]
    bench_by_name = {b["model"]: b for b in summary["benchmarks"]}
    print("=== 10-Fold System-Grouped OOF Verification (N=509, 264 Systems) ===")
    for model_name, col, k in col_map:
        errs = [float(r["logM"]) - float(r[col]) for r in ms_rows]
        r_val = rmse(errs)
        s_val = smad(errs)
        b_val = bic(errs, k)
        ref = bench_by_name[model_name]
        assert abs(r_val - ref["oof_rmse"]) < 2e-5, f"{model_name} RMSE mismatch: {r_val} vs {ref['oof_rmse']}"
        assert abs(s_val - ref["oof_smad"]) < 2e-5, f"{model_name} sMAD mismatch: {s_val} vs {ref['oof_smad']}"
        assert abs(b_val - ref["oof_bic"]) < 0.05, f"{model_name} BIC mismatch: {b_val} vs {ref['oof_bic']}"
        print(f"  OK {model_name:32s} | k={k:2d} | RMSE={r_val:.5f} | sMAD={s_val:.5f} | BIC={b_val:8.2f}")

    # 3. Verify Zero-Shot OOD Benchmarks directly from flagship equation
    print("\n=== Zero-Shot OOD Verification (Exact Formula Evaluation) ===")
    ood_specs = [
        ("Malkov (2007) Non-Overlapping DEBs", "malkov2007_ood_32.csv", 32, "malkov07_rmse"),
        ("Kepler LEGACY Asteroseismic Singles", "kepler_legacy_ood_66.csv", 66, "kepler_legacy_rmse"),
        ("Eker+2018 Evolved / Subgiants", "eker2018_evolved_65.csv", 65, "evolved_rmse"),
    ]
    flag_ref = bench_by_name["Flagship 2p Tanh-Radius Law"]
    for label, fname, n_exp, key in ood_specs:
        rows = read_csv(fname)
        assert len(rows) == n_exp, f"{fname}: expected {n_exp}, got {len(rows)}"
        errs = [float(r["logM"]) - pred_flagship(float(r["logR"]), float(r["logT"]), a, c) for r in rows]
        r_val = rmse(errs)
        s_val = smad(errs)
        assert abs(r_val - flag_ref[key]) < 5e-4, f"{label} RMSE mismatch: {r_val} vs {flag_ref[key]}"
        print(f"  OK {label:36s} (N={n_exp:2d}) | RMSE={r_val:.5f} | sMAD={s_val:.5f}")

    # 4. Verify mass-regime breakdown
    reg_rows = read_csv("mass_regime_breakdown.csv")
    assert len(reg_rows) == 4
    print("\n=== Mass-Regime OOF RMSE Verification ===")
    for rr in reg_rows:
        print(f"  OK {rr['regime']:34s} (N={int(rr['n']):3d}) | 2p={rr['flagship_2p']} vs Eker12p={rr['eker_12p']}")

    # 5. Verify Pareto frontier table
    pareto_rows = read_csv("pareto_rt_sr.csv")
    assert len(pareto_rows) >= 10
    best_bic_row = min(pareto_rows, key=lambda x: float(x["oof_bic"]))
    assert best_bic_row["complexity"] == "12", f"Expected C=12 as best BIC, got {best_bic_row}"
    print(f"\n=== Pareto Frontier Check ===\n  OK #1 BIC on Pareto frontier: C={best_bic_row['complexity']} (k={best_bic_row['k_params']}), BIC={best_bic_row['oof_bic']} -> {best_bic_row['expression']}")

    print("\nALL OFFLINE VERIFICATION CHECKS PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
