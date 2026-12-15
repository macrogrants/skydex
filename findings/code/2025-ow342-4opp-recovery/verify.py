#!/usr/bin/env python3
"""
Pure-stdlib offline verifier for 2025 OW342 (K25OY2W) 4-opposition DECam + Rubin recovery.
Runs cleanly under `python3 -I findings/code/2025-ow342-4opp-recovery/verify.py` with zero
external dependencies and zero network access.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
CSV_PATH = HERE / "2025_OW342_obs.csv"
SUMMARY_PATH = HERE / "summary.json"
FINDING_MD = REPO_ROOT / "findings" / "2025-ow342-4opp-recovery.md"
ASSET_WEBP = REPO_ROOT / "findings" / "assets" / "2025-ow342-4opp-recovery.webp"

MU_SSB = 2.963092725338e-04  # AU^3 / day^2 (Sun + 8 planets barycentric)
A_NEPTUNE_AU = 30.06896348
TAI_MINUS_UTC_S = 37.0


def assert_close(actual: float, expected: float, tol: float, label: str) -> None:
    if abs(actual - expected) > tol:
        raise AssertionError(f"{label}: actual={actual} expected={expected} (tol={tol})")


def parse_simple_frontmatter(md_text: str) -> str:
    if not md_text.startswith("---"):
        raise AssertionError("Finding markdown missing opening YAML frontmatter delimiter")
    parts = md_text.split("---", 2)
    if len(parts) < 3:
        raise AssertionError("Finding markdown missing closing YAML frontmatter delimiter")
    return parts[1]


def extract_yaml_scalar(fm: str, key: str) -> str:
    m = re.search(rf"(?m)^\s*{re.escape(key)}:\s*(.+?)\s*$", fm)
    if not m:
        raise AssertionError(f"Frontmatter missing key `{key}`")
    return m.group(1).strip().strip('"').strip("'")


def check_hygiene(files: list[pathlib.Path]) -> None:
    # Structural pattern checks only (no hardcoded literal tokens)
    abs_home_re = re.compile(r"(?<!\w)/(?:Users|home)/[A-Za-z0-9._-]+/")
    win_home_re = re.compile(r"(?<!\w)[A-Z]:\\Users\\[A-Za-z0-9._-]+\\")
    email_re = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    for fp in files:
        txt = fp.read_text(encoding="utf-8")
        if abs_home_re.search(txt) or win_home_re.search(txt):
            raise AssertionError(f"Local filesystem path detected in {fp.name}")
        if email_re.search(txt):
            raise AssertionError(f"Email address detected in {fp.name}")


def main() -> int:
    # 1. Presence & asset verification
    for req in (CSV_PATH, SUMMARY_PATH, FINDING_MD, ASSET_WEBP):
        if not req.is_file():
            raise AssertionError(f"Required file missing: {req}")

    webp_bytes = ASSET_WEBP.read_bytes()
    if not (webp_bytes[:4] == b"RIFF" and webp_bytes[8:12] == b"WEBP"):
        raise AssertionError("Figure asset is not a valid WebP file")
    if len(webp_bytes) >= 145 * 1024:
        raise AssertionError(f"Figure asset {len(webp_bytes)/1024:.1f} KB >= 145 KB limit")

    # 2. Structural hygiene across all text files in the PR
    check_hygiene([CSV_PATH, SUMMARY_PATH, FINDING_MD, pathlib.Path(__file__).resolve()])

    # 3. Load and verify CSV observations
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != 26:
        raise AssertionError(f"Expected 26 observations, got {len(rows)}")

    mjds_utc = [float(r["mjd_utc"]) for r in rows]
    for i in range(1, len(mjds_utc)):
        if mjds_utc[i] <= mjds_utc[i - 1]:
            raise AssertionError(
                f"CSV not strictly chronologically sorted at row {i + 1}: "
                f"{mjds_utc[i]} <= {mjds_utc[i - 1]}"
            )

    # Verify exact breakdown by opposition & source
    opp_counts: dict[int, int] = {}
    for r in rows:
        opp = int(r["opposition"])
        opp_counts[opp] = opp_counts.get(opp, 0) + 1
    expected_counts = {2021: 2, 2024: 2, 2025: 19, 2026: 3}
    if opp_counts != expected_counts:
        raise AssertionError(f"Opposition count mismatch: {opp_counts} != {expected_counts}")

    # Verify Rubin 2026 TAI-UTC offset (< 1e-6 s) and 18-digit diaSourceId
    rubin_rows = [r for r in rows if r["source"] == "Rubin_orphan"]
    if len(rubin_rows) != 3:
        raise AssertionError(f"Expected 3 Rubin 2026 rows, got {len(rubin_rows)}")
    expected_dsids = {"170587116125814901", "170653060189126794", "170666286829273238"}
    seen_dsids = set()
    for r in rubin_rows:
        if r["obscode"] != "X05":
            raise AssertionError(f"Rubin row obscode must be X05, got {r['obscode']}")
        mjd_u = float(r["mjd_utc"])
        mjd_t = float(r["mjd_tai"])
        dt_s = (mjd_t - mjd_u) * 86400.0
        assert_close(dt_s, TAI_MINUS_UTC_S, 1e-4, f"TAI-UTC on {r['diasourceid']}")
        assert_close(mjd_t - mjd_u, TAI_MINUS_UTC_S / 86400.0, 1e-6 / 86400.0 + 1e-9, "TAI-UTC days")
        dsid = r["diasourceid"].strip()
        if not re.fullmatch(r"\d{18}", dsid):
            raise AssertionError(f"Invalid 18-digit diasourceid: {dsid}")
        seen_dsids.add(dsid)
    if seen_dsids != expected_dsids:
        raise AssertionError(f"Rubin diasourceid set mismatch: {seen_dsids}")

    # Verify DECam 2021 & 2024 provenance (W84, expnum, ccd, 32-char md5)
    decam_rows = [r for r in rows if r["source"].startswith("DECam_")]
    if len(decam_rows) != 4:
        raise AssertionError(f"Expected 4 DECam rows, got {len(decam_rows)}")
    expected_expnums = {"1027230", "1027254", "1317781", "1317803"}
    seen_expnums = set()
    for r in decam_rows:
        if r["obscode"] != "W84":
            raise AssertionError(f"DECam row obscode must be W84, got {r['obscode']}")
        seen_expnums.add(r["fits_expnum"].strip())
        if not re.fullmatch(r"[0-9a-f]{32}", r["fits_md5"].strip()):
            raise AssertionError(f"Invalid DECam MD5: {r['fits_md5']}")
        if not r["fits_ccd"].strip():
            raise AssertionError("Missing DECam CCD identifier")
    if seen_expnums != expected_expnums:
        raise AssertionError(f"DECam expnum set mismatch: {seen_expnums}")

    # 4. Recompute arc length & residual RMS directly from CSV columns
    arc_days = mjds_utc[-1] - mjds_utc[0]
    arc_yr = arc_days / 365.25
    assert_close(arc_days, 1780.30282, 1e-3, "Arc length (days)")
    assert_close(arc_yr, 4.8742, 1e-4, "Arc length (years)")

    dra_list: list[float] = []
    ddec_list: list[float] = []
    sep_list: list[float] = []
    for r in rows:
        dra = float(r["dRA_as"])
        ddec = float(r["dDec_as"])
        sep = float(r["sep_as"])
        assert_close(math.hypot(dra, ddec), sep, 2e-4, f"sep_as row {r['obs_index']}")
        dra_list.append(dra)
        ddec_list.append(ddec)
        sep_list.append(sep)

    rms1d = math.sqrt(sum(x * x for x in dra_list + ddec_list) / (2 * len(rows)))
    rms2d = math.sqrt(sum(s * s for s in sep_list) / len(rows))
    max_err = max(sep_list)
    assert_close(rms1d, 0.0957, 2e-4, "Recomputed RMS_1D (arcsec)")
    assert_close(rms2d, 0.1354, 2e-4, "Recomputed RMS_2D (arcsec)")
    assert_close(max_err, 0.2654, 2e-4, "Recomputed max residual (arcsec)")

    # 5. Load summary.json and verify physical / statistical consistency
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if summary["packed_designation"] != "K25OY2W":
        raise AssertionError(f"Wrong packed designation: {summary['packed_designation']}")

    latest_row = rows[-1]
    assert_close(float(latest_row["mjd_utc"]), 61235.342005181, 1e-6, "Latest CSV MJD")
    cl = summary["coords_latest"]
    assert_close(cl["ra_deg"], float(latest_row["ra_deg"]), 1e-5, "summary latest RA")
    assert_close(cl["dec_deg"], float(latest_row["dec_deg"]), 1e-5, "summary latest Dec")
    assert_close(cl["epoch_mjd"], float(latest_row["mjd_utc"]), 1e-5, "summary latest MJD")

    orb = summary["orbit_4opp_barycentric"]
    a = orb["a_au"]
    e = orb["e"]
    inc = orb["inc_deg"]
    assert_close(a * (1.0 - e), orb["q_au"], 1e-3, "q = a(1-e)")
    assert_close(a * (1.0 + e), orb["Q_au"], 2e-3, "Q = a(1+e)")
    t_nep = A_NEPTUNE_AU / a + 2.0 * math.sqrt((a / A_NEPTUNE_AU) * (1.0 - e * e)) * math.cos(math.radians(inc))
    assert_close(t_nep, orb["T_Neptune"], 2e-4, "Tisserand parameter T_N")
    n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
    assert_close(n_calc, orb["n_deg_day"], 1e-7, "Mean motion n (deg/day)")
    p_calc = (360.0 / n_calc) / 365.25
    assert_close(p_calc, orb["P_yr"], 0.05, "Orbital period P (yr)")
    assert_close(orb["rms_1d_as"], rms1d, 2e-4, "summary RMS_1D vs CSV")
    assert_close(orb["rms_2d_as"], rms2d, 2e-4, "summary RMS_2D vs CSV")
    assert_close(orb["max_err_as"], max_err, 2e-4, "summary max residual vs CSV")

    # Verify H_V -> diameter range (p_V = 0.20 to 0.04)
    hv = summary["photometry_and_size"]["H_V_est_no_phase_corr"]
    d_min = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * hv))
    d_max = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * hv))
    d_rep = summary["photometry_and_size"]["diameter_km_pV_0.20_to_0.04"]
    assert_close(d_min, d_rep[0], 0.5, "Diameter min (p_V=0.20)")
    assert_close(d_max, d_rep[1], 0.5, "Diameter max (p_V=0.04)")

    # Verify Cold-Start LOOO, 0/40 null controls, PSF ratios, branch-shift Mahalanobis, 2014 CFHT quarantine
    looo = summary["looo_cold_start"]
    expected_looo = {"2021": 0.2093, "2024": 0.1370, "2025": 0.1094, "2026": 0.1322}
    for yr, val in expected_looo.items():
        assert_close(looo[yr]["median_blind_err_as"], val, 1e-4, f"Cold-start LOOO {yr}")

    dp = summary["decam_precoveries"]
    for key in ("2021_08_29_VR", "2024_08_10_r_i"):
        if dp[key]["equalized_null_trials"] != 40 or dp[key]["equalized_null_fp"] != 0:
            raise AssertionError(f"Equalized null control failed for {key}")
        for r_fwhm in dp[key]["fwhm_ratio_vs_stars"]:
            if not (0.90 <= r_fwhm <= 1.10):
                raise AssertionError(f"PSF FWHM ratio out of stellar band for {key}: {r_fwhm}")

    seed = summary["mpc_2025_seed_comparison"]
    assert_close(seed["branch_shift_2025_to_2026_mahalanobis_sigma"], 1.03, 0.02, "Branch-shift Mahalanobis")

    cfht = summary["quarantined_and_excluded"]["cfht_2014_06_27_star_wing"]
    assert_close(cfht["snr_at_pred"], 5.63, 0.02, "CFHT 2014 pred SNR")
    assert_close(cfht["snr_at_mirror_star_wing"], 4.98, 0.02, "CFHT 2014 mirror wing SNR")
    assert_close(cfht["snr_at_pred"] - cfht["snr_at_mirror_star_wing"], cfht["excess_above_star_wing_snr"], 0.02, "CFHT wing excess")
    if cfht["verdict"] != "WING_CONTAMINATED_QUARANTINE":
        raise AssertionError(f"Unexpected CFHT 2014 verdict: {cfht['verdict']}")

    # 6. Verify parity with findings/2025-ow342-4opp-recovery.md frontmatter
    md_text = FINDING_MD.read_text(encoding="utf-8")
    fm = parse_simple_frontmatter(md_text)
    packed_tokens = set(re.findall(r"\bK25O[A-Z0-9]{3}\b", md_text))
    if packed_tokens != {"K25OY2W"}:
        raise AssertionError(f"Expected only packed designation K25OY2W, found {packed_tokens}")

    assert_close(float(extract_yaml_scalar(fm, "ra_deg")), float(latest_row["ra_deg"]), 1e-5, "Frontmatter coords.ra_deg")
    assert_close(float(extract_yaml_scalar(fm, "dec_deg")), float(latest_row["dec_deg"]), 1e-5, "Frontmatter coords.dec_deg")
    assert_close(float(extract_yaml_scalar(fm, "epoch_mjd")), float(latest_row["mjd_utc"]), 1e-5, "Frontmatter coords.epoch_mjd")

    assert_close(float(extract_yaml_scalar(fm, "a")), orb["a_au"], 1e-4, "viewer_data.el.a")
    assert_close(float(extract_yaml_scalar(fm, "e")), orb["e"], 1e-5, "viewer_data.el.e")
    assert_close(float(extract_yaml_scalar(fm, "i")), orb["inc_deg"], 1e-4, "viewer_data.el.i")
    assert_close(float(extract_yaml_scalar(fm, "node")), orb["node_deg"], 1e-4, "viewer_data.el.node")
    assert_close(float(extract_yaml_scalar(fm, "peri")), orb["peri_deg"], 1e-4, "viewer_data.el.peri")
    assert_close(float(extract_yaml_scalar(fm, "M0")), orb["M_deg"], 1e-4, "viewer_data.el.M0")
    assert_close(float(extract_yaml_scalar(fm, "n")), orb["n_deg_day"], 1e-7, "viewer_data.el.n")
    assert_close(float(extract_yaml_scalar(fm, "epoch")), orb["epoch_tdb_jd"], 1e-4, "viewer_data.el.epoch")

    obs_jds = [float(x) for x in re.findall(r"(?m)^\s*-\s*(24\d{5}\.\d+)\s*$", fm)]
    if len(obs_jds) != 26:
        raise AssertionError(f"Expected 26 viewer_data.obs_jd entries, got {len(obs_jds)}")
    for idx, (jd_fm, mjd_csv) in enumerate(zip(obs_jds, mjds_utc), start=1):
        assert_close(jd_fm, mjd_csv + 2400000.5, 1e-5, f"viewer_data.obs_jd[{idx}] vs CSV")

    if extract_yaml_scalar(fm, "repo") != "null":
        raise AssertionError("reproduce.repo must be null")

    print("ALL CHECKS PASSED: 2025 OW342 (K25OY2W) 4-opposition recovery verified.")
    print(f"  Observations : {len(rows)} (2021 W84: 2, 2024 W84: 2, 2025 MPC X05: 19, 2026 Rubin X05: 3)")
    print(f"  Arc          : {arc_days:.2f} d ({arc_yr:.4f} yr), strictly chronological")
    print(f"  Latest coords: RA={cl['ra_deg']:.6f}, Dec={cl['dec_deg']:.6f}, MJD={cl['epoch_mjd']:.5f} (2026-07-14 Rubin X05)")
    print(f"  Residuals    : RMS_1D={rms1d:.4f}\", RMS_2D={rms2d:.4f}\", max={max_err:.4f}\"")
    print(f"  Orbit (bary) : a={a:.5f} AU, e={e:.5f}, q={orb['q_au']:.5f} AU, i={inc:.4f} deg, T_N={t_nep:.4f}")
    print(f"  LOOO blind   : 2021={looo['2021']['median_blind_err_as']:.4f}\", 2024={looo['2024']['median_blind_err_as']:.4f}\", 2025={looo['2025']['median_blind_err_as']:.4f}\", 2026={looo['2026']['median_blind_err_as']:.4f}\"")
    print(f"  Null controls: 0/40 (2021 W84) & 0/40 (2024 W84); CFHT 2014 star-wing quarantined (+5.63s vs +4.98s)")
    print(f"  WebP figure  : {len(webp_bytes)/1024:.1f} KB (< 145 KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
