"""Pure-stdlib verification of Gaia DR4 LMC/SMC moving-lens null thresholds, f95 limits, and blind test."""
import csv
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent


def read_csv(name):
    with (DATA / name).open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    nulls = read_csv("null_thresholds.csv")
    lims = read_csv("summary_limits.csv")
    blind = json.loads((DATA / "blind_test.json").read_text())

    by_nv = {(r["cloud"], r["variant"]): r for r in nulls}
    assert len(nulls) == 6
    for r in nulls:
        mx = max(float(r["null_B_max"]), float(r["null_flip_max"]), float(r["null_shuffle_max"]))
        thr = float(r["threshold"])
        real = float(r["real_data_max"])
        passed = r["pass_below_thr"] == "True"
        assert abs(mx - thr) < 1e-6 and (real < thr) == passed

    assert by_nv[("LMC", "L")]["pass_below_thr"] == "True"
    assert by_nv[("SMC", "L")]["pass_below_thr"] == "True"
    assert by_nv[("LMC", "L2")]["pass_below_thr"] == "True"
    assert by_nv[("SMC", "L2")]["pass_below_thr"] == "True"
    assert by_nv[("LMC", "S")]["pass_below_thr"] == "True"
    assert by_nv[("SMC", "S")]["pass_below_thr"] == "False"

    assert len(lims) == 24
    by_vm = {}
    for r in lims:
        n_tot = float(r["N_total"])
        f95 = float(r["f95_student_t"])
        assert abs((3.0 / n_tot) - f95) < 2e-3
        assert abs((float(r["N_lmc"]) + float(r["N_smc"])) - n_tot) < 1e-3
        by_vm[(r["variant"], float(r["mass_msun"]))] = r

    assert blind["planted_total"] == 400 and blind["detectable_local"] == 257 and blind["recovered_blind"] == 256
    assert blind["only_local"] == 1 and blind["only_blind"] == 0 and blind["spurious_gt_0p01deg"] == 0
    assert blind["lmc_stars"] == 14489094 and blind["smc_stars"] == 2729179

    print("=== Gaia DR4 LMC/SMC Point-Mass Moving-Lens Null Verification ===")
    for cloud in ("LMC", "SMC"):
        for var in ("S", "L", "L2"):
            r = by_nv[(cloud, var)]
            print(f"Null {cloud} {var:2s}: real={float(r['real_data_max']):6.3f} vs thr={float(r['threshold']):6.3f} (pass={r['pass_below_thr']})")
    print("Blind test: 256/257 locally detectable recovered (400 planted), 0 spurious > 0.01 deg")
    print("Frozen variant L 95% CL limits (f95 = 3.0 / N_total):")
    for m in (1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 1e7, 1e8):
        r = by_vm[("L", m)]
        c3 = f", DR4 clip3={r['f95_dr4_clip3']}, DR3={r['f95_dr3_clip3']}" if r["f95_dr4_clip3"] else ""
        print(f"  {m:6.0e} Msun: N={float(r['N_total']):.4f} +/- {float(r['N_boot_err']):.4f} -> f95={float(r['f95_student_t']):.3f}{c3}")
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
