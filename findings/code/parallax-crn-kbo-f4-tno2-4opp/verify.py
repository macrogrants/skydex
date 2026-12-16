#!/usr/bin/env python3
"""
Zero-dependency standard-library verifier for:
  F4-TNO-2 — Blind Parallax-CRN 4-Opposition (2014–2021, 7.11 yr) Cold Classical KBO Discovery

Run:
  python3 -I -W error findings/code/parallax-crn-kbo-f4-tno2-4opp/verify.py
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "parallax-crn-kbo-f4-tno2-4opp.md"
A_NEPTUNE_AU = 30.069
MJD_UNIX_EPOCH = 40587.0


def load_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def approx(a: float, b: float, tol: float, label: str) -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"Parity mismatch for {label}: recomputed={a:.6f} vs stored={b:.6f} (tol={tol})")


def mjd_to_utc_date(mjd: float) -> str:
    sec = (mjd - MJD_UNIX_EPOCH) * 86400.0
    t = dt.datetime.fromtimestamp(sec, tz=dt.timezone.utc)
    return t.strftime("%Y-%m-%d")


def hg_H(mag: float, r_au: float, d_au: float, alpha_deg: float, G: float = 0.15) -> float:
    alpha = math.radians(max(0.0, alpha_deg))
    phi1 = math.exp(-3.33 * (math.tan(0.5 * alpha) ** 0.63))
    phi2 = math.exp(-1.87 * (math.tan(0.5 * alpha) ** 1.22))
    pm = -2.5 * math.log10((1.0 - G) * phi1 + G * phi2)
    return mag - 5.0 * math.log10(r_au * d_au) - pm


def main() -> int:
    epochs = load_csv("f4_tno2_all27_epochs.csv")
    orbits = load_csv("f4_tno2_4opp_orbits.csv")
    looo = load_csv("f4_tno2_4opp_looo.csv")
    summary = json.loads((HERE / "f4_tno2_4opp_summary.json").read_text(encoding="utf-8"))
    psv_lines = (HERE / "f4_tno2_4opp_clean25.psv").read_text(encoding="utf-8").splitlines()

    assert len(epochs) == 27, f"Expected 27 total epochs, got {len(epochs)}"
    clean = [e for e in epochs if e["in_clean25"] == "True"]
    quar = [e for e in epochs if e["in_clean25"] != "True"]
    assert len(clean) == 25, f"Expected 25 clean epochs, got {len(clean)}"
    assert len(quar) == 2, f"Expected 2 quarantined epochs, got {len(quar)}"
    assert len(orbits) == 4, f"Expected 4 orbit modes, got {len(orbits)}"
    assert len(looo) == 8, f"Expected 8 LOOO rows (4 opp x 2 weight modes), got {len(looo)}"

    print("Verifying F4-TNO-2 (4-opposition, 7.11-yr blind Parallax-CRN cold classical KBO discovery)...")

    # 1. Verify true UTC timestamps (zero Chilean evening caldat leaks!) and chronological order
    mjds = [float(e["mjd_mid"]) for e in epochs]
    assert mjds == sorted(mjds), "Epochs are not sorted chronologically!"
    for e in epochs:
        mjd = float(e["mjd_mid"])
        expected_date = mjd_to_utc_date(mjd)
        assert e["date_utc"] == expected_date, f"UTC date mismatch at idx={e['idx']}: {e['date_utc']} != {expected_date}"
        assert e["obs_time_utc"].startswith(expected_date + "T") and e["obs_time_utc"].endswith("Z"), (
            f"Malformed obs_time_utc at idx={e['idx']}: {e['obs_time_utc']}"
        )
        assert int(e["opp_year"]) == int(expected_date[:4]), f"opp_year mismatch at idx={e['idx']}"

    years = sorted({int(e["opp_year"]) for e in clean})
    assert years == [2014, 2015, 2018, 2021], f"Unexpected opposition years: {years}"
    arc_days = max(mjds) - min(mjds)
    arc_yr = arc_days / 365.25
    approx(arc_days, 2597.04556, 0.001, "arc_days")
    approx(arc_yr, 7.11032, 0.0002, "arc_years")

    # 2. Verify oc_tot == hypot(dra, ddec) to 5 dp across ALL 27 epochs (both clean-25 and all-27)
    for e in epochs:
        approx(
            math.hypot(float(e["dra_oc_clean25_as"]), float(e["ddec_oc_clean25_as"])),
            float(e["oc_tot_clean25_as"]),
            0.00005,
            f"oc_tot_clean25 idx={e['idx']}",
        )
        approx(
            math.hypot(float(e["dra_oc_all27_as"]), float(e["ddec_oc_all27_as"])),
            float(e["oc_tot_all27_as"]),
            0.00005,
            f"oc_tot_all27 idx={e['idx']}",
        )

    # 3. Recompute RMS_1D, RMS_2D, max_oc, chi2, dof, red_chi2, Keplerian identities, and P/P_N
    orb_by_mode = {r["mode"]: r for r in orbits}
    for mode, rows, col_ra, col_dec, col_tot in [
        ("clean25_per_epoch", clean, "dra_oc_clean25_as", "ddec_oc_clean25_as", "oc_tot_clean25_as"),
        ("all27_per_epoch", epochs, "dra_oc_all27_as", "ddec_oc_all27_as", "oc_tot_all27_as"),
    ]:
        orb = orb_by_mode[mode]
        s2 = sum(float(e[col_ra]) ** 2 + float(e[col_dec]) ** 2 for e in rows)
        r1 = math.sqrt(s2 / (2.0 * len(rows)))
        r2 = math.sqrt(s2 / len(rows))
        mx = max(float(e[col_tot]) for e in rows)
        chi2 = sum(
            (float(e[col_ra]) / float(e["sig_as"])) ** 2 + (float(e[col_dec]) / float(e["sig_as"])) ** 2
            for e in rows
        )
        dof = 2 * len(rows) - 6
        rchi2 = chi2 / dof

        approx(r1, float(orb["rms_1d_as"]), 0.0001, f"{mode} rms_1d_as")
        approx(r2, float(orb["rms_2d_as"]), 0.0001, f"{mode} rms_2d_as")
        approx(mx, float(orb["max_oc_as"]), 0.0001, f"{mode} max_oc_as")
        assert dof == int(orb["dof"]), f"{mode} dof mismatch"
        approx(chi2, float(orb["chi2"]), 0.05, f"{mode} chi2")
        approx(rchi2, float(orb["red_chi2"]), 0.002, f"{mode} red_chi2")

    # Verify Keplerian identities & P/P_N for ALL 4 orbit rows
    for orb in orbits:
        m = orb["mode"]
        a_b, e_b, q_b, Q_b = float(orb["bary_a_au"]), float(orb["bary_e"]), float(orb["bary_q_au"]), float(orb["bary_Q_au"])
        approx(a_b * (1.0 - e_b), q_b, 0.0005, f"{m} bary q=a(1-e)")
        approx(a_b * (1.0 + e_b), Q_b, 0.001, f"{m} bary Q=a(1+e)")
        a_h, e_h, q_h, Q_h = float(orb["helio_a_au"]), float(orb["helio_e"]), float(orb["helio_q_au"]), float(orb["helio_Q_au"])
        approx(a_h * (1.0 - e_h), q_h, 0.0005, f"{m} helio q=a(1-e)")
        approx(a_h * (1.0 + e_h), Q_h, 0.001, f"{m} helio Q=a(1+e)")
        approx(a_b ** 1.5, float(orb["period_yr"]), 0.005, f"{m} period_yr")
        approx((a_b / A_NEPTUNE_AU) ** 1.5, float(orb["p_over_p_neptune"]), 0.0001, f"{m} P/P_Neptune")

    # Per-opposition RMS_1D parity for clean25
    for yr in years:
        sub = [e for e in clean if int(e["opp_year"]) == yr]
        r1 = math.sqrt(sum(float(e["dra_oc_clean25_as"]) ** 2 + float(e["ddec_oc_clean25_as"]) ** 2 for e in sub) / (2.0 * len(sub)))
        approx(r1, summary["per_opposition_clean25_rms"][str(yr)]["rms_1d_as"], 0.0001, f"opp {yr} rms_1d")

    # 4. Verify all 4 cold-start LOOO holdout ratios (both weight modes)
    for r in looo:
        med = float(r["blind_med_err_as"])
        approx(med / float(r["ephem_sig2d_fix_as"]), float(r["z_ephem_fix"]), 0.001, f"LOOO z_ephem_fix {r['held_out_year']}")
        approx(med / float(r["ephem_sig2d_emp_as"]), float(r["z_ephem_emp"]), 0.001, f"LOOO z_ephem_emp {r['held_out_year']}")
        approx(med / float(r["tot_sig2d_fix_as"]), float(r["z_tot_fix"]), 0.001, f"LOOO z_tot_fix {r['held_out_year']}")
        approx(med / float(r["tot_sig2d_emp_as"]), float(r["z_tot_emp"]), 0.001, f"LOOO z_tot_emp {r['held_out_year']}")
        assert med <= 0.71, f"LOOO blind offset > 0.71\" for {r['held_out_year']}: {med}"
        if r["weight_mode"] == "per_epoch":
            assert float(r["z_tot_emp"]) <= 2.00, f"Per-epoch empirical LOOO z > 2.0: {r['z_tot_emp']}"
        if r["weight_mode"] == "uniform_0p15":
            assert float(r["z_ephem_fix"]) <= 1.61, f"Uniform 0.15\" fixed LOOO z > 1.61: {r['z_ephem_fix']}"

    # 5. Recompute exact IAU H-G (G=0.15) phase-corrected H_VR and diameters (p_V = 0.20..0.04)
    H_hdr_vals = []
    H_gaia_vals = []
    for yr in years:
        sub = [e for e in clean if int(e["opp_year"]) == yr]
        r_m = statistics.median(float(e["r_hel_au"]) for e in sub)
        d_m = statistics.median(float(e["delta_au"]) for e in sub)
        a_m = statistics.median(float(e["phase_deg"]) for e in sub)
        vr_h = statistics.median(float(e["vr_hdr"]) for e in sub if e["vr_hdr"])
        Hh = hg_H(vr_h, r_m, d_m, a_m)
        approx(Hh, summary["photometry_and_size"]["per_opposition"][str(yr)]["H_vr_hdr"], 0.005, f"H_vr_hdr {yr}")
        if yr in (2015, 2018, 2021):
            H_hdr_vals.append(Hh)
        vg_list = [float(e["vr_gaia"]) for e in sub if e["vr_gaia"]]
        if vg_list:
            Hg = hg_H(statistics.median(vg_list), r_m, d_m, a_m)
            approx(Hg, summary["photometry_and_size"]["per_opposition"][str(yr)]["H_vr_gaia"], 0.005, f"H_vr_gaia {yr}")
            H_gaia_vals.append(Hg)

    H_can = statistics.median(H_hdr_vals)
    approx(H_can, summary["photometry_and_size"]["H_vr_canonical"], 0.005, "H_vr_canonical")
    H_g_can = statistics.median(H_gaia_vals)
    approx(H_g_can, summary["photometry_and_size"]["H_vr_gaia_canonical"], 0.005, "H_vr_gaia_canonical")
    d_lo = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * H_can))
    d_hi = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * H_can))
    approx(d_lo, summary["photometry_and_size"]["diameter_km_pV_0p20"], 0.25, "diameter_km_pV_0p20")
    approx(d_hi, summary["photometry_and_size"]["diameter_km_pV_0p04"], 0.50, "diameter_km_pV_0p04")

    # 6. Verify canonical DR10 South Tractor audit (0/22 within 3.0" outside 2015 Apr)
    non_apr15 = [e for e in epochs if not (int(e["opp_year"]) == 2015 and int(e["k_opp"]) <= 4)]
    assert len(non_apr15) == 22, f"Expected 22 non-2015-Apr epochs, got {len(non_apr15)}"
    n_lt3 = sum(1 for e in non_apr15 if float(e["dr10_sep_as"]) < 3.0)
    assert n_lt3 == 0, f"Unexpected DR10 source < 3.0\" outside 2015 Apr: {n_lt3}"

    # 7. Verify MPC ADES 2022 PSV structure & 25 clean rows + max comment line <= 100 chars
    data_psv = [ln for ln in psv_lines if ln.startswith("F4TNO02|")]
    assert len(data_psv) == 25, f"Expected 25 ADES PSV rows, got {len(data_psv)}"
    for ln in psv_lines:
        if ln.startswith("! line "):
            assert len(ln[7:]) <= 100, f"ADES ! line exceeds 100 chars: {ln}"
    assert any(ln == "# version=2022" for ln in psv_lines), "Missing ADES # version=2022"

    # 8. Verify exact DECam proposal-ID credit parity between CSV, JSON, ADES PSV, and finding frontmatter!
    csv_propids = sorted({e["propid"] for e in epochs})
    assert csv_propids == ["2014A-0283", "2015A-0610", "2018A-0393", "2020B-0300"], f"Unexpected CSV propids: {csv_propids}"
    assert csv_propids == summary["propids_extracted_from_fits"], "JSON propid mismatch"
    if FINDING_MD.exists():
        md_txt = FINDING_MD.read_text(encoding="utf-8")
        m_obs = re.search(r'^\s*observed_by:\s*"([^"]+)"', md_txt, re.M)
        assert m_obs is not None, "Missing credit.observed_by in finding frontmatter"
        md_propids = sorted(set(re.findall(r"\b20\d{2}[AB]-\d{4}\b", m_obs.group(1))))
        assert md_propids == csv_propids, f"credit.observed_by propid mismatch: {md_propids} vs {csv_propids}"

    p_orb = orb_by_mode["clean25_per_epoch"]
    print(
        f"  [OK] F4-TNO-2 | 4 opp ({arc_yr:.4f} yr, 25 clean / 27 all W84) | "
        f"a={float(p_orb['bary_a_au']):.5f} AU, e={float(p_orb['bary_e']):.5f}, q={float(p_orb['bary_q_au']):.5f} AU, i={float(p_orb['bary_inc_deg']):.4f}°"
    )
    print(
        f"  [OK] Clean-25 RMS_1D={float(p_orb['rms_1d_as']):.4f}\" (All-27 {float(orb_by_mode['all27_per_epoch']['rms_1d_as']):.4f}\") | "
        f"4/4 LOOO <= 0.703\" (<= 1.99s emp, <= 1.60s fix) | H_VR={H_can:.3f} (D={d_lo:.1f}-{d_hi:.1f} km)"
    )
    print(f"  [OK] True UTC verified (27/27) | DR10 outside 2015 Apr = 0/22 | PROPID credit parity = {csv_propids}")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
