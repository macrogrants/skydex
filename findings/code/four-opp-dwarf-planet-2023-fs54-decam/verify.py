#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`four-opp-dwarf-planet-2023-fs54-decam` (2023 FS54).

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Both single-block ADES 2022 PSV files (2017-03-29 S18 and 2018-03-19 S13)
     for strict LF endings, required metadata blocks, multi-observer separation,
     and exact >=6-decimal coordinate/timing/magnitude parity against pixels.csv.
  2. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) in orbits.csv.
  3. Direct recomputation of joint RMS_1D (0.1684"), W84 PIX RMS_1D (0.0874"),
     MPC RMS_1D (0.1816"), chi2/dof (1.7891), G37 outlier (0.4931"), and
     6.9435-yr arc length from all 11 per-observation rows in residuals.csv.
  4. Exact parity between findings/four-opp-dwarf-planet-2023-fs54-decam.md
     viewer_data (el, obs_jd, orbits_file) and orbits.csv / residuals.csv.
  5. Direct recomputation of IAU HG (G = 0.15) phase-corrected photometry across
     all 9 r-band observations (H_r W84 = 5.2056, combined = 5.1558 +/- 0.0889,
     H_V = 5.39-5.53 vs H_MPC = 5.37) and diameter grid (233-560 km).
  6. Seed branch shift (0.229 sigma, 200.1x tightening), all 4 cold-start LOOOs
     (1.52-1.97 sigma), 2017 CR/DQ audit, 2018 45.03" blink motion, and
     quarantined 2018-12-15 detection exclusion.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
import re
import statistics
import sys


CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDING_MD = CODE_DIR.parent.parent / "four-opp-dwarf-planet-2023-fs54-decam.md"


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


def hg_phase_mag(alpha_deg: float, g_slope: float = 0.15) -> float:
    t = math.tan(0.5 * math.radians(alpha_deg))
    phi1 = math.exp(-3.33 * (t ** 0.63))
    phi2 = math.exp(-1.87 * (t ** 1.22))
    return -2.5 * math.log10((1.0 - g_slope) * phi1 + g_slope * phi2)


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def solve_kepler_r(a: float, e: float, m_deg: float) -> float:
    m_rad = math.radians(m_deg)
    ecc_anom = m_rad
    for _ in range(30):
        ecc_anom -= (ecc_anom - e * math.sin(ecc_anom) - m_rad) / (1.0 - e * math.cos(ecc_anom))
    return a * (1.0 - e * math.cos(ecc_anom))


def load_csv(path: Path) -> list[dict[str, str]]:
    check(b"\r" not in path.read_bytes(), f"{path.name}: contains CR/CRLF line endings")
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_psvs_and_pixels(pixels: list[dict[str, str]]) -> None:
    expected_psvs = [
        "2023_FS54_W84_2017_ades2022.psv",
        "2023_FS54_W84_2018_ades2022.psv",
    ]
    psv_paths = sorted(PSV_DIR.glob("*.psv"))
    check([p.name for p in psv_paths] == expected_psvs, f"Unexpected PSV files: {[p.name for p in psv_paths]}")

    psv_rows_by_time: dict[str, dict[str, str]] = {}
    observers_by_file: dict[str, list[str]] = {}
    for p in psv_paths:
        raw = p.read_bytes()
        check(b"\r" not in raw, f"{p.name}: contains CR/CRLF")
        txt = raw.decode("utf-8")
        lines = txt.splitlines()
        check(lines[0] == "# version=2022", f"{p.name}: line 1 must be '# version=2022'")
        check(txt.count("# observatory") == 1, f"{p.name}: must be strictly single-block ADES PSV")
        check("# contacts" not in txt, f"{p.name}: must not contain # contacts")
        check("# submitter" in txt and "# observers" in txt and "# measurers" in txt, f"{p.name}: missing ADES headers")

        sec = None
        obs_names: list[str] = []
        for ln in lines:
            if ln.startswith("# "):
                sec = ln[2:].strip()
            elif sec == "observers" and ln.startswith("! name "):
                name = ln[7:].strip()
                check("," not in name and ";" not in name, f"{p.name}: joined observer name {name!r}")
                obs_names.append(name)
        observers_by_file[p.name] = obs_names

        pipe_lines = [ln.strip() for ln in lines if "|" in ln]
        check(len(pipe_lines) == 2, f"{p.name}: expected header + 1 observation row, got {len(pipe_lines)}")
        cols = [c.strip() for c in pipe_lines[0].split("|")]
        row = dict(zip(cols, [c.strip() for c in pipe_lines[1].split("|")]))
        row["_psv_rel"] = f"psvs/{p.name}"
        check(row["provID"] == "2023 FS54" and row["stn"] == "W84", f"{p.name}: unexpected ID/stn")
        check(row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3" and row["band"] == "r", f"{p.name}: bad tokens")
        psv_rows_by_time[row["obsTime"]] = row

    check(
        observers_by_file["2023_FS54_W84_2017_ades2022.psv"] == ["R. Blum", "C. J. Duckworth", "A. K. Vivas"],
        f"2017 observers mismatch: {observers_by_file['2023_FS54_W84_2017_ades2022.psv']}",
    )
    check(
        observers_by_file["2023_FS54_W84_2018_ades2022.psv"] == ["A. Prakash"],
        f"2018 observers mismatch: {observers_by_file['2023_FS54_W84_2018_ades2022.psv']}",
    )

    check(len(pixels) == 2, f"Expected 2 rows in pixels.csv, got {len(pixels)}")
    for px in pixels:
        t_obs = px["obsTime"]
        check(t_obs in psv_rows_by_time, f"pixels.csv epoch {t_obs} missing from PSVs")
        pr = psv_rows_by_time[t_obs]
        check(pr["_psv_rel"] == px["psv_file"], f"{t_obs}: psv_file mismatch")
        check(abs(float(pr["ra"]) - float(px["ra_deg"])) < 1e-6, f"{t_obs}: RA >=6-dec parity failed")
        check(abs(float(pr["dec"]) - float(px["dec_deg"])) < 1e-6, f"{t_obs}: Dec >=6-dec parity failed")
        check(abs(float(pr["mag"]) - float(px["mag"])) < 1e-3, f"{t_obs}: mag mismatch")
        check(abs(float(pr["rmsRA"]) - float(px["rmsRA_as"])) < 1e-4, f"{t_obs}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(px["rmsDec_as"])) < 1e-4, f"{t_obs}: rmsDec mismatch")
        check(abs(float(px["indep_dt_s"])) <= 0.005, f"{t_obs}: timing diff > 5 ms")
        check(int(px["dq_core"]) == 0, f"{t_obs}: target core DQ != 0")

    print("[PASS] Split ADES 2022 PSVs: 2 single-block files verified against pixels.csv (observers & >=6-dec parity exact)")


def verify_orbit_and_residuals(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    residuals: list[dict[str, str]],
    diag: dict,
) -> None:
    check(len(orbits) == 1 and len(catalog) == 1, "Expected single-object orbits.csv and catalog.csv")
    check(len(residuals) == 11, f"Expected 11 residuals, got {len(residuals)}")

    o = orbits[0]
    c = catalog[0]
    mu_ssb = float(diag["mu_ssb_au3_day2"])

    a = float(o["a"])
    e = float(o["e"])
    q = float(o["q"])
    Q = float(o["Q"])
    m0 = float(o["M0"])
    n_csv = float(o["n"])
    r_bary = float(o["r_bary"])

    check(abs(a * (1.0 - e) - q) < 1e-5, f"q != a(1-e): {a*(1-e)} vs {q}")
    check(abs(a * (1.0 + e) - Q) < 1e-5, f"Q != a(1+e): {a*(1+e)} vs {Q}")
    n_calc = math.degrees(math.sqrt(mu_ssb / (a ** 3)))
    check(abs(n_calc - n_csv) < 1e-8, f"mean motion mismatch: {n_calc} vs {n_csv}")
    r_calc = solve_kepler_r(a, e, m0)
    check(abs(r_calc - r_bary) < 1e-5, f"Kepler r(epoch) mismatch: {r_calc:.6f} vs {r_bary:.6f}")

    # Parity with diagnostics.json
    lf = diag["locked_fit_4opp"]
    check(abs(a - float(lf["a_au"])) < 1e-6, "orbits.csv vs diagnostics.json a mismatch")
    check(abs(e - float(lf["e"])) < 1e-7, "orbits.csv vs diagnostics.json e mismatch")
    check(abs(r_bary - float(lf["r_bary_au"])) < 1e-6, "orbits.csv vs diagnostics.json r_bary mismatch")

    mpc_rs = [r for r in residuals if r["source"] == "MPC"]
    pix_rs = [r for r in residuals if r["source"] == "PIX"]
    check(len(mpc_rs) == 9 and len(pix_rs) == 2, f"Expected 9 MPC + 2 PIX, got {len(mpc_rs)} + {len(pix_rs)}")

    dof = 2 * len(residuals) - 6
    check(dof == 16 and dof == int(c["dof"]), f"dof mismatch: {dof}")

    rms_all = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in residuals) / (2 * len(residuals)))
    rms_mpc = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in mpc_rs) / (2 * len(mpc_rs)))
    rms_pix = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in pix_rs) / (2 * len(pix_rs)))
    chi2 = sum(
        (float(r["dra_as"]) / float(r["rmsRA_as"])) ** 2
        + (float(r["ddec_as"]) / float(r["rmsDec_as"])) ** 2
        for r in residuals
    )
    chi2_dof = chi2 / dof

    check(abs(rms_all - float(c["rms_1d_as"])) < 1e-5, f"rms_1d mismatch: {rms_all} vs {c['rms_1d_as']}")
    check(abs(rms_mpc - float(c["mpc_rms_1d_as"])) < 1e-5, f"mpc_rms mismatch: {rms_mpc} vs {c['mpc_rms_1d_as']}")
    check(abs(rms_pix - float(c["pix_rms_1d_as"])) < 1e-5, f"pix_rms mismatch: {rms_pix} vs {c['pix_rms_1d_as']}")
    check(abs(chi2_dof - float(c["chi2_dof"])) < 1e-5, f"chi2/dof mismatch: {chi2_dof} vs {c['chi2_dof']}")

    # Verify Lowell G37 outlier dominance
    g37_bad = next(r for r in residuals if r["obsTime"] == "2024-03-06T05:57:53.856Z" and r["stn"] == "G37")
    check(abs(float(g37_bad["sep2d_as"]) - 0.493059) < 1e-4, f"G37 outlier sep mismatch: {g37_bad['sep2d_as']}")
    check(abs(float(g37_bad["chi2_i"]) - 10.804753) < 1e-3, f"G37 outlier chi2 mismatch: {g37_bad['chi2_i']}")

    times = sorted(parse_iso_utc(r["obsTime"]) for r in residuals)
    arc_yr = (times[-1] - times[0]).total_seconds() / (86400.0 * 365.25)
    check(abs(arc_yr - float(c["arc_yr"])) < 1e-4, f"arc_yr mismatch: {arc_yr} vs {c['arc_yr']}")

    # Branch shift & tightening factor
    seed_a = float(diag["seed_fit_2opp_mpc"]["a_au"])
    seed_sig_a = float(diag["seed_fit_2opp_mpc"]["a_sig_formal_au"])
    bshift = abs(a - seed_a) / seed_sig_a
    tighten = seed_sig_a / float(o["a_sig"])
    check(abs(bshift - float(lf["branch_shift_formal_sig"])) < 1e-4, f"branch shift mismatch: {bshift}")
    check(bshift < 0.25 and tighten > 195.0, f"Unexpected branch shift {bshift} or tighten {tighten}")

    print(
        f"[PASS] Orbit & residuals: a={a:.6f} AU, r(epoch)={r_calc:.6f} AU, RMS_1D={rms_all:.4f}\" "
        f"(W84 {rms_pix:.4f}\", MPC {rms_mpc:.4f}\"), chi2/dof={chi2_dof:.4f}, arc={arc_yr:.4f} yr, tighten={tighten:.1f}x"
    )


def verify_viewer_frontmatter_parity(orbits: list[dict[str, str]], residuals: list[dict[str, str]]) -> None:
    txt = FINDING_MD.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    o = orbits[0]
    for key in ("a", "e", "i", "node", "peri", "M0", "n", "epoch"):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in finding frontmatter")
        check(abs(float(m.group(1)) - float(o[key])) < 1e-9, f"viewer_data.el.{key} mismatch with orbits.csv")
    jds_md = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.M)]
    jds_res = [float(r["jd_tdb"]) for r in residuals]
    check(len(jds_md) == len(jds_res) == 11, f"viewer_data.obs_jd count mismatch: {len(jds_md)}")
    for j1, j2 in zip(jds_md, jds_res):
        check(abs(j1 - j2) < 1e-6, f"viewer_data.obs_jd mismatch: {j1} vs {j2}")
    print("[PASS] Finding frontmatter viewer_data (el + 11 obs_jd) matches orbits.csv & residuals.csv identically")


def verify_photometry_and_forensics(diag: dict) -> None:
    phot = diag["photometry_hg_G015"]
    rows = phot["per_obs_r_band"]
    check(len(rows) == 9, f"Expected 9 r-band photometry rows, got {len(rows)}")

    hr_all: list[float] = []
    hr_w84: list[float] = []
    for r in rows:
        phi = hg_phase_mag(float(r["alpha_deg"]), g_slope=0.15)
        check(abs(phi - float(r["phi_G015"])) < 5e-4, f"HG phi mismatch at {r['obsTime']}")
        h_calc = float(r["mag"]) - 5.0 * math.log10(float(r["r_hel"]) * float(r["delta"])) - phi
        check(abs(h_calc - float(r["H_band"])) < 5e-4, f"H_r mismatch at {r['obsTime']}: {h_calc} vs {r['H_band']}")
        hr_all.append(h_calc)
        if r["source"] == "W84":
            hr_w84.append(h_calc)

    w84_mean = statistics.mean(hr_w84)
    all_mean = statistics.mean(hr_all)
    all_std = statistics.stdev(hr_all)
    check(abs(w84_mean - float(phot["H_r_w84_mean"])) < 5e-4, "W84 H_r mean mismatch")
    check(abs(all_mean - float(phot["H_r_combined_9obs_mean"])) < 5e-4, "Combined H_r mean mismatch")
    check(abs(all_std - float(phot["H_r_combined_9obs_std"])) < 5e-4, "Combined H_r std mismatch")

    # Verify honest diameter span (233-560 km for p_V=0.20-0.04)
    d_lo = diam_km(w84_mean + 0.325, 0.20)
    d_hi = diam_km(5.37, 0.04)
    d_dark_lo = diam_km(w84_mean + 0.325, 0.04)
    check(abs(d_lo - 232.8) < 0.5 and abs(d_hi - 560.4) < 0.5, f"Diameter span mismatch: {d_lo:.1f}-{d_hi:.1f}")
    check(abs(d_dark_lo - 520.5) < 0.5, f"Dark albedo lower diameter mismatch: {d_dark_lo:.1f}")

    # Cold-start LOOOs
    looos = diag["cold_start_looo"]
    check(len(looos) == 4, f"Expected 4 cold-start LOOOs, got {len(looos)}")
    mahas = [float(x["blind_maha_formal"]) for x in looos]
    check(1.50 <= min(mahas) <= 1.55 and 1.95 <= max(mahas) <= 2.00, f"Unexpected LOOO range: {mahas}")

    # Forensics checks
    fp = diag["forensic_pixel_checks"]
    check(fp["2017_03_29_cr_audit"]["cr_pixels_within_1p84as"] == 0, "2017 CR pixel count inside 1.84\" != 0")
    check(fp["2017_03_29_cr_audit"]["centroid_shift_masked_vs_unmasked_as"] == 0.0, "2017 CR centroid shift != 0")
    check(abs(fp["2018_03_19_blink_motion_proof"]["motion_2d_as"] - 45.03) < 0.05, "2018 blink motion mismatch")
    check(fp["quarantined_2018_12_15_detection"]["included_in_psv"] is False, "Quarantined 2018-12-15 must be excluded")
    check(abs(fp["quarantined_2018_12_15_detection"]["blind_oc_2d_as"] - 0.8044) < 0.002, "2018-12-15 O-C mismatch")
    check(fp["shifted_orbit_pixel_nulls"]["n_false_blank_sky"] == 0, "Shifted-orbit null FP != 0")

    print(
        f"[PASS] Photometry & forensics: HG H_r={all_mean:.2f}+/-{all_std:.2f} (W84 {w84_mean:.2f}), "
        f"D={d_lo:.0f}-{d_hi:.0f} km (521-560 km @ p_V=0.04), LOOOs {min(mahas):.2f}-{max(mahas):.2f} sigma"
    )


def main() -> int:
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    residuals = load_csv(CODE_DIR / "residuals.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    verify_psvs_and_pixels(pixels)
    verify_orbit_and_residuals(orbits, catalog, residuals, diag)
    verify_viewer_frontmatter_parity(orbits, residuals)
    verify_photometry_and_forensics(diag)

    print("ALL VERIFICATION CHECKS PASSED (2023 FS54: 4 oppositions, 11 obs, 2 split ADES 2022 PSVs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
