#!/usr/bin/env python3
"""Deterministic offline verification of all bundled Roman x Gaia DR4 exoplanet tables."""
import csv
import pathlib
import statistics

HERE = pathlib.Path(__file__).resolve().parent


def read_rows(name):
    with open(HERE / name, "r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    tgt = read_rows("on_detector_targets_158.csv")
    assert len(tgt) == 158, "Expected 158 targets, got %d" % len(tgt)
    n_new = sum(1 for r in tgt if not r["known_system"].strip())
    n_tr = sum(1 for r in tgt if r["in_vari_transit"].strip().lower() == "true")
    assert n_new == 69, "Expected 69 new Gaia DR4 targets"
    assert n_tr == 25, "Expected 25 vari_planetary_transit targets"

    pc = read_rows("blind_positive_controls_15.csv")
    assert len(pc) == 15 and all(r["recovered_blind"].strip().lower() == "true" for r in pc)
    med_err = statistics.median(float(r["rho_err_arcsec"]) for r in pc)
    assert med_err < 0.06, "Expected median |d_rho| < 0.06 arcsec"

    cc = read_rows("contrast_curves_5sig.csv")
    f146_1 = [float(r["contrast_5sig_50pct_dmag"]) for r in cc if r["filt"] == "f146" and float(r["sep_arcsec"]) == 1.0][0]
    f213_3 = [float(r["contrast_5sig_50pct_dmag"]) for r in cc if r["filt"] == "f213" and float(r["sep_arcsec"]) == 3.0][0]
    assert f146_1 > 6.5 and f213_3 > 8.0, "Unexpected 5-sigma contrast bounds"

    vet = read_rows("resolved_companions_vetted.csv")
    assert len(vet) == 8, "Expected 8 vetted systems"
    print(
        "OFFLINE VERIFY PASS: 158 targets (69 new, 89 known), 15/15 blind positive controls "
        "(med |drho|=%.3f arcsec), F146@1as=%.2fm, F213@3as=%.2fm, 8 vetted systems."
        % (med_err, f146_1, f213_3)
    )


if __name__ == "__main__":
    main()
