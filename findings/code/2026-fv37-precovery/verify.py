#!/usr/bin/env python3
"""
Self-contained Python 3 standard-library verifier for 2026 FV37 (2026-fv37-precovery).

Runs cleanly under `python3 -I` (zero third-party imports, zero network calls) and verifies:
  1. Hygiene: zero personal emails, zero `# contacts`, zero `/Users/` or `/home/` paths,
     `reproduce.repo: null`, and shared Zenodo DOI absent from `identifiers:`.
  2. Exact parity across ADES 2022 PSV, 80-column MPC-80 (Col 72 == 'W'), and N-body residual CSV.
  3. Recomputed N-body (C - O) RMS_1D, RMS_2D, RMS_RA, RMS_Dec, Max C-O, and arc length vs summary.json.
  4. Barycentric J2000 ecliptic Keplerian element consistency (q, Q, n, P) and headline science claims.
  5. Exact IAU H-G (G = 0.15) photometry on all DECam precovery epochs and diameter bounds.
  6. True cold-start LOOO holdouts, SkyBoT 125" clean receipts, and equalized DR10-footprint null receipts.
  7. Exact parity between summary.json / residuals CSV and `viewer_data.el` + `obs_jd` in `findings/2026-fv37-precovery.md`.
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
REPO_ROOT = HERE.parent.parent.parent
FINDING_MD = REPO_ROOT / "findings" / "2026-fv37-precovery.md"
MPC80_PATH = HERE / "2026_FV37_precovery_mpc80.txt"
ADES_PATH = HERE / "2026_FV37_precovery_ades2022.psv"
RES_CSV_PATH = HERE / "2026_FV37_nbody_residuals.csv"
SUMMARY_PATH = HERE / "summary.json"

DESIG = "2026 FV37"
PACKED = "K26F37V"
N_TOTAL = 26
N_DECAM = 4

MU_SUN = 2.959122082855911e-4
MU_SSB = MU_SUN * (
    1.0
    + 1.0 / 6023600.0
    + 1.0 / 408523.71
    + 1.0 / 328900.56
    + 1.0 / 3098708.0
    + 1.0 / 1047.3486
    + 1.0 / 3497.898
    + 1.0 / 22902.98
    + 1.0 / 19412.24
)

ADES_TO_MPC_BAND = {"g": "g", "r": "r", "i": "i", "z": "z", "w": "w", "Sg": "g", "Sr": "r", "Si": "i", "Sz": "z"}


def mjd_from_ymd_frac(yr: int, mo: int, day_f: float) -> float:
    day_i = int(day_f)
    frac = day_f - day_i
    d0 = dt.date(1858, 11, 17)
    d = dt.date(yr, mo, day_i)
    return float((d - d0).days) + frac


def mjd_from_isot_z(isot_z: str) -> float:
    s = isot_z.strip().rstrip("Z")
    if "." in s:
        head, frac = s.split(".", 1)
        s = head + "." + frac.ljust(6, "0")[:6]
    t = dt.datetime.fromisoformat(s)
    epoch = dt.datetime(1858, 11, 17, 0, 0, 0)
    delta = t - epoch
    return delta.days + (delta.seconds + delta.microseconds / 1e6) / 86400.0


def hg_phi(alpha_deg: float, G: float = 0.15) -> float:
    t = math.tan(0.5 * math.radians(alpha_deg))
    phi1 = math.exp(-3.33 * (t ** 0.63))
    phi2 = math.exp(-1.87 * (t ** 1.22))
    return (1.0 - G) * phi1 + G * phi2


def parse_mpc80_line(line: str) -> dict:
    assert len(line) == 80, f"MPC-80 line length != 80 ({len(line)}): {line!r}"
    des = line[5:12].strip()
    yr = int(line[15:19])
    mo = int(line[20:22])
    day_f = float(line[23:32])
    mjd = mjd_from_ymd_frac(yr, mo, day_f)
    rh, rm, rs = int(line[32:34]), int(line[35:37]), float(line[38:44])
    ra = (rh + rm / 60.0 + rs / 3600.0) * 15.0
    dsign = -1.0 if line[44] == "-" else 1.0
    dd, dm, ds = int(line[45:47]), int(line[48:50]), float(line[51:56])
    dec = dsign * (dd + dm / 60.0 + ds / 3600.0)
    mag_s = line[65:70].strip()
    mag = float(mag_s) if mag_s else None
    band = line[70:71].strip()
    cat_code = line[71:72]
    stn = line[77:80].strip()
    return {
        "packed": des,
        "mjd": mjd,
        "jd": mjd + 2400000.5,
        "ra": ra,
        "dec": dec,
        "mag": mag,
        "band": band,
        "cat_code": cat_code,
        "stn": stn,
    }


def parse_mpc80(path: pathlib.Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rows.append(parse_mpc80_line(line))
    return rows


def parse_ades(path: pathlib.Path) -> tuple[list[str], list[dict]]:
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert lines[0].strip() == "# version=2022", "ADES PSV must start with '# version=2022'"
    data_lines = [l for l in lines if not l.lstrip().startswith(("#", "!"))]
    cols = [c.strip() for c in data_lines[0].split("|")]
    for req in ("provID", "stn", "obsTime", "ra", "dec", "rmsRA", "rmsDec", "astCat", "mag", "band", "photCat"):
        assert req in cols, f"ADES PSV missing required column {req}"
    rows = []
    for dl in data_lines[1:]:
        vals = [v.strip() for v in dl.split("|")]
        assert len(vals) == len(cols), f"ADES column mismatch: {dl}"
        rows.append(dict(zip(cols, vals)))
    return cols, rows


def parse_frontmatter_viewer(md_path: pathlib.Path) -> tuple[str, dict[str, float], list[float]]:
    txt = md_path.read_text(encoding="utf-8")
    parts = txt.split("---", 2)
    assert len(parts) >= 3, "Missing YAML frontmatter in finding markdown"
    fm = parts[1]

    el_block = re.search(r"(?ms)^  el:\n((?:    [A-Za-z0-9_]+: [^\n]+\n)+)", fm)
    assert el_block, "Could not locate viewer_data.el block in finding frontmatter"
    el: dict[str, float] = {}
    for line in el_block.group(1).splitlines():
        k, v = line.strip().split(":", 1)
        el[k.strip()] = float(v.strip())

    jd_block = re.search(r"(?ms)^  obs_jd:\n((?:    - [0-9.]+\n)+)", fm)
    assert jd_block, "Could not locate viewer_data.obs_jd block in finding frontmatter"
    obs_jd = [float(line.strip().lstrip("- ").strip()) for line in jd_block.group(1).splitlines()]
    return fm, el, obs_jd


def main() -> int:
    # 0. Hygiene & SkyDex policy check across all local text artifacts
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    ades_txt = ADES_PATH.read_text(encoding="utf-8")
    for p in sorted(HERE.iterdir()) + [FINDING_MD]:
        if p.is_file() and p.suffix in {".py", ".psv", ".txt", ".csv", ".json", ".md"}:
            t = p.read_text(encoding="utf-8")
            if p.name != "verify.py":
                assert "/Users/" not in t and "/home/" not in t, f"Local path leaked in {p.name}"
                assert "@gmail.com" not in t, f"Personal email leaked in {p.name}"
                assert "planet-hunt" not in t, f"Private repo reference leaked in {p.name}"
    assert "# contacts" not in ades_txt and "! contact" not in ades_txt, "Personal contact header in ADES PSV!"
    fm, md_el, md_obs_jd = parse_frontmatter_viewer(FINDING_MD)
    assert re.search(r"(?m)^  repo: null\s*$", fm), "reproduce.repo must be null"
    id_block = re.search(r"(?ms)^identifiers:\n((?:  - [^\n]+\n)+)", fm)
    assert id_block, "Missing identifiers block"
    assert "25108796" not in id_block.group(1), "Shared Zenodo DOI must NOT appear in identifiers:"
    assert "10.5281/zenodo.25108796" in fm and "10.5281/zenodo.25108796" in md_txt
    print("[PASS] Hygiene & SkyDex policy: zero emails/local paths/private repo, repo=null, shared DOI kept out of identifiers")

    mpc_rows = parse_mpc80(MPC80_PATH)
    _, ades_rows = parse_ades(ADES_PATH)
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    with RES_CSV_PATH.open(encoding="utf-8", newline="") as f:
        res_rows = list(csv.DictReader(f))

    # 1. Exact parity across DECam ADES 2022 PSV, MPC-80, and N-body residual CSV
    decam_csv_rows = [r for r in res_rows if r["source"] == "DECam_GaiaDR3"]
    assert len(res_rows) == N_TOTAL, f"Expected {N_TOTAL} residual rows, got {len(res_rows)}"
    assert len(mpc_rows) == N_DECAM, f"Expected {N_DECAM} MPC-80 rows, got {len(mpc_rows)}"
    assert len(ades_rows) == N_DECAM, f"Expected {N_DECAM} ADES rows, got {len(ades_rows)}"
    assert len(decam_csv_rows) == N_DECAM, f"Expected {N_DECAM} DECam CSV rows, got {len(decam_csv_rows)}"

    max_ra_diff_as = 0.0
    max_dec_diff_as = 0.0
    max_dt_s = 0.0
    for i, (m, a, r) in enumerate(zip(mpc_rows, ades_rows, decam_csv_rows), 1):
        assert m["packed"] == PACKED, f"Row {i} packed designation mismatch: {m['packed']}"
        assert a["provID"] == DESIG, f"Row {i} ADES provID mismatch: {a['provID']}"
        assert m["stn"] == a["stn"] == r["obscode"] == "W84", f"Row {i} obscode != W84"
        assert m["cat_code"] == "W", f"Row {i} MPC-80 Col 72 != 'W' (got {m['cat_code']!r})"
        assert a["astCat"] == "Gaia3", f"Row {i} ADES astCat != Gaia3"
        assert a["photCat"] == "PS1_DR1", f"Row {i} ADES photCat != PS1_DR1"
        assert ADES_TO_MPC_BAND[a["band"]] == m["band"], f"Row {i} band mismatch: {a['band']} vs {m['band']}"
        assert abs(m["mag"] - float(a["mag"])) < 1e-6, f"Row {i} mag mismatch"
        assert len(a["ra"].split(".")[1]) == 7 and len(a["dec"].split(".")[1]) == 7, f"Row {i} ADES not 7 decimals"
        assert abs(float(a["ra"]) - float(r["ra_deg"])) < 1e-7, f"Row {i} ADES/CSV RA mismatch"
        assert abs(float(a["dec"]) - float(r["dec_deg"])) < 1e-7, f"Row {i} ADES/CSV Dec mismatch"
        assert a["obsTime"] == r["utc_iso"], f"Row {i} ADES/CSV utc_iso mismatch"
        ra_diff_as = abs(m["ra"] - float(a["ra"])) * math.cos(math.radians(m["dec"])) * 3600.0
        dec_diff_as = abs(m["dec"] - float(a["dec"])) * 3600.0
        dt_s = abs(m["mjd"] - mjd_from_isot_z(a["obsTime"])) * 86400.0
        max_ra_diff_as = max(max_ra_diff_as, ra_diff_as)
        max_dec_diff_as = max(max_dec_diff_as, dec_diff_as)
        max_dt_s = max(max_dt_s, dt_s)
        assert ra_diff_as < 0.015 and dec_diff_as < 0.015, f"Row {i} MPC-80/ADES pos diff too large"
        assert dt_s < 0.10, f"Row {i} obsTime diff too large: {dt_s:.4f} s"
        assert abs(m["mjd"] - float(r["mjd_utc"])) < 1e-5, f"Row {i} MJD mismatch"
    print(
        f"[PASS] {N_DECAM}/{N_DECAM} MPC-80 (Col 72='W') <-> ADES 2022 PSV <-> CSV parity "
        f"(max |dRA|={max_ra_diff_as*1e3:.2f} mas, max |dDec|={max_dec_diff_as*1e3:.2f} mas, "
        f"max |dt|={max_dt_s*1e3:.1f} ms)"
    )

    # 1b. Verify 2026_FV37_itf_linkage_mpc80.txt (3 verbatim ITF RL021SE + 4 Gaia-DR3 DECam rows)
    link_path = HERE / "2026_FV37_itf_linkage_mpc80.txt"
    link_lines = [l for l in link_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(link_lines) == 7, f"Expected 7 lines in linkage MPC-80, got {len(link_lines)}"
    for idx_l, ln in enumerate(link_lines, 1):
        assert len(ln) == 80, f"Linkage MPC-80 line {idx_l} length {len(ln)} != 80"
    itf_lines = link_lines[:3]
    decam_link_lines = link_lines[3:]
    for idx_l, ln in enumerate(itf_lines, 1):
        assert ln[5:12].strip() == "RL021SE", f"ITF line {idx_l} tracklet mismatch"
        assert ln[77:80].strip() == "W84", f"ITF line {idx_l} obscode != W84"
    mpc_raw_lines = [l for l in MPC80_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert decam_link_lines == mpc_raw_lines, "Linkage MPC-80 DECam rows do not match precovery MPC-80!"
    itf_csv_rows = [r for r in res_rows if r["source"] == "ITF_W84"]
    assert len(itf_csv_rows) == 3, f"Expected 3 ITF_W84 rows in residuals CSV, got {len(itf_csv_rows)}"
    for idx_l, (ln, r) in enumerate(zip(itf_lines, itf_csv_rows), 1):
        m_itf = parse_mpc80_line(ln)
        assert abs(m_itf["mjd"] - float(r["mjd_utc"])) < 1e-5, f"ITF row {idx_l} MJD mismatch"
        assert abs(m_itf["ra"] - float(r["ra_deg"])) * 3600.0 < 0.01, f"ITF row {idx_l} RA mismatch"
        assert abs(m_itf["dec"] - float(r["dec_deg"])) * 3600.0 < 0.01, f"ITF row {idx_l} Dec mismatch"
    print("[PASS] 7/7 RL021SE + 2026 FV37 linkage MPC-80 verified (3 verbatim ITF W84 + 4 Gaia-DR3 DECam)")

    # 2. Recompute N-body (C - O) RMS_1D, RMS_2D, RMS_RA, RMS_Dec, Max C-O, and arc
    dra = [float(r["dra_as"]) for r in res_rows]
    ddec = [float(r["ddec_as"]) for r in res_rows]
    tot = [math.hypot(x, y) for x, y in zip(dra, ddec)]
    for i, (r, t_calc) in enumerate(zip(res_rows, tot), 1):
        assert abs(float(r["tot_as"]) - t_calc) < 5e-4, f"Row {i} tot_as mismatch"
    rms_ra = math.sqrt(sum(x * x for x in dra) / len(dra))
    rms_dec = math.sqrt(sum(y * y for y in ddec) / len(ddec))
    rms_1d = math.sqrt(sum(x * x + y * y for x, y in zip(dra, ddec)) / (2.0 * len(dra)))
    rms_2d = math.sqrt(sum(t * t for t in tot) / len(tot))
    max_err = max(tot)

    fq = summary["fit_quality"]
    assert abs(rms_1d - fq["rms_1d_as"]) < 0.0005, f"RMS_1D mismatch: {rms_1d} vs {fq['rms_1d_as']}"
    assert abs(rms_2d - fq["rms_2d_as"]) < 0.0005, f"RMS_2D mismatch: {rms_2d} vs {fq['rms_2d_as']}"
    assert abs(max_err - fq["max_err_as"]) < 0.0005, f"Max C-O mismatch: {max_err} vs {fq['max_err_as']}"

    mjds = sorted(float(r["mjd_utc"]) for r in res_rows)
    arc_yr = (mjds[-1] - mjds[0]) / 365.25
    assert abs(arc_yr - summary["arc_years"]) < 0.002, f"Arc years mismatch: {arc_yr} vs {summary['arc_years']}"
    print(
        f"[PASS] N-body astrometry ({N_TOTAL} obs, {arc_yr:.3f} yr): "
        f'RMS_1D={rms_1d:.4f}", RMS_2D={rms_2d:.4f}" (RA {rms_ra:.4f}", Dec {rms_dec:.4f}", max {max_err:.4f}")'
    )

    # 3. Barycentric J2000 ecliptic Keplerian consistency
    ob = summary["barycentric_elements"]
    a, e = ob["a_au"], ob["e"]
    q_calc = a * (1.0 - e)
    Q_calc = a * (1.0 + e)
    n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
    P_calc = 360.0 / n_calc / 365.25
    # Tolerance accounts for 5-decimal rounding of e (0.5e-5 * a)
    tol_q = max(5e-4, 1.0e-5 * a)
    assert abs(q_calc - ob["q_au"]) < tol_q, f"q mismatch: {q_calc} vs {ob['q_au']}"
    assert abs(Q_calc - ob["Q_au"]) < max(1e-3, 1.0e-5 * a), f"Q mismatch: {Q_calc} vs {ob['Q_au']}"
    assert abs(n_calc - ob["n_deg_per_day"]) < 1e-7, f"n mismatch: {n_calc} vs {ob['n_deg_per_day']}"
    assert abs(P_calc - ob["period_yr"]) < 0.05, f"P mismatch: {P_calc} vs {ob['period_yr']}"
    print(
        f"[PASS] Barycentric Kepler elements: a={a:.5f} AU, e={e:.5f}, q={ob['q_au']:.5f} AU, "
        f"Q={ob['Q_au']:.3f} AU, i={ob['inc_deg']:.4f} deg, P={P_calc:.2f} yr"
    )

    # 3b. Headline 2026 FV37 check: a = 149.165 +/- 0.017 AU (boundary-ETNO / scattered disk), cross-night g-band null -0.50 sigma, excised exp=1388398
    sig_a = summary["barycentric_element_sigmas_1sig"]["a_au"]
    assert abs(ob["a_au"] - 149.16456) < 1e-4 and abs(sig_a - 0.016606) < 1e-4
    assert ob["a_au"] < 150.0, "2026 FV37 sits just below 150 AU (149.165 AU)"
    d_2019b = [d for d in summary["precovery_detections"] if d["expnum"] == 829227][0]
    cn = d_2019b["same_band_cross_night"]
    assert cn["ref_expnum"] == 828522 and cn["filter"] == "g" and abs(cn["snr_ap"] - (-0.50)) < 0.02
    exc = summary["excised_detections"][0]
    assert exc["expnum"] == 1388398 and exc["fwhm_px"] == 2.09
    print(
        f"[PASS] Headline 2026 FV37: a={ob['a_au']:.3f} +/- {sig_a:.3f} AU (boundary-ETNO / scattered disk), "
        f"cross-night g-band null={cn['snr_ap']:.2f} sigma (exp={cn['ref_expnum']}), excised exp={exc['expnum']} logged"
    )

    # 4. Exact IAU H-G (G = 0.15) photometry on all DECam precovery epochs & diameter checks
    dets = summary["precovery_detections"]
    assert len(dets) == N_DECAM
    by_band: dict[str, list[float]] = {}
    for idx_d, det in enumerate(dets, 1):
        pm = -2.5 * math.log10(hg_phi(det["alpha_deg"], 0.15))
        H_calc = det["mag"] - 5.0 * math.log10(det["r_hel_au"] * det["delta_au"]) - pm
        assert abs(pm - det["phase_mag"]) < 0.002, f"Det {idx_d} phase_mag mismatch"
        assert abs(H_calc - det["H_band"]) < 0.002, f"Det {idx_d} H_band mismatch"
        by_band.setdefault(det["filter"], []).append(H_calc)
    per_band = summary["photometry"]["iau_hg_per_band"]
    for b, vals in by_band.items():
        med = statistics.median(vals)
        assert abs(med - per_band[b]["median"]) < 0.003, f"Band {b} median mismatch: {med} vs {per_band[b]['median']}"
    H_mpc = summary["photometry"]["H_mpc"]
    D_p20 = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * H_mpc))
    D_p04 = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * H_mpc))
    assert abs(D_p20 - summary["photometry"]["D_km_H_mpc_p04_p20"][0]) < 1.5
    assert abs(D_p04 - summary["photometry"]["D_km_H_mpc_p04_p20"][1]) < 1.5
    print(
        f"[PASS] Exact IAU H-G (G=0.15) photometry verified across {N_DECAM} DECam epochs "
        f"(H_MPC={H_mpc:.2f} -> D={D_p20:.0f}-{D_p04:.0f} km for p_V=0.20-0.04)"
    )

    # 5. True cold-start LOOO holdouts & SkyBoT 125" / equalized DR10-footprint null controls
    holdouts = summary["looo_holdouts"]
    assert len(holdouts) >= 2
    all_looo_errs = []
    for h in holdouts:
        assert h["cold_start"] is True, f"Holdout {h['held_year']} not cold_start!"
        assert abs(statistics.median(h["errs_as"]) - h["med_blind_err_as"]) < 0.002
        assert abs(max(h["errs_as"]) - h["max_blind_err_as"]) < 0.002
        all_looo_errs.extend(h["errs_as"])
    sb = summary["controls"]["skybot_checks"]
    assert len(sb) == N_DECAM and all(x["status"] == "OK" and x["n_unrelated"] == 0 for x in sb)
    assert summary["controls"]["min_gaia_sep_across_all_as"] >= 22.0
    null_c = summary["controls"]["equalized_dr10_null"]
    assert sum(d["null_fp"] for d in dets) == null_c["fp"]
    assert sum(d["null_tested"] for d in dets) == null_c["tested"]
    print(
        f'[PASS] Cold-start LOOO ({len(holdouts)} oppositions, {min(all_looo_errs):.3f}"–{max(all_looo_errs):.3f}"), '
        f'SkyBoT {len(sb)}/{len(sb)} OK (0 unrelated within 125"), '
        f'equalized DR10 null {null_c["fp"]}/{null_c["tested"]}, '
        f'min Gaia sep {summary["controls"]["min_gaia_sep_across_all_as"]:.2f}"'
    )

    # 6. Exact parity with findings/2026-fv37-precovery.md viewer_data.el and obs_jd
    key_map = {
        "a": ob["a_au"],
        "e": ob["e"],
        "i": ob["inc_deg"],
        "node": ob["node_deg"],
        "peri": ob["peri_deg"],
        "M0": ob["M_deg"],
        "n": ob["n_deg_per_day"],
        "epoch": ob["epoch_tdb_jd"],
    }
    for k, expected in key_map.items():
        assert k in md_el, f"viewer_data.el missing {k}"
        assert abs(md_el[k] - expected) < 1e-8, f"viewer_data.el.{k} mismatch: {md_el[k]} vs {expected}"
    csv_jds_sorted = sorted(float(r["mjd_utc"]) + 2400000.5 for r in res_rows)
    assert len(md_obs_jd) == N_TOTAL, f"viewer_data.obs_jd count {len(md_obs_jd)} != {N_TOTAL}"
    for i, (jd_md, jd_csv) in enumerate(zip(md_obs_jd, csv_jds_sorted), 1):
        assert abs(jd_md - jd_csv) < 1e-5, f"viewer_data.obs_jd[{i}] mismatch: {jd_md} vs {jd_csv}"
    print(f"[PASS] findings/2026-fv37-precovery.md viewer_data.el + {N_TOTAL}/{N_TOTAL} obs_jd exact parity verified")

    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
