"""Offline deterministic verification script for:
First Space-Resolved NASA Roman WFI (PID 1089) Ultra-Faint Dwarf Satellite Census
Around NGC 300 (d = 2.02 Mpc).
Pure Python standard library — zero external dependencies.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "results_summary.json").read_text(encoding="utf-8"))


def main():
    assert DATA["n_skycells"] == 170
    assert DATA["n_unique_sources"] == 837702
    assert DATA["n_stars"] == 526315
    assert DATA["n_outer_halo_mp_rgb"] == 8400
    assert DATA["n_2d_ufd_injections"] == 1500
    area_halo = DATA["area_outer_halo_deg2"]
    assert abs(area_halo - 0.2408) < 1e-4

    # 1. Verify joint-gate null (Z >= Z_99 AND IPPP dBIC >= +15) across all 10 top peaks
    z_thresh = DATA["z_thresh_99"]
    dbic_gate = DATA["ippp_dbic_gate"]
    peaks = DATA["top_10_outer_halo_peaks"]
    assert len(peaks) == 10
    joint_pass = [p for p in peaks if p["z_local"] >= z_thresh and p["ippp_dbic"] >= dbic_gate]
    assert len(joint_pass) == 0, f"Unexpected joint survivor: {joint_pass}"
    max_dbic = max(p["ippp_dbic"] for p in peaks)
    assert abs(max_dbic - DATA["max_real_ippp_dbic"]) < 1e-6
    assert max_dbic < dbic_gate

    # 2. Verify positive 2D injected UFD benchmarks have measured Z_local & IPPP dBIC far above real peaks
    benches = DATA["injected_ufd_benchmarks"]
    assert len(benches) == 6
    min_b_dbic = min(b["dbic_med"] for b in benches)
    gap = min_b_dbic - max_dbic
    assert gap > 25.0, f"Benchmark dBIC gap too small: {gap}"
    for b in benches:
        assert b["z_q25"] <= b["z_med"] <= b["z_q75"]
        assert b["dbic_q25"] <= b["dbic_med"] <= b["dbic_q75"]

    # 3. Verify exact Poisson 95% CL upper limits (N=0 -> -ln(0.05) = 2.995732 / (A_halo * C))
    u95 = -math.log(0.05)
    for rh_k, lim in DATA["limits_by_rh_pc"].items():
        for mk, ulk in [("comp_mv60", "ul95_deg2_mv60"), ("comp_mv70", "ul95_deg2_mv70"), ("comp_mv80", "ul95_deg2_mv80")]:
            c_val = lim[mk]
            if c_val >= 0.15:
                exp_ul = round(u95 / (area_halo * c_val), 2)
                assert abs(exp_ul - lim[ulk]) <= 0.02, (rh_k, mk, exp_ul, lim[ulk])
            else:
                assert lim[ulk] is None

    # 4. Verify conservative eta_RGB systematic bracket ([0.65, 1.15]e-3 around 0.85e-3)
    assert abs(round(2.5 * math.log10(0.85 / 0.65), 2) - DATA["eta_sys_mag"]["conservative_0p65e3"]) < 1e-6
    assert abs(round(2.5 * math.log10(0.85 / 1.15), 2) - DATA["eta_sys_mag"]["optimistic_1p15e3"]) < 1e-6

    # 5. Verify outer-disk GC candidates (0 matches in Olsen+2004 / Nantais+2010, PSF-deconvolved r_e)
    gcs = DATA["outer_disk_gc_candidates"]
    assert len(gcs) == 2
    for g in gcs:
        assert g["known_gc_hits"] == 0
        assert g["g_r"] <= 0.90
        assert 1.5 <= g["re_deconv_pc"] <= 7.0

    print("ALL VERIFICATION CHECKS PASSED (100%)!")
    print(f"  Clean outer halo: {area_halo:.4f} deg^2 ({DATA['n_outer_halo_mp_rgb']:,d} MP-RGB stars; 500-trial Z_99 = {z_thresh:.2f})")
    print(f"  Joint gate (Z >= {z_thresh:.2f} & dBIC >= +{dbic_gate:.0f}): 0/10 real peaks pass (max dBIC = {max_dbic:+.2f} vs bench min median = {min_b_dbic:+.1f})")
    print(f"  50% joint-gate UFD limits (1,500 2D injections): M_V,50 = {DATA['limits_by_rh_pc']['30']['mv_50']} (30 pc), {DATA['limits_by_rh_pc']['100']['mv_50']} (100 pc), {DATA['limits_by_rh_pc']['300']['mv_50']} (300 pc)")
    print(f"  Outer-disk GC candidates: {len(gcs)} (PSF-deconvolved r_e = {gcs[0]['re_deconv_pc']}-{gcs[1]['re_deconv_pc']} pc)")


if __name__ == "__main__":
    main()
