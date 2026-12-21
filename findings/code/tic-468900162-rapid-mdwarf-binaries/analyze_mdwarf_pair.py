#!/usr/bin/env python3
"""Standalone stdlib reproduction script for TIC 468900162 + 4XMM J184249.7-321246.

Reads the derived catalog, pre-whitened multi-sector TESS 200-s phase curves,
Gaia DR4 VOParquet EpochPhotometry, and Gaia DR4 RvsEpochParametersSingle radial
velocities for both beating M-dwarf binaries.
"""
import csv
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sinusoidal_amp(phases, values):
    n = len(phases)
    c1 = 2.0 * sum(y * math.cos(2.0 * math.pi * p) for p, y in zip(phases, values)) / n
    s1 = 2.0 * sum(y * math.sin(2.0 * math.pi * p) for p, y in zip(phases, values)) / n
    return math.hypot(c1, s1)


def main():
    with open(HERE / "catalog_mdwarf_pair.csv", newline="") as fh:
        catalog = list(csv.DictReader(fh))
    with open(HERE / "tess_phase_curves_pair.csv", newline="") as fh:
        curves = list(csv.DictReader(fh))
    with open(HERE / "gaia_dr4_epochs_pair.csv", newline="") as fh:
        gaia = list(csv.DictReader(fh))
    with open(HERE / "gaia_dr4_mdwarf_rvs_epochs.csv", newline="") as fh:
        rvs = list(csv.DictReader(fh))

    print("=== Two Uncataloged Beating M-Dwarf Binaries (Photometry + Gaia DR4 RVS) ===")
    for row in catalog:
        name = row["target"]
        sid = row["gaia_source_id"]
        p1 = float(row["P1_hr"])
        p2 = float(row["P2_hr"])
        p_beat = 1.0 / abs(1.0 / p1 - 1.0 / p2)
        dil = 1.0 - float(row["contam_psf_60as"])

        c_p1 = [r for r in curves if r["gaia_source_id"] == sid and r["component"] == "P1"]
        c_p2 = [r for r in curves if r["gaia_source_id"] == sid and r["component"] == "P2"]
        a1_bin = sinusoidal_amp([float(r["phase"]) for r in c_p1], [float(r["flux_ppt"]) for r in c_p1])
        a2_bin = sinusoidal_amp([float(r["phase"]) for r in c_p2], [float(r["flux_ppt"]) for r in c_p2])

        g_rows = [r for r in gaia if r["gaia_source_id"] == sid]
        dmags = [float(r["dmag_from_med"]) for r in g_rows]
        n_dim_01 = sum(1 for d in dmags if d > 0.10)
        n_dim_02 = sum(1 for d in dmags if d > 0.20)
        n_brt = sum(1 for d in dmags if d < -0.15)

        rv_all = [r for r in rvs if r["gaia_source_id"] == sid]
        rv_val = [r for r in rv_all if int(r["rv_valid"]) == 1]

        print(f"\n[{name}] Gaia DR4 {sid} ({row['tic_id']}), d={row['dist_pc']} pc, G={row['g_mag']}, BP-RP={row['bp_rp']}")
        print(f"  TESS {row['tess_sectors']} (N={row['n_cadences']}, span={row['t_span_d']} d, contam={float(row['contam_psf_60as'])*100:.2f}%, r_cross={row['cross_sector_r']})")
        print(f"  P1 = {p1:.6f} +/- {float(row['P1_err_hr']):.6f} hr | A1_blend={a1_bin:.2f} ppt (undil={a1_bin/dil:.2f} ppt) | centroid: {row['centroid_P1_px']}")
        print(f"  P2 = {p2:.6f} +/- {float(row['P2_err_hr']):.6f} hr | A2_blend={a2_bin:.2f} ppt (undil={a2_bin/dil:.2f} ppt) | centroid: {row['centroid_P2_px']}")
        print(f"  Beat period = {p_beat:.3f} hr ({p_beat/24.0:.3f} d)")
        print(f"  Gaia DR4 epochs: N={len(g_rows)}, std={statistics.stdev(dmags):.4f} mag, max_dim={max(dmags):+.4f} mag, n_dim(>0.10/>0.20)={n_dim_01}/{n_dim_02}, n_bright(<-0.15)={n_brt}")
        print(f"  Astrometry: RUWE={row['ruwe_dr4']}, IPD_mp={row['ipd_frac_multi_peak']}%, C*={row['riello_c_star']}; X-ray: {row['xray_counterpart']}")
        if rv_val:
            vals = [float(r["rv_kms"]) for r in rv_val]
            ts = [float(r["btjd"]) for r in rv_val]
            best_jump = None
            for i in range(len(ts) - 1):
                dt_h = (ts[i + 1] - ts[i]) * 24.0
                if 0.1 < dt_h < 6.0:
                    dv = vals[i + 1] - vals[i]
                    if best_jump is None or abs(dv) > abs(best_jump[0]):
                        best_jump = (dv, dt_h, vals[i], vals[i + 1], rv_val[i + 1]["nearest_gaia_dG_mag"])
            print(f"  Gaia DR4 RVS: {len(rv_val)}/{len(rv_all)} valid epochs, range {min(vals):+.2f}..{max(vals):+.2f} km/s (span {max(vals)-min(vals):.1f} km/s), median {statistics.median(vals):+.2f} km/s")
            if best_jump:
                dv, dt_h, v0, v1, dg = best_jump
                print(f"    Largest <6 hr jump: {dv:+.1f} km/s in {dt_h:.2f} hr ({v0:+.1f} -> {v1:+.1f} km/s, nearest Gaia dG={dg} mag)")
        else:
            raw_vals = [float(r["rv_kms"]) for r in rv_all if r["rv_kms"] != ""]
            print(f"  Gaia DR4 RVS: 0/{len(rv_all)} valid narrow-line epochs (raw unvalidated scatter std={statistics.stdev(raw_vals):.1f} km/s)")


if __name__ == "__main__":
    main()
