#!/usr/bin/env python3
"""Zero-dependency standard-library verifier for three-rubin-kbo-decam-itf-multiopp."""
from __future__ import annotations

import csv
import json
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
MU_SSB = 0.00029630927487993194  # AU^3 / day^2 (GM_Sun + 8 planets)

BAND_TO_V_TNO = {
    "V": 0.00, " ": 0.00, "": 0.00, "w": 0.20, "VR": 0.15,
    "g": -0.45, "r": 0.40, "R": 0.55, "i": 0.70, "I": 0.85,
    "z": 0.88, "y": 0.93, "G": 0.35, "c": -0.10, "o": 0.45,
}
BAND_TO_V_MPC = {
    "V": 0.00, " ": 0.00, "": 0.00, "w": -0.13, "VR": 0.00,
    "g": -0.35, "r": 0.23, "R": 0.23, "i": 0.39, "I": 0.39,
    "z": 0.37, "y": 0.36, "G": 0.28, "c": -0.05, "o": 0.33,
}

PSV_MAP = {
    "2026 HY20": ("2026_HY20_W84_ades2022.psv", 4),
    "2025 NZ551": ("2025_NZ551_W84_ades2022.psv", 7),
    "2025 MR350": ("2025_MR350_W84_ades2022.psv", 4),
}


def approx(a: float, b: float, tol: float, label: str) -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"{label}: got {a}, expected {b} (diff {abs(a-b):.6g} > {tol})")


def compute_hv_median(rows: list[dict[str, str]], band_map: dict[str, float]) -> float:
    vals: list[float] = []
    for row in rows:
        if not row["mag"]:
            continue
        mag = float(row["mag"])
        r = float(row["r_hel_au"])
        d = float(row["delta_au"])
        mv = mag + band_map.get(row["band"], 0.0)
        cos_a = max(-1.0, min(1.0, (r * r + d * d - 1.0) / (2.0 * r * d)))
        alpha = math.acos(cos_a)
        phi1 = math.exp(-3.33 * (math.tan(0.5 * alpha) ** 0.63))
        phi2 = math.exp(-1.87 * (math.tan(0.5 * alpha) ** 1.22))
        phase_mag = -2.5 * math.log10(0.85 * phi1 + 0.15 * phi2)
        vals.append(mv - 5.0 * math.log10(r * d) - phase_mag)
    assert vals, "No photometric rows available"
    return statistics.median(vals)


def check_ades_psv(desig: str, psv_name: str, expected_rows: int, decam_rows: list[dict[str, str]]) -> None:
    path = HERE / psv_name
    assert path.is_file(), f"Missing ADES PSV: {psv_name}"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "# version=2022", f"{psv_name}: missing # version=2022"

    section = ""
    observers: list[str] = []
    measurers: list[str] = []
    data_rows: list[list[str]] = []
    header_cols: list[str] = []

    for ln in lines:
        if ln.startswith("# "):
            section = ln[2:].strip()
            continue
        if ln.startswith("! "):
            if section == "observers" and ln.startswith("! name "):
                observers.append(ln[7:].strip())
            elif section == "measurers" and ln.startswith("! name "):
                measurers.append(ln[7:].strip())
            elif section == "comment" and ln.startswith("! line "):
                assert len(ln[7:]) <= 100, f"{psv_name}: comment exceeds 100 chars: {ln}"
            continue
        if "|" in ln:
            parts = [p.strip() for p in ln.split("|")]
            if not header_cols:
                header_cols = parts
            else:
                data_rows.append(parts)

    assert observers, f"{psv_name}: empty # observers"
    assert measurers == ["N. V. Sharma"], f"{psv_name}: unexpected # measurers {measurers}"
    assert "N. V. Sharma" not in observers, f"{psv_name}: measurer must be separate from # observers"
    assert len(data_rows) == expected_rows == len(decam_rows), (
        f"{psv_name}: row count {len(data_rows)} != expected {expected_rows}"
    )

    col_idx = {c: i for i, c in enumerate(header_cols)}
    decam_sorted = sorted(decam_rows, key=lambda r: float(r["mjd_utc"]))
    for row_vals, ref in zip(data_rows, decam_sorted):
        assert row_vals[col_idx["provID"]] == desig, f"{psv_name}: provID mismatch"
        assert row_vals[col_idx["stn"]] == "W84", f"{psv_name}: stn != W84"
        assert row_vals[col_idx["astCat"]] == "Gaia3", f"{psv_name}: astCat != Gaia3"
        assert row_vals[col_idx["photCat"]] == "Gaia3", f"{psv_name}: photCat != Gaia3"
        obs_t = row_vals[col_idx["obsTime"]]
        assert obs_t.endswith("Z") and "." in obs_t, f"{psv_name}: invalid obsTime {obs_t}"
        approx(float(row_vals[col_idx["ra"]]), float(ref["ra_deg"]), 1e-6, f"{psv_name} ra")
        approx(float(row_vals[col_idx["dec"]]), float(ref["dec_deg"]), 1e-6, f"{psv_name} dec")


def main() -> int:
    orbits_path = HERE / "orbits_3tnos.csv"
    astro_path = HERE / "astrometry_3tnos.csv"
    summary_path = HERE / "audit_summary.json"

    with orbits_path.open("r", encoding="utf-8", newline="") as f:
        orbits = list(csv.DictReader(f))
    with astro_path.open("r", encoding="utf-8", newline="") as f:
        astro = list(csv.DictReader(f))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    assert len(orbits) == 3, f"Expected 3 orbits, got {len(orbits)}"
    assert len(astro) == 86, f"Expected 86 total astrometry rows, got {len(astro)}"

    by_obj: dict[str, list[dict[str, str]]] = {}
    for row in astro:
        by_obj.setdefault(row["object"], []).append(row)

    for orb in orbits:
        desig = orb["id"]
        rows = by_obj[desig]
        n_tot = len(rows)
        assert n_tot == int(orb["n_obs_total"]), f"{desig}: n_obs mismatch"

        x05_rows = [r for r in rows if r["source"] == "mpc_anchor"]
        itf_rows = [r for r in rows if r["source"] == "itf"]
        w84_rows = [r for r in rows if r["source"] == "decam_new"]
        assert len(x05_rows) == int(orb["n_obs_x05"])
        assert len(itf_rows) == int(orb["n_obs_itf"])
        assert len(w84_rows) == int(orb["n_obs_w84_new"])

        # Recompute arc and residuals from astrometry table
        mjds = [float(r["mjd_utc"]) for r in rows]
        arc_days = max(mjds) - min(mjds)
        arc_yr = arc_days / 365.25
        approx(arc_days, float(orb["arc_days"]), 1e-3, f"{desig} arc_days")
        approx(arc_yr, float(orb["arc_yr"]), 1e-4, f"{desig} arc_yr")

        oc_ra = [float(r["oc_ra_as"]) for r in rows]
        oc_dec = [float(r["oc_dec_as"]) for r in rows]
        oc_2d = [float(r["oc_2d_as"]) for r in rows]
        for dx, dy, d2 in zip(oc_ra, oc_dec, oc_2d):
            approx(math.hypot(dx, dy), d2, 1e-4, f"{desig} O-C hypot")

        rms_1d = math.sqrt(sum(x * x + y * y for x, y in zip(oc_ra, oc_dec)) / (2.0 * n_tot))
        rms_2d = math.sqrt(sum(d * d for d in oc_2d) / n_tot)
        max_2d = max(oc_2d)
        dof = 2 * n_tot - 6
        red_chi2 = sum(x * x + y * y for x, y in zip(oc_ra, oc_dec)) / (0.10 * 0.10 * dof)

        approx(rms_1d, float(orb["rms_1d_as"]), 1e-4, f"{desig} rms_1d")
        approx(rms_2d, float(orb["rms_2d_as"]), 1e-4, f"{desig} rms_2d")
        approx(max_2d, float(orb["max_2d_as"]), 1e-4, f"{desig} max_2d")
        assert dof == int(orb["dof"])
        approx(red_chi2, float(orb["red_chi2_0p10"]), 2e-3, f"{desig} red_chi2")

        # Subset RMS checks
        rms_w84 = math.sqrt(
            sum(float(r["oc_ra_as"]) ** 2 + float(r["oc_dec_as"]) ** 2 for r in w84_rows)
            / (2.0 * len(w84_rows))
        )
        approx(rms_w84, float(orb["rms_1d_w84_new_as"]), 1e-4, f"{desig} rms_w84")

        # Keplerian identities (barycentric MU_SSB)
        a = float(orb["a_au"])
        e = float(orb["e"])
        q = float(orb["q_au"])
        Q = float(orb["Q_au"])
        n_day = float(orb["n_deg_day"])
        period_yr = float(orb["period_yr"])
        approx(a * (1.0 - e), q, 2e-4, f"{desig} q=a(1-e)")
        approx(a * (1.0 + e), Q, 2e-3, f"{desig} Q=a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
        approx(n_calc, n_day, 1e-6, f"{desig} mean motion")
        approx(360.0 / n_calc / 365.25, period_yr, 1e-2, f"{desig} period_yr")

        # Photometry & diameter bounds (p_V = 0.20 to 0.04)
        hv_tno = compute_hv_median(x05_rows, BAND_TO_V_TNO)
        hv_mpc = compute_hv_median(x05_rows, BAND_TO_V_MPC)
        approx(hv_tno, float(orb["H_V_tno"]), 2e-3, f"{desig} H_V_tno")
        approx(hv_mpc, float(orb["H_V_mpc"]), 2e-3, f"{desig} H_V_mpc")
        d_min = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * hv_tno))
        d_max = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * hv_tno))
        approx(d_min, float(orb["diameter_km_p020"]), 0.2, f"{desig} D_min")
        approx(d_max, float(orb["diameter_km_p004"]), 0.5, f"{desig} D_max")

        # Cross-check audit_summary.json (WAMO status I, 0/2500 non-wrapping nulls, LOOpO)
        sobj = summary["objects"][desig]
        assert sobj["wamo_live_2026_12_18"]["all_status_I_and_iau_desig_null"] is True
        nl = sobj["non_wrapping_nulls_2500"]
        assert nl["n_trials"] == 2500 and nl["non_wrapping_verified"] is True
        assert nl["joint_mover_like_hits"] == 0 and int(orb["null_mover_hits_2500"]) == 0

        # Check ADES 2022 PSV integrity
        psv_name, exp_n = PSV_MAP[desig]
        check_ades_psv(desig, psv_name, exp_n, w84_rows)

        print(
            f"OK {desig:10s} | {orb['oppositions']}-opp {arc_yr:5.2f} yr | N={n_tot:2d} | "
            f"a={a:6.3f} e={e:.4f} q={q:6.3f} i={float(orb['i_deg']):6.3f} deg | "
            f"RMS_1D={rms_1d:.4f}\" chi2/dof={red_chi2:.3f} | H_V={hv_tno:.2f} ({d_min:.0f}-{d_max:.0f} km) | "
            f"nulls=0/2500 (p_prod={nl['p_independent_product_upper']:.2e})"
        )

    # Specific LOOpO headline checks
    nz_t84 = summary["objects"]["2025 NZ551"]["cold_start_loopo"]["2023_ITF_T09_t841810"]["pred_2d_median_as"]
    approx(nz_t84, 0.0764, 1e-4, "2025 NZ551 LOOpO t841810")
    mr_max_loopo = max(
        v["pred_2d_median_as"] for v in summary["objects"]["2025 MR350"]["cold_start_loopo"].values()
    )
    assert mr_max_loopo <= 0.188, f"2025 MR350 max LOOpO median {mr_max_loopo} > 0.188"
    hy_max_loopo = max(
        v["pred_2d_median_as"] for v in summary["objects"]["2026 HY20"]["cold_start_loopo"].values()
    )
    assert hy_max_loopo <= 0.925, f"2026 HY20 max LOOpO median {hy_max_loopo} > 0.925"

    print("PASS: All 3 multi-opposition TNO orbits, 86 residuals, 3 ADES 2022 PSVs, LOOpO, and 0/2500 null controls verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
