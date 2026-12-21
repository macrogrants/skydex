#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`four-live-rubin-tnos-and-second-opp-locks-2026`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0) across the finding markdown, verifier,
     CSV/JSON tables, and all 4 ADES 2022 PSV files.
  2. Existence, WebP magic bytes, and <= 148,000 B size cap for all 3 figure plates.
  3. Full Rubin SARC v0.16.0 fileformat header, column, precision, uniqueness,
     and 1-to-1 residual parity across all 4 X05 PSV files (32 new detections).
  4. Exact recomputation of observation counts, noon-to-noon UTC nights, arc
     lengths, 2D RMS, Opp-2 RMS, and full 2x2 covariance chi2/dof (raw and with
     SARC 0.01 arcsec quadrature floor) across all 66 rows in residuals.csv.
  5. Exact Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB/a^3)),
     and r(epoch) = a(1 - e cos E) from M0 for all 4 orbits in orbits.csv.
  6. Exact Bowell et al. (1989) IAU HG (G = 0.15) H_V and diameter checks,
     short-arc / prior-literature consistency in diagnostics.json, and
     consistency of batch_count = 3 (3 novel objects + 1 confirmation).
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
import re


CODE_DIR = Path(__file__).resolve().parent
FINDINGS_DIR = CODE_DIR.parent.parent
SLUG = CODE_DIR.name
MD_PATH = FINDINGS_DIR / f"{SLUG}.md"
ASSETS_DIR = FINDINGS_DIR / "assets" / SLUG
PSV_DIR = CODE_DIR / "psvs"

# Solar System barycentric GM (AU^3 / day^2): Sun + 8 planets + Moon
MU_SSB = (
    2.959122082855911e-4
    * (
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
)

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

EXPECTED_PSVS = {
    "NVST7802_X05.psv": ("NVST7802", "NVST7802", 14, 5),
    "NVST7803_X05.psv": ("NVST7803", "NVST7803", 8, 5),
    "2025_MX397_X05.psv": ("2025 MX397", "K25Md7X", 5, 5),
    "2025_MC351_X05.psv": ("2025 MC351", "K25MZ1C", 5, 4),
}

EXPECTED_WEBPS = (
    "new_cosmos_tnos_cutouts.webp",
    "second_opp_locks_cutouts.webp",
    "orbits_and_residuals.webp",
)


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"VERIFICATION FAILED: {msg}")


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def parse_iso_utc(ts: str) -> dt.datetime:
    s = ts.strip().rstrip("Z")
    if "." in s:
        head, frac = s.split(".", 1)
        frac = (frac + "000000")[:6]
        return dt.datetime.fromisoformat(f"{head}.{frac}").replace(tzinfo=dt.timezone.utc)
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc)


def iso_to_mjd(ts: str) -> float:
    return (parse_iso_utc(ts) - MJD_EPOCH).total_seconds() / 86400.0


def solve_kepler(m_rad: float, ecc: float) -> float:
    e_anom = m_rad
    for _ in range(30):
        f_val = e_anom - ecc * math.sin(e_anom) - m_rad
        fp_val = 1.0 - ecc * math.cos(e_anom)
        step = f_val / fp_val
        e_anom -= step
        if abs(step) < 1e-13:
            break
    return e_anom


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
    text_files = [
        MD_PATH,
        CODE_DIR / "verify.py",
        CODE_DIR / "catalog.csv",
        CODE_DIR / "orbits.csv",
        CODE_DIR / "residuals.csv",
        CODE_DIR / "diagnostics.json",
        *sorted(PSV_DIR.glob("*.psv")),
    ]
    for path in text_files:
        check(path.is_file(), f"Missing text file: {path.name}")
        raw = path.read_bytes()
        check(b"\r" not in raw, f"CR byte found in {path.name}")
        check(raw.endswith(b"\n"), f"Missing trailing LF in {path.name}")


def verify_webps() -> None:
    for name in EXPECTED_WEBPS:
        p = ASSETS_DIR / name
        check(p.is_file(), f"Missing WebP asset: {name}")
        raw = p.read_bytes()
        check(len(raw) <= 148_000, f"{name} exceeds 148,000 B ({len(raw)} B)")
        check(raw[:4] == b"RIFF" and raw[8:12] == b"WEBP", f"{name} invalid WebP magic header")


def verify_psvs(residuals: list[dict[str, str]]) -> None:
    psv_files = sorted(PSV_DIR.glob("*.psv"))
    check(len(psv_files) == len(EXPECTED_PSVS), f"Expected {len(EXPECTED_PSVS)} PSVs, got {len(psv_files)}")

    res_by_subid = {r["obsSubID"]: r for r in residuals if r["obsSubID"].startswith("LSST-AP-DS-")}
    seen_subids: set[str] = set()
    total_psv_rows = 0

    for fname, (obj_name, exp_trk, exp_n, exp_nights) in EXPECTED_PSVS.items():
        p = PSV_DIR / fname
        check(p.is_file(), f"Missing PSV {fname}")
        lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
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

        check(head and head[0] == "# version=2022", f"{fname}: line 1 must be '# version=2022'")
        blocks: dict[str, tuple[str, list[tuple[str, str]]]] = {}
        cur = None
        for ln in head:
            if ln.startswith("#"):
                bname, _, bval = ln[1:].strip().partition(" ")
                cur = blocks.setdefault(bname, (bval.strip(), []))
            elif ln.startswith("!"):
                check(cur is not None, f"{fname}: '!' before '#' block")
                k, _, v = ln[1:].strip().partition(" ")
                check(len(v.strip()) <= 100, f"{fname}: '! {k}' value exceeds 100 chars")
                cur[1].append((k, v.strip()))

        def need(block: str, key: str | None = None, want: str | None = None) -> None:
            check(block in blocks, f"{fname}: missing '# {block}'")
            if key is None:
                check(bool(blocks[block][0]), f"{fname}: '# {block}' needs a value")
                return
            vals = [v for k, v in blocks[block][1] if k == key]
            check(bool(vals) and (want is None or want in vals), f"{fname}: '# {block}' bad '! {key}'")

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

        if fname == "2025_MX397_X05.psv":
            comment_lines = [v for k, v in blocks.get("comment", ("", []))[1] if k == "line"]
            check(bool(comment_lines), f"{fname}: missing '# comment' '! line'")
            joined_comment = " ".join(comment_lines)
            check("unclaimed" not in joined_comment.lower(), f"{fname}: comment must not say unclaimed")
            check("cerati" in joined_comment.lower() and "alfaro" in joined_comment.lower(),
                  f"{fname}: comment must credit Cerati and Alfaro")

        check(col_line is not None, f"{fname}: missing column line")
        cols = [c.strip() for c in col_line.split("|")]
        check(all(c in cols for c in REQUIRED_COLS), f"{fname}: missing required column")
        check(all(c in REQUIRED_COLS + OPTIONAL_COLS for c in cols), f"{fname}: unexpected column")
        check("rmsCorr" in cols, f"{fname}: rmsCorr column missing")
        check(len(data_lines) == exp_n, f"{fname}: expected {exp_n} rows, got {len(data_lines)}")

        nights: set[int] = set()
        secs: set[int] = set()
        for idx, dl in enumerate(data_lines, 1):
            row = dict(zip(cols, [v.strip() for v in dl.split("|")]))
            check(row["trkSub"] == exp_trk and 1 <= len(row["trkSub"]) <= 8, f"{fname} row {idx}: trkSub")
            check(row["mode"] == "CCD" and row["stn"] == "X05", f"{fname} row {idx}: mode/stn")
            check(row["astCat"] == "Gaia3" and row["photCat"] == "LSST2502", f"{fname} row {idx}: astCat/photCat")
            check(row["band"] in VALID_BANDS, f"{fname} row {idx}: band")
            check(bool(OBS_TIME_RE.fullmatch(row["obsTime"])), f"{fname} row {idx}: obsTime 3dp ms")
            check(bool(OBS_SUB_ID_RE.fullmatch(row["obsSubID"])), f"{fname} row {idx}: obsSubID")
            for c, decs in DECIMALS.items():
                check(bool(re.fullmatch(rf"-?\d+\.\d{{{decs}}}", row[c])), f"{fname} row {idx}: {c} precision")
            ra = float(row["ra"])
            dec = float(row["dec"])
            check(0.0 <= ra < 360.0 and -90.0 <= dec <= 90.0, f"{fname} row {idx}: ra/dec bounds")
            check(float(row["rmsRA"]) > 0.0 and float(row["rmsDec"]) > 0.0 and float(row["rmsMag"]) > 0.0,
                  f"{fname} row {idx}: positive uncertainties")
            check(-1.0 <= float(row["rmsCorr"]) <= 1.0, f"{fname} row {idx}: rmsCorr range")

            subid = row["obsSubID"]
            check(subid not in seen_subids, f"Duplicate obsSubID across PSVs: {subid}")
            seen_subids.add(subid)
            mjd = iso_to_mjd(row["obsTime"])
            nights.add(int(math.floor(mjd - 0.5)))
            sec = round(mjd * 86400.0)
            check(sec not in secs, f"{fname} row {idx}: duplicate second")
            secs.add(sec)

            # 1-to-1 parity with residuals.csv
            check(subid in res_by_subid, f"{fname}: {subid} missing from residuals.csv")
            rr = res_by_subid[subid]
            check(rr["object"] == obj_name, f"{fname}: object mismatch for {subid}")
            check(abs(float(rr["ra_deg"]) - ra) < 1e-7, f"{fname}: ra mismatch for {subid}")
            check(abs(float(rr["dec_deg"]) - dec) < 1e-7, f"{fname}: dec mismatch for {subid}")
            check(abs(float(rr["rmsRA_as"]) - float(row["rmsRA"])) < 5e-4, f"{fname}: rmsRA mismatch")
            check(abs(float(rr["rmsDec_as"]) - float(row["rmsDec"])) < 5e-4, f"{fname}: rmsDec mismatch")
            check(abs(float(rr["rmsCorr"]) - float(row["rmsCorr"])) < 5e-4, f"{fname}: rmsCorr mismatch")

        check(len(nights) == exp_nights, f"{fname}: expected {exp_nights} nights, got {len(nights)}")
        total_psv_rows += len(data_lines)

    check(total_psv_rows == 32, f"Expected 32 total PSV rows, got {total_psv_rows}")
    check(len(res_by_subid) == 32, f"Expected 32 LSST-AP-DS rows in residuals.csv, got {len(res_by_subid)}")


def chi2_2x2(rows: list[dict[str, str]], floor_as: float = 0.0) -> float:
    total = 0.0
    for r in rows:
        dx = float(r["dra_cosdec_as"])
        dy = float(r["ddec_as"])
        sx = float(r["rmsRA_as"])
        sy = float(r["rmsDec_as"])
        rho = float(r["rmsCorr"])
        cov = rho * sx * sy
        vx = sx * sx + floor_as * floor_as
        vy = sy * sy + floor_as * floor_as
        det = vx * vy - cov * cov
        check(det > 0.0, f"Non-positive-definite covariance for {r['obsSubID']}")
        total += (vy * dx * dx - 2.0 * cov * dx * dy + vx * dy * dy) / det
    return total


def verify_residuals_and_catalog(residuals: list[dict[str, str]], catalog: list[dict[str, str]]) -> None:
    check(len(residuals) == 66, f"Expected 66 total residual rows, got {len(residuals)}")
    check(len(catalog) == 4, f"Expected 4 catalog rows, got {len(catalog)}")

    by_obj: dict[str, list[dict[str, str]]] = {}
    for r in residuals:
        by_obj.setdefault(r["object"], []).append(r)

    for crow in catalog:
        obj = crow["object"]
        rows = by_obj.get(obj, [])
        check(len(rows) == int(crow["n_obs_total"]), f"{obj}: total obs count mismatch")
        mjds = [float(r["mjd_utc"]) for r in rows]
        arc_d = max(mjds) - min(mjds)
        check(abs(arc_d - float(crow["arc_days"])) < 0.02, f"{obj}: arc_days mismatch ({arc_d:.4f})")

        seps = [math.hypot(float(r["dra_cosdec_as"]), float(r["ddec_as"])) for r in rows]
        rms_2d = math.sqrt(sum(s * s for s in seps) / len(seps))
        check(abs(rms_2d - float(crow["rms_2d_as"])) < 0.001, f"{obj}: rms_2d mismatch ({rms_2d:.4f})")

        new_rows = [r for r in rows if r["obsSubID"].startswith("LSST-AP-DS-")]
        check(len(new_rows) == int(crow["n_obs_new_x05"]), f"{obj}: new obs count mismatch")
        new_nights = {int(math.floor(float(r["mjd_utc"]) - 0.5)) for r in new_rows}
        check(len(new_nights) == int(crow["n_nights_new"]), f"{obj}: new nights mismatch")
        new_seps = [math.hypot(float(r["dra_cosdec_as"]), float(r["ddec_as"])) for r in new_rows]
        opp2_rms = math.sqrt(sum(s * s for s in new_seps) / len(new_seps))
        check(abs(opp2_rms - float(crow["opp2_rms_2d_as"])) < 0.001, f"{obj}: opp2_rms mismatch ({opp2_rms:.4f})")

        dof = 2 * len(rows) - 6
        c2_raw = chi2_2x2(rows, floor_as=0.0) / dof
        c2_sarc = chi2_2x2(rows, floor_as=0.01) / dof
        check(abs(c2_raw - float(crow["chi2_red_cov"])) < 0.002,
              f"{obj}: chi2_red_cov mismatch ({c2_raw:.4f} vs {crow['chi2_red_cov']})")
        check(abs(c2_sarc - float(crow["chi2_red_sarc_0p01"])) < 0.002,
              f"{obj}: chi2_red_sarc mismatch ({c2_sarc:.4f} vs {crow['chi2_red_sarc_0p01']})")


def verify_orbits(orbits: list[dict[str, str]]) -> None:
    check(len(orbits) == 4, f"Expected 4 orbits, got {len(orbits)}")
    for row in orbits:
        lbl = row["label"]
        a = float(row["a"])
        e = float(row["e"])
        q = float(row["q"])
        q_ap = float(row["Q"])
        m0 = float(row["M0"])
        n_deg = float(row["n"])
        r_tab = float(row["r_bary_au"])

        check(a > 30.0 and 0.0 <= e < 1.0, f"{lbl}: non-TNO or unbound orbit in orbits.csv")
        check(abs(a * (1.0 - e) - q) < 1e-4, f"{lbl}: q != a(1-e)")
        check(abs(a * (1.0 + e) - q_ap) < 1e-4, f"{lbl}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
        check(abs(n_calc - n_deg) < 2e-6, f"{lbl}: n mismatch ({n_calc:.8f} vs {n_deg:.8f})")
        e_anom = solve_kepler(math.radians(m0), e)
        r_calc = a * (1.0 - e * math.cos(e_anom))
        check(abs(r_calc - r_tab) < 5e-4, f"{lbl}: Kepler r(epoch) mismatch ({r_calc:.6f} vs {r_tab:.6f})")


def verify_photometry_and_diagnostics(
    catalog: list[dict[str, str]],
    diag: dict,
    residuals: list[dict[str, str]],
) -> None:
    md_text = MD_PATH.read_text(encoding="utf-8")
    m_batch = re.search(r"^batch_count:\s*(\d+)\s*$", md_text, flags=re.MULTILINE)
    check(m_batch is not None and int(m_batch.group(1)) == 3, "finding frontmatter batch_count != 3")

    check(diag["n_objects"] == 4, "diagnostics n_objects != 4")
    check(diag["n_novel_objects"] == 3, "diagnostics n_novel_objects != 3")
    check(diag["n_independent_confirmations"] == 1, "diagnostics n_independent_confirmations != 1")
    check(diag["total_new_x05_detections"] == 32, "diagnostics total_new_x05_detections != 32")
    check(diag["total_joint_observations"] == 66, "diagnostics total_joint_observations != 66")
    check(diag["sarc_compliance"]["format_and_header_pass"] is True, "SARC format pass flag")
    check(diag["sarc_compliance"]["submitted_to_mpc_or_sarc"] is False, "dry-run flag")

    cat_by_obj = {r["object"]: r for r in catalog}
    novel_cat = [r for r in catalog if r["category"] != "independent_confirmation_prior_2026_alerts"]
    conf_cat = [r for r in catalog if r["category"] == "independent_confirmation_prior_2026_alerts"]
    check(len(novel_cat) == 3, f"Expected 3 novel catalog rows, got {len(novel_cat)}")
    check(len(conf_cat) == 1 and conf_cat[0]["object"] == "2025 MX397",
          "2025 MX397 must be the sole independent_confirmation_prior_2026_alerts row")
    check(sum(1 for d in diag["objects"].values() if d.get("counted_as_novel") is True) == 3,
          "Expected exactly 3 objects with counted_as_novel=true")
    check(diag["objects"]["2025 MX397"].get("counted_as_novel") is False,
          "2025 MX397 must have counted_as_novel=false")

    # Honest short-arc bounds & regime rejections for NVST7802 and NVST7803
    d2 = diag["objects"]["NVST7802"]
    d3 = diag["objects"]["NVST7803"]
    check(38.0 <= d2["honest_1sigma_a_min_au"] <= 38.5 and d2["honest_1sigma_e_min"] >= 0.06, "NVST7802 bounds")
    check(50.0 <= d3["honest_1sigma_a_min_au"] <= 51.0 and d3["honest_1sigma_e_min"] >= 0.30, "NVST7803 bounds")
    check(d2["circular_e0_reject_sigma"] > 15.0 and d3["circular_e0_reject_sigma"] > 28.0, "circular rejections")
    check(d2["regime_reject_sigma"]["centaur_15au"] > 500.0 and d3["regime_reject_sigma"]["centaur_15au"] > 180.0,
          "Centaur rejections")

    # Bowell HG photometry and diameters
    for obj, d in diag["objects"].items():
        ph = d["photometry_bowell_hg"]
        h_rep = float(ph["H_V_reported"])
        check(abs(h_rep - float(cat_by_obj[obj]["H_V_G0p15"])) < 0.02, f"{obj}: H_V mismatch")
        if "V_mag" in ph:
            h_calc = bowell_hv(float(ph["V_mag"]), float(ph["r_helio_au"]), float(ph["delta_au"]),
                               float(ph["alpha_deg"]), float(ph["G"]))
            check(abs(h_calc - h_rep) < 0.12, f"{obj}: Bowell HG H_V recompute mismatch ({h_calc:.3f} vs {h_rep})")
        d_lo = diam_km(h_rep, 0.20)
        d_hi = diam_km(h_rep, 0.04)
        check(abs(d_lo - float(cat_by_obj[obj]["D_km_pV_0p20"])) < 1.5, f"{obj}: D(pV=0.20) mismatch")
        check(abs(d_hi - float(cat_by_obj[obj]["D_km_pV_0p04"])) < 3.5, f"{obj}: D(pV=0.04) mismatch")

    # Prior literature credit verification for 2025 MX397
    mx_dsids = {
        r["obsSubID"].removeprefix("LSST-AP-DS-")
        for r in residuals
        if r["object"] == "2025 MX397" and r["obsSubID"].startswith("LSST-AP-DS-")
    }
    mx_prior = diag["objects"]["2025 MX397"]["prior_literature_claims"]
    cerati = mx_prior["cerati_2026"]
    alfaro = mx_prior["alfaro_2026"]
    check(cerati["arxiv_id"] == "2611.38833v1", "2025 MX397 Cerati arXiv citation")
    check(set(cerati["matched_diaSourceIds"]) == mx_dsids and len(mx_dsids) == 5,
          "2025 MX397 Cerati 5/5 diaSourceId parity")
    check(abs(float(cerati["this_work_2opp_a_au"]) - float(cerati["prior_a_au"])) < 0.01,
          "2025 MX397 orbit agreement with Cerati")
    check(alfaro["url"] == "https://community.lsst.org/t/13100", "2025 MX397 Alfaro citation")
    check(set(alfaro["matched_diaSourceIds"]).issubset(mx_dsids) and len(alfaro["matched_diaSourceIds"]) == 3,
          "2025 MX397 Alfaro 3/5 diaSourceId parity")

    # Prior literature comparison for 2025 MC351
    lit = diag["objects"]["2025 MC351"]["prior_literature_comparison"]
    check(lit["arxiv_id"] == "2611.38833v1", "2025 MC351 arXiv citation")
    check(lit["ancillary_file"] == "anc/table1_archival.csv", "2025 MC351 archival ancillary citation")
    check(len(lit["absent_from_prior_2026_alert_lists"]) == 3, "2025 MC351 alert-list absence checks")
    check(abs(float(lit["this_work_2opp_a_au"]) - float(lit["prior_a_au"])) < 0.02,
          "2025 MC351 orbit confirmation vs Cerati")


def main() -> int:
    verify_pure_lf()
    verify_webps()
    residuals = load_csv(CODE_DIR / "residuals.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    orbits = load_csv(CODE_DIR / "orbits.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    verify_psvs(residuals)
    verify_residuals_and_catalog(residuals, catalog)
    verify_orbits(orbits)
    verify_photometry_and_diagnostics(catalog, diag, residuals)

    print(
        "PASS: four-live-rubin-tnos-and-second-opp-locks-2026 verified "
        "(pure LF, batch_count=3 novel + 1 confirmation, 3 WebPs <=148 KB, "
        "4 SARC v0.16.0 PSVs / 32 X05 obs, 66 residuals & chi2/dof, "
        "4 Keplerian r(epoch) orbits, Bowell HG photometry, prior-credit parity)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
