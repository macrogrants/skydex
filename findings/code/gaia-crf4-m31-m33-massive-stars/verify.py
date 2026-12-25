#!/usr/bin/env python3
"""Offline verification of Paper 85 (Mitra & Cao 2026, DOI 10.5281/zenodo.25639991):
Local Group Massive-Star Contamination in Gaia DR4 (Gaia-CRF4) Across M31 and M33.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_csv(name):
    with (HERE / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    stars = load_csv("m31_m33_20_stars_in_gaia_crf4.csv")
    qsos = load_csv("m31_m33_19_confirmed_qsos_in_members.csv")

    assert len(stars) == 20, f"Expected 20 stars, got {len(stars)}"
    assert all(r["used_for_reference_frame_spin"] == "True" for r in stars)
    assert all(r["in_crf4"] == "True" for r in stars)

    spec = [r for r in stars if r["evidence_tier"] == "SPEC_CONFIRMED"]
    phot = [r for r in stars if r["evidence_tier"] == "PHOT_RSG_M21"]
    spec_m31 = [r for r in spec if r["galaxy"] == "M31"]
    spec_m33 = [r for r in spec if r["galaxy"] == "M33"]
    assert len(spec) == 17 and len(phot) == 3
    assert len(spec_m31) == 9 and len(spec_m33) == 8

    new_dr4 = [r for r in spec if r["in_crf3"] == "False"]
    wise_det = [r for r in spec if r["W1_W2"] not in ("", None)]
    wise_agn = [r for r in wise_det if float(r["W1_W2"]) > 0.70]
    has_zqsoc = [r for r in spec if r["redshift_qsoc"] not in ("", None)]
    dsc_star = [r for r in spec if r["classlabel_dsc"] == "star"]
    m31_low_p = [r for r in spec_m31 if r["p_mem"] and float(r["p_mem"]) < 0.002]

    assert len(new_dr4) == 4, f"Expected 4 new in DR4, got {len(new_dr4)}"
    assert len(wise_det) == 15 and len(wise_agn) == 14
    assert len(has_zqsoc) == 12 and len(dsc_star) == 11
    assert len(m31_low_p) == 8

    # Inverse-variance weighted mean proper motion of the 8 confirmed M33 stars (uas/yr)
    w_ra = [1.0 / (float(r["pmra_error"]) * 1000.0) ** 2 for r in spec_m33]
    w_dec = [1.0 / (float(r["pmdec_error"]) * 1000.0) ** 2 for r in spec_m33]
    mu_ra = sum(w * float(r["pmra"]) * 1000.0 for w, r in zip(w_ra, spec_m33)) / sum(w_ra)
    sig_ra = 1.0 / math.sqrt(sum(w_ra))
    mu_dec = sum(w * float(r["pmdec"]) * 1000.0 for w, r in zip(w_dec, spec_m33)) / sum(w_dec)
    sig_dec = 1.0 / math.sqrt(sum(w_dec))
    chi2_8 = (mu_ra / sig_ra) ** 2 + (mu_dec / sig_dec) ** 2
    p_8 = math.exp(-0.5 * chi2_8)  # exact chi^2 survival for dof=2

    assert abs(mu_ra - 70.0) < 0.2 and abs(sig_ra - 13.9) < 0.2
    assert abs(mu_dec - 35.3) < 0.2 and abs(sig_dec - 12.8) < 0.2
    assert abs(chi2_8 - 33.1) < 0.3

    # Reverse contamination in M31M33Members
    assert len(qsos) == 19
    qso_m33 = [r for r in qsos if r["gal"] == "M33"]
    qso_m31 = [r for r in qsos if r["gal"] == "M31"]
    qso_spin = [r for r in qsos if r["used_spin"] == "True"]
    zs = [float(r["mq_z"] or r["sdss_z"]) for r in qsos]
    assert len(qso_m33) == 15 and len(qso_m31) == 4 and len(qso_spin) == 18
    assert all(float(r["p_max"]) > 0.90 for r in qsos)

    print("Paper 85 (Gaia-CRF4 M31/M33 Massive-Star Contamination) Offline Verification:")
    print(f"  Spin-frame stars: {len(spec)} confirmed ({len(spec_m31)} M31, {len(spec_m33)} M33) + {len(phot)} phot RSGs = {len(stars)}")
    print(f"  Newly promoted in DR4 (in_crf3=False): {len(new_dr4)}/{len(spec)} ({100*len(new_dr4)/len(spec):.1f}%)")
    print(f"  AllWISE W1-W2 > 0.70 among WISE-detected: {len(wise_agn)}/{len(wise_det)} ({100*len(wise_agn)/len(wise_det):.1f}%)")
    print(f"  Spurious z_qsoc: {len(has_zqsoc)}/{len(spec)} ({100*len(has_zqsoc)/len(spec):.1f}%) | classlabel_dsc=star: {len(dsc_star)}/{len(spec)} ({100*len(dsc_star)/len(spec):.1f}%)")
    print(f"  8 confirmed M33 stars alone: wPM = ({mu_ra:+.1f} +/- {sig_ra:.1f}, {mu_dec:+.1f} +/- {sig_dec:.1f}) uas/yr | chi2={chi2_8:.1f}, p={p_8:.2e}")
    print(f"  Reverse M31M33Members P>0.90 quasars: {len(qsos)} ({len(qso_m33)} M33, {len(qso_m31)} M31; {len(qso_spin)} in spin frame; z={min(zs):.3f}-{max(zs):.3f})")
    print(f"  Confirmed M31 stars missed at P_M31 < 0.002: {len(m31_low_p)}/{len(spec_m31)}")
    print("ALL PAPER 85 VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
