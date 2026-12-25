#!/usr/bin/env python3
"""Offline verification of Paper 84 (Mitra & Cao 2026, DOI 10.5281/zenodo.25640079):
Gaia DR4 Multiplicity Triage of 5,126 Active TESS Objects of Interest.
"""
import csv
from pathlib import Path
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent


def load(name):
    with (HERE / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    nss = load("supplement_table1_576_full_toi_dr4_nss.csv")
    pbins = load("supplement_table2_period_bin_demographics.csv")
    rbins = load("supplement_table3_radius_bin_demographics.csv")
    triples = load("supplement_table4_16_triples_stability.csv")
    cold = load("supplement_table5_7_cold_outer_companions.csv")

    assert len(nss) == 576, f"Expected 576 NSS hosts, got {len(nss)}"
    assert len(triples) == 16 and len(cold) == 7

    tot_n = sum(int(r["n"]) for r in pbins)
    tot_flag = sum(int(r["k_flag"]) for r in pbins)
    tot_nss = sum(int(r["k_nss"]) for r in pbins)
    assert tot_n == 5126 and tot_flag == 1575 and tot_nss == 576

    # Brightness-controlled (T < 11) short (<10 d) vs long (>=10 d, excluding NULL)
    lt10 = [r for r in pbins if r["pbin"] in ("<2 d", "2-5 d", "5-10 d")]
    ge10 = [r for r in pbins if r["pbin"] not in ("<2 d", "2-5 d", "5-10 d", "NULL_P", "NULL", "Null")]
    k1, n1 = sum(int(r["k_bright"]) for r in lt10), sum(int(r["n_bright"]) for r in lt10)
    k2, n2 = sum(int(r["k_bright"]) for r in ge10), sum(int(r["n_bright"]) for r in ge10)
    _, p_bright = fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])
    assert (k1, n1) == (302, 782) and (k2, n2) == (100, 388)
    assert p_bright < 2e-5

    stable = [r for r in triples if float(r["rp_out_over_ain"]) >= 2.5]
    aliases = [r for r in triples if float(r["rp_out_over_ain"]) <= 1.2]
    assert len(stable) == 12 and len(aliases) == 4

    print("Paper 84 (5,126 Active TOIs Gaia DR4 Multiplicity Triage) Offline Verification:")
    print(f"  Total active TOI hosts: {tot_n} | Flagged: {tot_flag} ({100*tot_flag/tot_n:.1f}%) | NSS orbits: {tot_nss}")
    print(f"  T < 11 period excess: {k1}/{n1} ({100*k1/n1:.1f}%) at P<10d vs {k2}/{n2} ({100*k2/n2:.1f}%) at P>=10d (Fisher p={p_bright:.2e})")
    print(f"  Hierarchical triples: {len(stable)} dynamically stable (rp_out/a_in >= 2.5) vs {len(aliases)} cadence aliases (<= 1.1)")
    print(f"  Cold outer companions table: {len(cold)} rows | Radius bins: {len(rbins)} rows")
    print("ALL PAPER 84 VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
