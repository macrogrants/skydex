#!/usr/bin/env python3
"""Offline verification of SPHEREx spectrophotometry, differential astrometry,
Candidate F injection / Atlas rotation controls, and 293-query archival inventory
for Project Hephaistos A-J. Uses Python stdlib only.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv(name):
    with (HERE / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def ffloat(val):
    return float(val) if val not in ("", "nan", "NaN", "None", None) else math.nan


def main():
    master = {r["key"]: r for r in read_csv("master_summary_table.csv")}
    gaia = {r["label"]: r for r in read_csv("hephaistos_gaia_dr4.csv")}
    psf = {int(r["band"]): r for r in read_csv("F_psf_summary.csv")}
    inj = {r["case"]: r for r in read_csv("F_injection_test.csv")}
    mom = {float(r["radius_arcsec"]): r for r in read_csv("F_w3_moments.csv")}
    epochs = read_csv("A_epoch_offsets.csv")
    field = {int(r["ls_id"]): r for r in read_csv("field_forced_photometry.csv")}
    inv = read_csv("inventory.csv")
    b_spec = read_csv("B_btfit.csv")
    f_spec = read_csv("F_btfit.csv")

    assert len(gaia) == 10 and set(gaia) == set("ABCDEFGHIJ")
    assert len(master) == 23

    # Candidate B: +8.9 sigma D6 excess and 514.0 mas eastward D56-D23 shift
    b = master["B"]
    assert gaia["B"]["source_id"] == "4843191593270342656"
    assert round(ffloat(b["d6_exc"]), 1) == 187.3
    assert round(ffloat(b["d6_sig"]), 1) == 8.9
    assert round(ffloat(b["emp_d6_sig"]), 1) == 6.1
    assert round(ffloat(b["d56_23_mas"]), 1) == 514.0
    assert round(ffloat(b["d56_23_sig"]), 1) == 8.3
    assert round(ffloat(b["d56_23_sig_floor50"]), 2) == 6.45
    b_d6 = [ffloat(r["bt_resid_sigma"]) for r in b_spec if int(r["det"]) == 6]
    assert round(min(b_d6), 2) == 1.14 and round(max(b_d6), 2) == 3.83

    # Candidate A: 108.4 mas shift drops to 2.07 sigma under 50 mas floor; radio epoch check
    a = master["A"]
    assert gaia["A"]["source_id"] == "3496509309189181184"
    assert round(ffloat(a["d56_23_mas"]), 1) == 108.4
    assert round(ffloat(a["d56_23_sig"]), 1) == 6.9
    assert round(ffloat(a["d56_23_sig_floor50"]), 2) == 2.07
    a_sph = {r["survey"]: r for r in epochs if r["frame"] == "SPHEREx"}
    assert round(ffloat(a_sph["low2"]["sep_residual"]), 3) == 1.546
    assert round(ffloat(a_sph["mid"]["sep_residual"]), 3) == 2.083
    assert round(ffloat(a_sph["high"]["sep_residual"]), 3) == 1.843

    # Candidate F: photospheric below 5 um, fails injection & Atlas W3/W4 rotation controls
    f = master["F"]
    assert gaia["F"]["source_id"] == "2956570141274256512"
    assert round(ffloat(f["av_d4_sig"]), 1) == 0.6
    assert round(ffloat(f["av_d6_sig"]), 1) == 1.5
    assert round(ffloat(f["emp_d6_sig"]), 1) == -1.6
    assert round(ffloat(f["d56_23_mas"]), 1) == 15.7
    assert round(ffloat(f["d56_23_sig_floor50"]), 2) == 0.28
    assert round(ffloat(inj["d56_three_eastern_d46"]["d56_23_mas"]), 1) == 104.7
    assert round(ffloat(inj["d23_d56_three_eastern_bands"]["d56_23_mas"]), 1) == 178.5
    assert round(ffloat(psf[3]["empty_p"]), 3) == 0.309 and psf[3]["beats_rotations"] == "False"
    assert round(ffloat(psf[4]["empty_p"]), 3) == 0.210 and psf[4]["beats_rotations"] == "False"
    assert round(ffloat(mom[6.0]["dra_arcsec"]), 2) == 0.10
    assert round(ffloat(mom[10.0]["dra_arcsec"]), 2) == -0.21
    assert round(ffloat(field[10995315274417954]["w3_ujy"]), 1) == 1547.3
    assert round(ffloat(field[10995315274417955]["w3_ujy"]), 1) == -471.1
    assert len(f_spec) == 102

    # 293 archival requests, 17 errors, MAST JWST position counts = 0 for F/H/I/J vs 27 for D
    n_inv = len(inv)
    n_err = sum(1 for r in inv if r["status"] == "error")
    assert n_inv == 293 and n_err == 17
    mast_pos = {r["target"]: int(float(r["matches"])) for r in inv if r["archive"] == "mast_position_count" and r["status"] == "ok"}
    assert mast_pos == {"D": 27, "F": 0, "H": 0, "I": 0, "J": 0}

    # Negative-control envelope
    negs = [master[f"NegCtrl_{i:02d}"] for i in range(1, 11)]
    max_av_d6 = max(ffloat(r["av_d6_sig"]) for r in negs)
    max_d56 = max(ffloat(r["d56_23_mas"]) for r in negs)
    assert round(max_av_d6, 1) == 2.7 and round(max_d56, 1) == 283.0

    print("PASS: All Project Hephaistos A-J SPHEREx + 293-query archival assertions verified.")
    print(f"  Candidate B (Gaia DR4 {gaia['B']['source_id']}): D6 = +{b['d6_exc']} uJy (+{b['d6_sig']} sigma), D56-D23 = {b['d56_23_mas']} mas ({b['d56_23_sig_floor50']} sigma floored)")
    print(f"  Candidate F (Gaia DR4 {gaia['F']['source_id']}): D6(Av) = +{f['av_d6_sig']} sigma, D56-D23 = {f['d56_23_mas']} mas (vs {inj['d56_three_eastern_d46']['d56_23_mas']}-{inj['d23_d56_three_eastern_bands']['d56_23_mas']} mas injected); Atlas W3 p={psf[3]['empty_p']}, W4 p={psf[4]['empty_p']}")
    print(f"  Inventory: {n_inv} queries ({n_inv - n_err} ok, {n_err} errors); MAST JWST 10\" counts: {mast_pos}")


if __name__ == "__main__":
    main()
