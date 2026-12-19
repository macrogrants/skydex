#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`six-bright-dwarf-and-extreme-tnos-decam-cfht`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. All 22 ADES 2022 PSV files (26 archival W84 + 568 rows) against pixels.csv.
  2. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)) in orbits.csv.
  3. Direct recomputation of RMS_1D, MPC RMS_1D, PIX RMS_1D, chi2/dof, and arc lengths
     from all 152 per-observation residuals in residuals.csv.
  4. 2025 LK15 5-band red-TNO photometry (H_V = 4.93 +/- 0.05, D = 307-686 km) vs
     H_MPC = 4.58 / H_V_disc = 4.70 (D = 341-763 km) and W84 g vs Rubin Lg parity.
  5. 2024 FX28 legacy 2024 W84 outlier verification and archival+Rubin-only fit
     (a = 192.205 AU, RMS_1D = 0.0584", all 5 cold-start LOOOs <= 1.75 sigma).
  6. Seed branch shifts (<= 1.10 sigma_seed) and cold-start LOOO diagnostics.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
import statistics
import sys


CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"

EXPECTED_OBJECTS = [
    "2025 LK15",
    "2024 FX28",
    "2019 EP10",
    "2015 HT198",
    "2014 HC211",
    "2017 FC261",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"VERIFICATION FAILED: {msg}")


def parse_iso_utc(ts: str) -> dt.datetime:
    s = ts.strip().rstrip("Z")
    if "." in s:
        head, frac = s.split(".", 1)
        frac = (frac + "000000")[:6]
        s = f"{head}.{frac}"
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc)


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_psvs_and_pixels(pixels: list[dict[str, str]]) -> None:
    psv_paths = sorted(PSV_DIR.glob("*.psv"))
    check(len(psv_paths) == 22, f"Expected 22 PSV files, found {len(psv_paths)}")

    psv_rows_by_key: dict[tuple[str, str], dict[str, str]] = {}
    for p in psv_paths:
        txt = p.read_text(encoding="utf-8")
        check("# version=2022" in txt, f"{p.name}: missing # version=2022")
        check("# observatory" in txt and "# submitter" in txt, f"{p.name}: missing ADES header block")
        check("# observers" in txt and "# measurers" in txt, f"{p.name}: missing observers/measurers")
        pipe_lines = [ln.strip() for ln in txt.splitlines() if "|" in ln]
        check(len(pipe_lines) >= 2, f"{p.name}: no data rows")
        cols = [c.strip() for c in pipe_lines[0].split("|")]
        for ln in pipe_lines[1:]:
            row = dict(zip(cols, [c.strip() for c in ln.split("|")]))
            row["_psv_rel"] = f"psvs/{p.name}"
            key = (row["provID"], row["obsTime"])
            check(key not in psv_rows_by_key, f"Duplicate PSV row {key}")
            psv_rows_by_key[key] = row

    check(len(psv_rows_by_key) == 26, f"Expected 26 PSV rows, found {len(psv_rows_by_key)}")
    check(len(pixels) == 26, f"Expected 26 pixels.csv rows, found {len(pixels)}")

    stns = set()
    for px in pixels:
        key = (px["desig"], px["obsTime"])
        check(key in psv_rows_by_key, f"pixels.csv row {key} missing from PSVs")
        pr = psv_rows_by_key[key]
        check(pr["stn"] == px["stn"], f"{key}: stn mismatch")
        check(pr["band"] == px["band"], f"{key}: band mismatch")
        check(pr["_psv_rel"] == px["psv_file"], f"{key}: psv_file mismatch")
        check(abs(float(pr["ra"]) - float(px["ra_deg"])) < 2e-6, f"{key}: RA mismatch")
        check(abs(float(pr["dec"]) - float(px["dec_deg"])) < 2e-6, f"{key}: Dec mismatch")
        check(abs(float(pr["mag"]) - float(px["mag"])) < 1e-2, f"{key}: mag mismatch")
        check(abs(float(pr["rmsRA"]) - float(px["rmsRA_as"])) < 1e-3, f"{key}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(px["rmsDec_as"])) < 1e-3, f"{key}: rmsDec mismatch")
        check(abs(float(px["indep_dt_s"])) <= 0.005, f"{key}: timing delta exceeds 5 ms")
        stns.add(px["stn"])
    check(stns == {"W84", "568"}, f"Expected archival stations W84 and 568, got {stns}")
    print(f"[PASS] ADES 2022 PSVs: 22 files / 26 rows verified against pixels.csv (stations: {sorted(stns)})")


def verify_orbits_and_residuals(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    residuals: list[dict[str, str]],
    diag: dict,
) -> None:
    mu_ssb = float(diag["mu_ssb_au3_day2"])
    check(len(orbits) == 6, f"Expected 6 rows in orbits.csv, got {len(orbits)}")
    check(len(catalog) == 6, f"Expected 6 rows in catalog.csv, got {len(catalog)}")
    check(len(residuals) == 152, f"Expected 152 rows in residuals.csv, got {len(residuals)}")

    orb_map = {r["label"]: r for r in orbits}
    cat_map = {r["desig"]: r for r in catalog}
    res_by_obj: dict[str, list[dict[str, str]]] = {d: [] for d in EXPECTED_OBJECTS}
    for r in residuals:
        res_by_obj[r["desig"]].append(r)

    total_mpc = 0
    total_pix = 0
    for desig in EXPECTED_OBJECTS:
        o = orb_map[desig]
        c = cat_map[desig]
        rs = res_by_obj[desig]

        a = float(o["a"])
        e = float(o["e"])
        q = float(o["q"])
        Q = float(o["Q"])
        n_csv = float(o["n"])

        check(abs(a * (1.0 - e) - q) < 1e-4, f"{desig}: q != a(1-e)")
        check(abs(a * (1.0 + e) - Q) < 1e-4, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(mu_ssb / (a ** 3)))
        check(abs(n_calc - n_csv) < 1e-7, f"{desig}: mean motion mismatch ({n_calc} vs {n_csv})")

        mpc_rs = [r for r in rs if r["source"] == "MPC"]
        pix_rs = [r for r in rs if r["source"] == "PIX"]
        total_mpc += len(mpc_rs)
        total_pix += len(pix_rs)
        check(len(mpc_rs) == int(c["n_mpc"]), f"{desig}: n_mpc mismatch")
        check(len(pix_rs) == int(c["n_pix"]), f"{desig}: n_pix mismatch")

        n_tot = len(rs)
        dof = 2 * n_tot - 6
        check(dof == int(c["dof"]), f"{desig}: dof mismatch")

        rms_1d = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in rs) / (2 * n_tot))
        mpc_rms = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in mpc_rs) / (2 * len(mpc_rs)))
        pix_rms = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in pix_rs) / (2 * len(pix_rs)))
        chi2 = sum(
            (float(r["dra_as"]) / float(r["rmsRA_as"])) ** 2
            + (float(r["ddec_as"]) / float(r["rmsDec_as"])) ** 2
            for r in rs
        )
        chi2_dof = chi2 / dof

        check(abs(rms_1d - float(c["rms_1d_as"])) < 1e-4, f"{desig}: rms_1d mismatch")
        check(abs(mpc_rms - float(c["mpc_rms_1d_as"])) < 1e-4, f"{desig}: mpc_rms mismatch")
        check(abs(pix_rms - float(c["pix_rms_1d_as"])) < 1e-4, f"{desig}: pix_rms mismatch")
        check(abs(chi2_dof - float(c["chi2_dof"])) < 1e-4, f"{desig}: chi2/dof mismatch")

        times = sorted(parse_iso_utc(r["obsTime"]) for r in rs)
        arc_yr = (times[-1] - times[0]).total_seconds() / (86400.0 * 365.25)
        check(abs(arc_yr - float(c["arc_yr"])) < 1e-3, f"{desig}: arc_yr mismatch")

        # Seed branch shift check
        bs = diag["objects"][desig]["branch_shift"]
        check(abs(float(bs["da_sig_seed"])) <= 1.10 + 1e-6, f"{desig}: seed branch shift |da| > 1.10 sigma")
        check(abs(float(bs["dq_sig_seed"])) <= 1.10, f"{desig}: seed branch shift |dq| > 1.10 sigma")

    check(total_mpc == 126 and total_pix == 26, f"Expected 126 MPC + 26 PIX, got {total_mpc} + {total_pix}")
    print("[PASS] Orbits & residuals: 6 Keplerian identities, 152 residuals (126 MPC + 26 PIX), arcs & chi2/dof exact")


def verify_2025_lk15_photometry(diag: dict, cat_map: dict[str, dict[str, str]]) -> None:
    phot = diag["objects"]["2025 LK15"]["photometry_deep_dive"]
    rows = phot["per_obs"]
    check(len(rows) == 15, f"Expected 15 photometry rows for 2025 LK15, got {len(rows)}")

    hv_red = [float(r["H_V_red_tno"]) for r in rows]
    med_red = statistics.median(hv_red)
    mean_red = statistics.mean(hv_red)
    mad_sig = 1.4826 * statistics.median([abs(v - med_red) for v in hv_red])
    check(abs(med_red - 4.930) < 0.005, f"2025 LK15 H_V_red median mismatch: {med_red}")
    check(abs(mean_red - 4.930) < 0.005, f"2025 LK15 H_V_red mean mismatch: {mean_red}")
    check(0.03 <= mad_sig <= 0.07, f"2025 LK15 H_V_red scatter out of range: {mad_sig}")

    d_mpc_lo, d_mpc_hi = diam_km(4.58, 0.20), diam_km(4.58, 0.04)
    d_disc_lo, d_disc_hi = diam_km(float(cat_map["2025 LK15"]["H_V_disc"]), 0.20), diam_km(float(cat_map["2025 LK15"]["H_V_disc"]), 0.04)
    d_red_lo, d_red_hi = diam_km(med_red, 0.20), diam_km(med_red, 0.04)

    check(abs(d_mpc_lo - 360.6) < 0.5 and abs(d_mpc_hi - 806.3) < 0.5, "H_MPC=4.58 diameter mismatch")
    check(abs(d_disc_lo - 341.0) < 0.5 and abs(d_disc_hi - 762.6) < 0.5, "H_V_disc=4.701 diameter mismatch")
    check(abs(d_red_lo - 306.9) < 0.5 and abs(d_red_hi - 686.3) < 0.5, "H_V_red=4.93 diameter mismatch")

    # Cross-telescope g vs Lg parity (H_g = H_V_red_tno + 0.44)
    w84_g = [r for r in rows if r["stn"] == "W84" and r["band"] == "g"]
    x05_lg = [r for r in rows if r["stn"] == "X05" and r["band"] == "Lg"]
    check(len(w84_g) == 2 and len(x05_lg) == 1, "Unexpected g/Lg counts for 2025 LK15")
    hg_w84_mean = statistics.mean(r["H_V_red_tno"] + 0.44 for r in w84_g)
    hg_x05 = x05_lg[0]["H_V_red_tno"] + 0.44
    check(abs(hg_w84_mean - hg_x05) < 0.04, f"g vs Lg H_g diff too large: {hg_w84_mean - hg_x05:.3f}")

    sep_mag_2022 = next(r["mag"] for r in w84_g if r["obsTime"].startswith("2022-09-16"))
    check(abs(sep_mag_2022 - 21.66) < 0.005 and abs(x05_lg[0]["mag"] - 21.656) < 0.002, "Raw g/Lg mag mismatch")
    print(
        f"[PASS] 2025 LK15 photometry: H_MPC=4.58 (361-806 km), H_V_disc=4.70 (341-763 km), "
        f"5-band red-TNO H_V={med_red:.2f}+/-{mad_sig:.2f} ({d_red_lo:.0f}-{d_red_hi:.0f} km); "
        f"W84 g vs Rubin Lg delta H_g={hg_w84_mean - hg_x05:+.3f} mag"
    )


def verify_2024_fx28_deep_dive(diag: dict, residuals: list[dict[str, str]]) -> None:
    fx_res = [r for r in residuals if r["desig"] == "2024 FX28"]
    mpc_2024 = [r for r in fx_res if r["opp_key"] == "MPC_2024"]
    check(len(mpc_2024) == 2, f"Expected 2 legacy MPC_2024 rows for 2024 FX28, got {len(mpc_2024)}")
    seps = sorted([float(r["sep2d_as"]) for r in mpc_2024], reverse=True)
    check(abs(seps[0] - 0.555) < 0.002 and abs(seps[1] - 0.342) < 0.002, f"Unexpected MPC_2024 residuals: {seps}")
    check(all(r["has_reported_rms"] == "false" for r in mpc_2024), "MPC_2024 rows should be legacy un-uncertaintied")

    no24 = diag["objects"]["2024 FX28"]["deep_dive_no_mpc2024"]
    check(abs(float(no24["elems"]["a"]) - 192.2047) < 0.001, "No-2024 semimajor axis mismatch")
    check(abs(float(no24["rms_1d"]) - 0.0584) < 0.0005, "No-2024 RMS_1D mismatch")
    max_no24_looo = max(float(v["max_sigma"]) for v in no24["looo"].values())
    check(max_no24_looo <= 1.75 + 1e-6, f"No-2024 max LOOO exceeds 1.75 sigma: {max_no24_looo}")
    print(
        f"[PASS] 2024 FX28 deep-dive: 2 legacy 2024 W84 outliers ({seps[0]:.3f}\", {seps[1]:.3f}\"); "
        f"archival+Rubin-only fit a={no24['elems']['a']:.3f} AU, RMS_1D={no24['rms_1d']:.4f}\", "
        f"all 5 LOOOs <= {max_no24_looo:.2f} sigma"
    )


def main() -> int:
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    residuals = load_csv(CODE_DIR / "residuals.csv")
    diag = json.loads((CODE_DIR / "looo_and_diagnostics.json").read_text(encoding="utf-8"))

    cat_map = {r["desig"]: r for r in catalog}
    verify_psvs_and_pixels(pixels)
    verify_orbits_and_residuals(orbits, catalog, residuals, diag)
    verify_2025_lk15_photometry(diag, cat_map)
    verify_2024_fx28_deep_dive(diag, residuals)

    print("ALL VERIFICATION CHECKS PASSED (6/6 objects, 26/26 archival detections, 22/22 ADES PSVs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
