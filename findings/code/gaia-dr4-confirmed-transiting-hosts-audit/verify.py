#!/usr/bin/env python3
"""Offline verification of Paper 88 (Mitra & Cao 2026, DOI 10.5281/zenodo.25640099):
Empirical Gaia DR4 Non-Single-Star Audit of All 3,640 Confirmed Transiting Exoplanet Hosts.
"""
import csv
from pathlib import Path
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent


def load(name):
    with (HERE / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    sb = load("supp_17_sb1_sb2_overfit_audit.csv")
    jc = load("supp_48_jerkcolour_confirmed_hosts.csv")
    nss = load("supp_81_nss_solutions_69_hosts_purity.csv")

    assert len(sb) == 17, f"Expected 17 SB1/SB2 rows, got {len(sb)}"
    assert len(jc) == 48, f"Expected 48 JerkColour rows, got {len(jc)}"
    assert len(nss) == 81, f"Expected 81 NSS solutions, got {len(nss)}"

    hosts_nss = {r["source_id"] for r in nss}
    assert len(hosts_nss) == 69, f"Expected 69 unique NSS hosts, got {len(hosts_nss)}"
    assert all(int(float(r["blended"])) == 0 for r in jc if "blended" in r and r["blended"] != "")

    # Check SB1 gof = -2.0 overfit cliff using purity_class joined from supp_81
    purity_by_key = {(r["source_id"], r["solution_type"]): r["purity_class"] for r in nss}
    below = [r for r in sb if float(r["gof"]) < -2.0]
    above = [r for r in sb if float(r["gof"]) >= -2.0]
    below_real = sum(1 for r in below if "real" in purity_by_key.get((r["source_id"], r["solution_type"]), "").lower())
    above_real = sum(1 for r in above if "real" in purity_by_key.get((r["source_id"], r["solution_type"]), "").lower())
    _, p_cliff = fisher_exact([[below_real, len(below) - below_real], [above_real, len(above) - above_real]])
    assert len(below) == 9 and below_real == 0
    assert len(above) == 8 and above_real == 7
    assert p_cliff < 5e-4

    # Check headline case studies
    tic437 = [r for r in nss if "437041147" in r.get("hostname", "")]
    tic150 = [r for r in nss if "150070085" in r.get("hostname", "")]
    assert len(tic437) >= 1 and float(tic437[0]["significance"]) > 19.0
    assert len(tic150) >= 1 and float(tic150[0]["significance"]) > 6.0

    print("Paper 88 (3,640 Confirmed Transiting Exoplanet Hosts DR4 Audit) Offline Verification:")
    print(f"  NSS solutions: {len(nss)} across {len(hosts_nss)} unique hosts | JerkColour accelerators: {len(jc)} (blended=0)")
    print(f"  SB1/SB2 gof=-2.0 cliff: {below_real}/{len(below)} real below vs {above_real}/{len(above)} real above (Fisher p={p_cliff:.2e})")
    print(f"  TIC 437041147 AstroSpectroSB1: sig={float(tic437[0]['significance']):.2f}, P={float(tic437[0]['period']):.2f} d")
    print(f"  TIC 150070085 spot-rotation SB1 mimic: sig={float(tic150[0]['significance']):.2f}, P={float(tic150[0]['period']):.2f} d")
    print("ALL PAPER 88 VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
