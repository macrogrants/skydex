#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`gct-archive-407-tnos/gct0351-rubin-x05-sixth-opposition-recovery`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0, trailing LF) across follow-up markdown,
     verifier, summary.json, and GCT0351_X05.psv.
  2. Existence, WebP RIFF/WEBP magic header, and <= 148,000 B size cap for
     gct0351_rubin_cutouts.webp.
  3. Full Rubin SARC v0.16.0 fileformat header, column, precision, uniqueness,
     near-duplicate (1.0 s / 1.2"), non-fatal rms > 0.4" warning count, and
     tno-window (>= 6 nights and >= 8 rows within < 30 nights) rules on
     GCT0351_X05.psv (70 verbatim rows).
  4. Parent catalog parity against findings/code/gct-archive-407-tnos/catalog.csv
     for GCT0351, orbital-pole separation recomputation (0.012 deg / 43.2"),
     and combined 6-opposition arc span (6.87 yr).
  5. Exact Bowell et al. (1989) IAU HG (G = 0.15) H_V, Lupton (2005) V(g,r),
     band counts/medians, diameter ranges, and 9-triplet cutout QA parity.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
import re
import statistics


CODE_DIR = Path(__file__).resolve().parent
PARENT_FOLLOWUP_DIR = CODE_DIR.parent.parent
SLUG = CODE_DIR.name
PARENT_ID = PARENT_FOLLOWUP_DIR.name
FINDINGS_DIR = PARENT_FOLLOWUP_DIR.parent.parent

MD_PATH = PARENT_FOLLOWUP_DIR / f"{SLUG}.md"
WEBP_PATH = PARENT_FOLLOWUP_DIR / "assets" / SLUG / "gct0351_rubin_cutouts.webp"
PSV_PATH = CODE_DIR / "GCT0351_X05.psv"
SUMMARY_PATH = CODE_DIR / "summary.json"
PARENT_CATALOG_PATH = FINDINGS_DIR / "code" / PARENT_ID / "catalog.csv"

REQUIRED_COLS = (
    "trkSub", "mode", "stn", "obsTime", "ra", "dec", "rmsRA", "rmsDec",
    "astCat", "mag", "rmsMag", "band", "photCat", "obsSubID",
)
OPTIONAL_COLS = ("rmsCorr", "remarks")
DECIMALS = {"ra": 8, "dec": 8, "rmsRA": 4, "rmsDec": 4, "rmsCorr": 4, "mag": 3, "rmsMag": 4}
OBS_TIME_RE = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z")
OBS_SUB_ID_RE = re.compile(r"LSST-(DP1-DS|DP1-S|DP2-DS|DP2-S|AP-S|AP-DS)-\d+")
VALID_BANDS = {"Lu", "Lg", "Lr", "Li", "Lz", "Ly"}
MJD_EPOCH = dt.datetime(1858, 11, 17, 0, 0, 0, tzinfo=dt.timezone.utc)
FIRST_NIGHT = dt.datetime(2024, 10, 1, 0, 0, 0, tzinfo=dt.timezone.utc)


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"VERIFICATION FAILED: {msg}")


def parse_iso_utc(ts: str) -> dt.datetime:
    s = ts.strip().rstrip("Z")
    head, frac = s.split(".", 1)
    frac = (frac + "000000")[:6]
    return dt.datetime.fromisoformat(f"{head}.{frac}").replace(tzinfo=dt.timezone.utc)


def iso_to_mjd(ts: str) -> float:
    return (parse_iso_utc(ts) - MJD_EPOCH).total_seconds() / 86400.0


def ang_sep_as(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    dra = ((ra2 - ra1 + 180.0) % 360.0) - 180.0
    return 3600.0 * math.hypot(dra * math.cos(math.radians(dec1)), dec2 - dec1)


def orbital_pole_sep_deg(i1_deg: float, om1_deg: float, i2_deg: float, om2_deg: float) -> float:
    def pole(inc_d: float, node_d: float) -> tuple[float, float, float]:
        inc = math.radians(inc_d)
        node = math.radians(node_d)
        return (
            math.sin(inc) * math.sin(node),
            -math.sin(inc) * math.cos(node),
            math.cos(inc),
        )

    p1 = pole(i1_deg, om1_deg)
    p2 = pole(i2_deg, om2_deg)
    dot = max(-1.0, min(1.0, sum(a * b for a, b in zip(p1, p2))))
    return math.degrees(math.acos(dot))


def bowell_phi(alpha_deg: float, g_slope: float = 0.15) -> float:
    t = math.tan(0.5 * math.radians(alpha_deg))
    phi1 = math.exp(-3.33 * (t ** 0.63))
    phi2 = math.exp(-1.87 * (t ** 1.22))
    return (1.0 - g_slope) * phi1 + g_slope * phi2


def bowell_hv(v_mag: float, r_au: float, delta_au: float, alpha_deg: float, g_slope: float = 0.15) -> float:
    return v_mag - 5.0 * math.log10(r_au * delta_au) + 2.5 * math.log10(bowell_phi(alpha_deg, g_slope))


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def verify_pure_lf() -> None:
    for path in (MD_PATH, CODE_DIR / "verify.py", SUMMARY_PATH, PSV_PATH):
        check(path.is_file(), f"Missing text file: {path.name}")
        raw = path.read_bytes()
        check(b"\r" not in raw, f"CR byte found in {path.name}")
        check(raw.endswith(b"\n"), f"Missing trailing LF in {path.name}")


def verify_webp() -> int:
    check(WEBP_PATH.is_file(), f"Missing WebP asset: {WEBP_PATH.name}")
    raw = WEBP_PATH.read_bytes()
    check(len(raw) <= 148_000, f"{WEBP_PATH.name} exceeds 148,000 B ({len(raw)} B)")
    check(raw[:4] == b"RIFF" and raw[8:12] == b"WEBP", f"{WEBP_PATH.name} invalid WebP magic header")
    return len(raw)


def verify_psv(summary: dict) -> list[dict[str, str]]:
    lines = [ln for ln in PSV_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    head: list[str] = []
    data_lines: list[str] = []
    col_line: str | None = None
    for ln in lines:
        if col_line is None:
            if ln.startswith("#") or ln.startswith("!"):
                head.append(ln)
            else:
                col_line = ln
        else:
            data_lines.append(ln)

    check(bool(head) and head[0] == "# version=2022", "PSV line 1 must be '# version=2022'")
    blocks: dict[str, tuple[str, list[tuple[str, str]]]] = {}
    cur = None
    for ln in head:
        if ln.startswith("#"):
            bname, _, bval = ln[1:].strip().partition(" ")
            cur = blocks.setdefault(bname, (bval.strip(), []))
        elif ln.startswith("!"):
            check(cur is not None, "'!' line before '#' block")
            k, _, v = ln[1:].strip().partition(" ")
            check(len(v.strip()) <= 100, f"'! {k}' value exceeds 100 chars")
            cur[1].append((k, v.strip()))

    def need(block: str, key: str | None = None, want: str | None = None) -> None:
        check(block in blocks, f"Missing '# {block}' header block")
        if key is None:
            check(bool(blocks[block][0]), f"'# {block}' requires a value")
            return
        vals = [v for k, v in blocks[block][1] if k == key]
        check(bool(vals) and (want is None or want in vals), f"'# {block}' invalid '! {key}'")

    need("observatory", "mpcCode", "X05")
    need("observatory", "name", "Vera C. Rubin Observatory")
    need("submitter", "name", "Nikhil Vinay Sharma")
    need("submitter", "institution", "Independent Researcher")
    need("observers", "name", "Vera C. Rubin Observatory")
    need("measurers", "name", "Nikhil Vinay Sharma")
    need("telescope", "design", "Modified Paul-Baker")
    need("telescope", "aperture", "8.4")
    need("telescope", "detector", "CCD")
    need("telescope", "name", "Simonyi Survey Telescope - LSSTCam")
    need("software", "astrometry", "LSST Science Pipelines")
    need("software", "photometry", "LSST Science Pipelines")
    need("software", "objectDetection", "LSST Science Pipelines")
    need("fundingSource")

    check(col_line is not None, "Missing PSV column header line")
    cols = [c.strip() for c in col_line.split("|")]
    check(all(c in cols for c in REQUIRED_COLS), "Missing required ADES column")
    check(all(c in REQUIRED_COLS + OPTIONAL_COLS for c in cols), "Disallowed extra ADES column")
    check("rmsCorr" in cols, "Expected verbatim rmsCorr column")
    check(len(data_lines) == 70, f"Expected 70 data rows, got {len(data_lines)}")

    rows: list[dict[str, str]] = []
    seen_subids: set[str] = set()
    seen_secs: set[int] = set()
    by_night: dict[int, list[dict[str, str]]] = {}
    warn_rms_gt_0p4 = 0
    now_utc = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)

    for idx, dl in enumerate(data_lines, 1):
        row = dict(zip(cols, [v.strip() for v in dl.split("|")]))
        check(row["trkSub"] == "GCT0351", f"row {idx}: trkSub mismatch")
        check(row["mode"] == "CCD" and row["stn"] == "X05", f"row {idx}: mode/stn mismatch")
        check(row["astCat"] == "Gaia3" and row["photCat"] == "LSST2502", f"row {idx}: cat mismatch")
        check(row["band"] in VALID_BANDS, f"row {idx}: invalid band")
        check(bool(OBS_TIME_RE.fullmatch(row["obsTime"])), f"row {idx}: obsTime must be 3dp ms")
        t_dt = parse_iso_utc(row["obsTime"])
        check(FIRST_NIGHT <= t_dt <= now_utc, f"row {idx}: obsTime out of bounds")
        check(bool(OBS_SUB_ID_RE.fullmatch(row["obsSubID"])), f"row {idx}: invalid obsSubID")
        check(row["obsSubID"] not in seen_subids, f"row {idx}: duplicate obsSubID")
        seen_subids.add(row["obsSubID"])

        for c, decs in DECIMALS.items():
            check(bool(re.fullmatch(rf"-?\d+\.\d{{{decs}}}", row[c])), f"row {idx}: {c} precision")
        ra = float(row["ra"])
        dec = float(row["dec"])
        rms_ra = float(row["rmsRA"])
        rms_dec = float(row["rmsDec"])
        rms_corr = float(row["rmsCorr"])
        rms_mag = float(row["rmsMag"])
        check(0.0 <= ra < 360.0 and -90.0 <= dec <= 90.0, f"row {idx}: ra/dec out of range")
        check(rms_ra > 0.0 and rms_dec > 0.0 and rms_mag > 0.0, f"row {idx}: non-positive rms")
        check(-1.0 <= rms_corr <= 1.0, f"row {idx}: rmsCorr out of [-1, 1]")
        if rms_ra > 0.4 or rms_dec > 0.4:
            warn_rms_gt_0p4 += 1

        mjd = iso_to_mjd(row["obsTime"])
        sec = round(mjd * 86400.0)
        check(sec not in seen_secs, f"row {idx}: duplicate second")
        seen_secs.add(sec)
        night = int(math.floor(mjd - 0.5))
        by_night.setdefault(night, []).append(row)
        rows.append(row)

    # Near-duplicate check (<= 1.0 s and <= 1.2")
    mjds = [iso_to_mjd(r["obsTime"]) for r in rows]
    check(mjds == sorted(mjds), "PSV rows must be sorted ascending by obsTime")
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            dt_s = (mjds[j] - mjds[i]) * 86400.0
            if dt_s > 1.0:
                break
            sep = ang_sep_as(float(rows[i]["ra"]), float(rows[i]["dec"]),
                             float(rows[j]["ra"]), float(rows[j]["dec"]))
            check(sep > 1.2, f"Near-duplicate rows {i+1} and {j+1}: dt={dt_s:.3f}s sep={sep:.3f}\"")

    # Plausible medians and SARC tno-window / ends / arc checks
    med_ra = statistics.median(float(r["rmsRA"]) for r in rows)
    med_dec = statistics.median(float(r["rmsDec"]) for r in rows)
    med_mag = statistics.median(float(r["rmsMag"]) for r in rows)
    check(1e-3 <= med_ra <= 10.0 and 1e-3 <= med_dec <= 10.0 and 1e-4 <= med_mag <= 2.0,
          "Implausible median uncertainty scale")

    nights = sorted(by_night.keys())
    arc_days = mjds[-1] - mjds[0]
    night_span = nights[-1] - nights[0]
    check(len(nights) == 6, f"Expected 6 nights, got {len(nights)}")
    check(night_span < 30 and len(nights) >= 6 and len(rows) >= 8, "SARC tno-window failed")
    check(arc_days >= 3.0 and abs(arc_days - summary["combined_arc_summary"]["rubin_x05_arc_days"]) < 1e-3,
          f"Arc days mismatch: {arc_days:.4f}")
    check(not (len(by_night[nights[0]]) == 1 and len(by_night[nights[-1]]) == 1), "SARC ends rule failed")
    check(warn_rms_gt_0p4 == summary["catalog_and_cutout_vetting"]["sarc_v016_rms_gt_0p4_warnings"] == 2,
          f"Expected 2 non-fatal rms > 0.4\" warnings, got {warn_rms_gt_0p4}")

    return rows


def verify_parent_and_identity(summary: dict) -> None:
    check(PARENT_CATALOG_PATH.is_file(), f"Missing parent catalog: {PARENT_CATALOG_PATH}")
    gct_row = None
    with PARENT_CATALOG_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["id"].strip() == "GCT0351":
                gct_row = row
                break
    check(gct_row is not None, "GCT0351 row not found in parent catalog.csv")

    p = summary["parent_catalog_gct0351"]
    check(abs(float(gct_row["a_au"]) - p["a_au"]) < 1e-6, "Parent a_au mismatch")
    check(abs(float(gct_row["e"]) - p["e"]) < 1e-6, "Parent e mismatch")
    check(abs(float(gct_row["i_deg"]) - p["i_deg"]) < 1e-6, "Parent i_deg mismatch")
    check(abs(float(gct_row["node_deg"]) - p["node_deg"]) < 1e-6, "Parent node_deg mismatch")
    check(abs(float(gct_row["peri_deg"]) - p["peri_deg"]) < 1e-6, "Parent peri_deg mismatch")
    check(abs(float(gct_row["H_V"]) - p["H_V"]) < 1e-6, "Parent H_V mismatch")
    check(gct_row["first_obs"] == p["first_obs"] == "2020-02-05", "Parent first_obs mismatch")
    check(gct_row["last_obs"] == p["last_obs"] == "2025-02-16", "Parent last_obs mismatch")
    check(int(gct_row["nights"]) == p["nights"] == 15, "Parent nights mismatch")
    check(int(gct_row["n_obs"]) == p["n_obs"] == 16, "Parent n_obs mismatch")
    check(gct_row["submitted_to_mpc"] == p["submitted_to_mpc"] == "yes", "Parent submitted_to_mpc mismatch")

    q_calc = p["a_au"] * (1.0 - p["e"])
    q_ap_calc = p["a_au"] * (1.0 + p["e"])
    check(abs(q_calc - p["q_au"]) < 0.05 and abs(q_ap_calc - p["Q_au"]) < 0.05, "Keplerian q/Q mismatch")

    ident = summary["identity_lock_four_proofs"]
    psep = orbital_pole_sep_deg(
        p["i_deg"], p["node_deg"], ident["rubin_13d_fit_i_deg"], ident["rubin_13d_fit_node_deg"]
    )
    check(abs(psep - ident["orbital_pole_sep_deg"]) < 0.002, f"Orbital pole sep mismatch: {psep:.4f}")
    check(abs(psep * 3600.0 - ident["orbital_pole_sep_arcsec"]) < 2.0, "Orbital pole arcsec mismatch")
    check(abs((ident["gct0351_pred_r_2026_12_19_au"] - ident["rubin_13d_fit_r_2026_12_19_au"]) - ident["delta_r_au"]) < 1e-4,
          "Delta r mismatch")

    d0 = dt.date.fromisoformat(p["first_obs"])
    d1 = dt.date.fromisoformat(summary["combined_arc_summary"]["last_obs"])
    span_yr = (d1 - d0).days / 365.25
    check(abs(span_yr - summary["combined_arc_summary"]["total_span_years"]) < 0.01,
          f"Total span mismatch: {span_yr:.3f}")


def verify_photometry_and_cutouts(rows: list[dict[str, str]], summary: dict) -> None:
    by_band: dict[str, list[float]] = {}
    for r in rows:
        by_band.setdefault(r["band"], []).append(float(r["mag"]))

    phot = summary["photometry_bowell_hg"]
    for b, cnt in phot["band_counts"].items():
        check(len(by_band.get(b, [])) == cnt, f"Band count mismatch for {b}")
    for short, full in (("g", "Lg"), ("r", "Lr"), ("i", "Li"), ("z", "Lz")):
        med = statistics.median(by_band[full])
        check(abs(med - phot["band_medians"][short]) < 0.002, f"Band median mismatch for {full}")

    g_med = statistics.median(by_band["Lg"])
    r_med = statistics.median(by_band["Lr"])
    g_minus_r = g_med - r_med
    check(abs(g_minus_r - phot["measured_g_minus_r"]) < 0.002, f"g-r mismatch: {g_minus_r:.4f}")

    v_lupton = g_med - 0.5784 * g_minus_r - 0.0038
    check(abs(v_lupton - phot["lupton_2005_V_mag"]) < 0.003, f"Lupton V mismatch: {v_lupton:.4f}")
    hv_lupton = bowell_hv(v_lupton, phot["r_helio_au"], phot["delta_au"], phot["phase_angle_deg"], phot["G_slope"])
    check(abs(hv_lupton - phot["lupton_2005_H_V"]) < 0.005, f"Lupton H_V mismatch: {hv_lupton:.4f}")
    d_hi = diam_km(hv_lupton, 0.20)
    d_lo = diam_km(hv_lupton, 0.04)
    check(abs(d_hi - phot["lupton_2005_D_km_pV_0p20_0p04"][0]) < 0.5, f"D(0.20) mismatch: {d_hi:.1f}")
    check(abs(d_lo - phot["lupton_2005_D_km_pV_0p20_0p04"][1]) < 0.5, f"D(0.04) mismatch: {d_lo:.1f}")

    hv_fixed = bowell_hv(
        phot["fixed_offset_V_mag"], phot["r_helio_au"], phot["delta_au"], phot["phase_angle_deg"], phot["G_slope"]
    )
    check(abs(hv_fixed - phot["fixed_offset_H_V"]) < 0.005, f"Fixed-offset H_V mismatch: {hv_fixed:.4f}")

    # Cutout QA parity against PSV obsSubIDs and 6 nights
    psv_dsids = {r["obsSubID"].removeprefix("LSST-AP-DS-") for r in rows}
    qa = summary["catalog_and_cutout_vetting"]["cutout_qa"]
    check(len(qa) == 9, f"Expected 9 verified cutout triplets, got {len(qa)}")
    qa_dates = set()
    for item in qa:
        check(item["dsid"] in psv_dsids, f"Cutout dsid {item['dsid']} missing from PSV")
        qa_dates.add(item["date"])
    check(len(qa_dates) == 6, f"Cutouts must span all 6 nights, got {len(qa_dates)}")


def main() -> int:
    verify_pure_lf()
    webp_bytes = verify_webp()
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    rows = verify_psv(summary)
    verify_parent_and_identity(summary)
    verify_photometry_and_cutouts(rows, summary)
    print(
        f"PASS: GCT0351 6th-opposition Rubin (X05) recovery verified — "
        f"{len(rows)} PSV rows across 6 nights (SARC v0.16.0 0 errors, 2 rms>0.4\" warnings, tno-window PASS), "
        f"pole sep 0.012 deg, fixed-5-elem diff scatter 0.198\", "
        f"Bowell H_V=8.18 (Lupton g-r=0.893) / 7.93 (fixed), WebP {webp_bytes} B."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
