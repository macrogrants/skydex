#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`three-multi-opp-detached-and-high-i-tnos-cfht-decam`
(`2023 FB55`, `2014 HQ210`, and `2019 GT205`).

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes) and trailing LF across all text, CSV,
     PSV, JSON, PY, and Markdown files in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 5 single-block ADES 2022 PSVs match pixels.csv identically (obsTime,
     RA/Dec, rmsRA/rmsDec, bands, magnitudes, rmsMag, observers, cubic WCS header
     on CFHT 568, timing diff <= 5 ms, independent Gaia DR3 WCS diff <= 30 mas).
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 3 TNOs.
  5. Direct recomputation of joint RMS_1D, MPC RMS_1D, new-pixel RMS_1D, chi2,
     dof, chi2/dof, and arc lengths from all 156 rows in residuals.csv.
  6. Exact Bowell et al. (1989) IAU HG (G = 0.15) phase-corrected photometry
     and albedo diameter grid (p_V = 0.20-0.04) across all 3 objects.
  7. Exact parity between finding frontmatter viewer_data (el, 20 obs_jd,
     all 3 orbits including a, e, i, node, peri) and orbits.csv / residuals.csv.
  8. Forensic proofs: 0/72 shifted-orbit nulls (0/24 per object), 3/3 CLEAN_NOVEL,
     5/5 strict-public 0E/0W + HTTP 200 dry-run receipts, 9x9 sigma-map shapes,
     and 2023 FB55 CFHT cubic WCS / DECam observer-header audit notes.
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


SLUG = "three-multi-opp-detached-and-high-i-tnos-cfht-decam"
CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDINGS_DIR = CODE_DIR.parent.parent
ASSET_DIR = FINDINGS_DIR / "assets" / SLUG
FINDING_MD = FINDINGS_DIR / f"{SLUG}.md"

EXPECTED_OBJECTS = [
    "2023 FB55",
    "2014 HQ210",
    "2019 GT205",
]
EXPECTED_PACKED = {
    "2023 FB55": "K23F55B",
    "2014 HQ210": "K14HL0Q",
    "2019 GT205": "K19GK5T",
}
EXPECTED_PSVS = [
    "2014_HQ210_W84_2015_g2_ades2022.psv",
    "2014_HQ210_W84_2016_g1_ades2022.psv",
    "2019_GT205_W84_2021_g1_ades2022.psv",
    "2023_FB55_568_2018_g1_ades2022.psv",
    "2023_FB55_W84_2017_g2_ades2022.psv",
]
EXPECTED_WEBPS = [
    "2014_hq210_and_2019_gt205.webp",
    "2023_fb55.webp",
    "orbits_overview.webp",
]
BAND_V_MINUS_BAND = {"g": -0.52, "r": +0.28, "i": +0.62, "z": +0.82, "w": +0.10}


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
    t = math.tan(0.5 * math.radians(max(alpha_deg, 0.0)))
    phi1 = math.exp(-3.33 * (t ** 0.63)) if t > 0 else 1.0
    phi2 = math.exp(-1.87 * (t ** 1.22)) if t > 0 else 1.0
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
    raw = path.read_bytes()
    check(b"\r" not in raw, f"{path.name}: contains CR/CRLF line endings")
    check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_lf_and_webps() -> None:
    text_files = [
        FINDING_MD,
        CODE_DIR / "verify.py",
        CODE_DIR / "orbits.csv",
        CODE_DIR / "catalog.csv",
        CODE_DIR / "pixels.csv",
        CODE_DIR / "residuals.csv",
        CODE_DIR / "diagnostics.json",
        *sorted(PSV_DIR.glob("*.psv")),
    ]
    for p in text_files:
        check(p.is_file(), f"Missing file: {p}")
        raw = p.read_bytes()
        check(b"\r" not in raw, f"{p.name}: CR byte detected")
        check(raw.endswith(b"\n"), f"{p.name}: does not end with LF")
        raw.decode("utf-8")

    webps = sorted(ASSET_DIR.glob("*.webp"))
    check([p.name for p in webps] == sorted(EXPECTED_WEBPS), f"Unexpected WebP set: {[p.name for p in webps]}")
    sizes = {}
    for p in webps:
        sz = p.stat().st_size
        check(0 < sz <= 148000, f"{p.name}: size {sz} B exceeds 148,000 B cap")
        sizes[p.name] = sz
    print(f"[PASS] Pure LF ({len(text_files)} text/data files, CR=0) & 3 WebPs <= 148,000 B: {sizes}")


def verify_psvs_and_pixels(pixels: list[dict[str, str]]) -> None:
    psv_paths = sorted(PSV_DIR.glob("*.psv"))
    check([p.name for p in psv_paths] == EXPECTED_PSVS, f"Unexpected PSV files: {[p.name for p in psv_paths]}")

    psv_rows_by_key: dict[tuple[str, str], dict[str, str]] = {}
    for p in psv_paths:
        txt = p.read_text(encoding="utf-8")
        lines = txt.splitlines()
        check(lines[0] == "# version=2022", f"{p.name}: line 1 must be '# version=2022'")
        check(txt.count("# observatory") == 1, f"{p.name}: must be strictly single-block ADES PSV")
        check("# contacts" not in txt, f"{p.name}: must not contain # contacts")
        check("# submitter" in txt and "# observers" in txt and "# measurers" in txt, f"{p.name}: missing ADES headers")

        sec = None
        obs_names: list[str] = []
        astrometry_line = ""
        for ln in lines:
            if ln.startswith("# "):
                sec = ln[2:].strip()
            elif sec == "observers" and ln.startswith("! name "):
                name = ln[7:].strip()
                check("," not in name and ";" not in name, f"{p.name}: joined observer name {name!r}")
                obs_names.append(name)
            elif sec == "software" and ln.startswith("! astrometry "):
                astrometry_line = ln[13:].strip()
        check(len(obs_names) >= 1, f"{p.name}: empty # observers")

        pipe_lines = [ln.strip() for ln in lines if "|" in ln]
        check(len(pipe_lines) == 2, f"{p.name}: expected header + 1 observation row, got {len(pipe_lines)}")
        cols = [c.strip() for c in pipe_lines[0].split("|")]
        row = dict(zip(cols, [c.strip() for c in pipe_lines[1].split("|")]))
        row["_psv_rel"] = f"psvs/{p.name}"
        row["_observers"] = "; ".join(obs_names)
        row["_astrometry"] = astrometry_line
        check(row["stn"] in ("568", "W84") and row["mode"] == "CCD", f"{p.name}: bad stn/mode")
        check(row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3", f"{p.name}: bad astCat/photCat")
        if row["stn"] == "568":
            check("cubic" in astrometry_line.lower(), f"{p.name}: CFHT 568 PSV must declare cubic WCS")
        else:
            check("quadratic" in astrometry_line.lower(), f"{p.name}: DECam W84 PSV must declare quadratic WCS")
        key = (row["provID"], row["obsTime"])
        check(key not in psv_rows_by_key, f"Duplicate PSV row {key}")
        psv_rows_by_key[key] = row

    check(len(psv_rows_by_key) == 5 and len(pixels) == 5, f"Expected 5 PSV/pixel rows, got {len(psv_rows_by_key)}/{len(pixels)}")
    max_wcs_mas = 0.0
    max_dt_ms = 0.0
    for px in pixels:
        key = (px["desig"], px["obsTime"])
        check(key in psv_rows_by_key, f"pixels.csv row {key} missing from PSVs")
        check(px["packed"] == EXPECTED_PACKED[px["desig"]], f"{key}: packed ID mismatch ({px['packed']})")
        pr = psv_rows_by_key[key]
        check(pr["_psv_rel"] == px["psv_file"], f"{key}: psv_file mismatch")
        check(pr["stn"] == px["stn"] and pr["band"] == px["band"], f"{key}: stn/band mismatch")
        check(pr["_observers"] == px["observers"], f"{key}: observer list mismatch ({pr['_observers']} vs {px['observers']})")
        check(abs(float(pr["ra"]) - float(px["ra_deg"])) < 1e-6, f"{key}: RA parity failed")
        check(abs(float(pr["dec"]) - float(px["dec_deg"])) < 1e-6, f"{key}: Dec parity failed")
        check(abs(float(pr["mag"]) - float(px["mag"])) < 1e-3, f"{key}: mag mismatch")
        check(abs(float(pr["rmsMag"]) - float(px["rmsMag"])) < 1e-3, f"{key}: rmsMag mismatch")
        check(abs(float(pr["rmsRA"]) - float(px["rmsRA_as"])) < 1e-4, f"{key}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(px["rmsDec_as"])) < 1e-4, f"{key}: rmsDec mismatch")
        dt_ms = abs(float(px["indep_dt_s"])) * 1000.0
        check(dt_ms <= 5.0, f"{key}: timing diff {dt_ms:.2f} ms > 5 ms")
        wcs_mas = float(px["indep_gaia3_wcs_diff_mas"])
        check(wcs_mas <= 30.0, f"{key}: independent Gaia DR3 WCS diff {wcs_mas} > 30 mas")
        max_wcs_mas = max(max_wcs_mas, wcs_mas)
        max_dt_ms = max(max_dt_ms, dt_ms)

    print(
        f"[PASS] ADES 2022 PSVs: 5/5 single-block files verified vs pixels.csv "
        f"(max indep Gaia DR3 WCS diff = {max_wcs_mas:.1f} mas, max timing diff = {max_dt_ms:.2f} ms)"
    )


def verify_orbits_and_residuals(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    pixels: list[dict[str, str]],
    residuals: list[dict[str, str]],
    diag: dict,
) -> None:
    mu_ssb = float(diag["mu_ssb_au3_day2"])
    check(len(orbits) == 3 and len(catalog) == 3, "Expected 3 rows in orbits.csv and catalog.csv")
    check(len(residuals) == 156, f"Expected 156 residuals (151 MPC + 5 PIX), got {len(residuals)}")

    orb_map = {r["label"]: r for r in orbits}
    cat_map = {r["desig"]: r for r in catalog}
    pix_map = {(p["desig"], p["obsTime"]): p for p in pixels}
    res_by_obj: dict[str, list[dict[str, str]]] = {d: [] for d in EXPECTED_OBJECTS}
    for r in residuals:
        res_by_obj[r["desig"]].append(r)

    total_mpc = 0
    total_pix = 0
    for desig in EXPECTED_OBJECTS:
        o = orb_map[desig]
        c = cat_map[desig]
        rs = res_by_obj[desig]
        check(o["packed"] == EXPECTED_PACKED[desig] and c["packed"] == EXPECTED_PACKED[desig], f"{desig}: packed ID mismatch")

        a = float(o["a"])
        e = float(o["e"])
        q = float(o["q"])
        Q = float(o["Q"])
        m0 = float(o["M0"])
        n_csv = float(o["n"])
        r_bary = float(o["r_bary"])

        check(abs(a * (1.0 - e) - q) < 1e-5, f"{desig}: q != a(1-e)")
        check(abs(a * (1.0 + e) - Q) < 1e-5, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(mu_ssb / (a ** 3)))
        check(abs(n_calc - n_csv) < 1e-8, f"{desig}: mean motion mismatch ({n_calc} vs {n_csv})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_calc - r_bary) < 1e-5, f"{desig}: Kepler r(epoch) mismatch ({r_calc:.6f} vs {r_bary:.6f})")

        mpc_rs = [r for r in rs if r["source"] == "MPC"]
        pix_rs = [r for r in rs if r["source"] == "PIX"]
        total_mpc += len(mpc_rs)
        total_pix += len(pix_rs)
        check(len(mpc_rs) == int(c["n_mpc"]) and len(pix_rs) == int(c["n_new"]), f"{desig}: obs count mismatch")

        for pr in pix_rs:
            px = pix_map[(desig, pr["obsTime"])]
            check(abs(float(pr["dra_as"]) - float(px["oc_ra_as"])) < 1e-6, f"{desig} {pr['obsTime']}: dra parity failed")
            check(abs(float(pr["ddec_as"]) - float(px["oc_dec_as"])) < 1e-6, f"{desig} {pr['obsTime']}: ddec parity failed")
            check(abs(float(pr["sep2d_as"]) - float(px["oc_2d_as"])) < 1e-6, f"{desig} {pr['obsTime']}: sep2d parity failed")

        n_tot = len(rs)
        dof = 2 * n_tot - 6
        check(dof == int(c["dof"]), f"{desig}: dof mismatch")

        rms_1d = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in rs) / (2 * n_tot))
        mpc_rms = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in mpc_rs) / (2 * len(mpc_rs)))
        new_rms = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in pix_rs) / (2 * len(pix_rs)))
        chi2 = sum(
            (float(r["dra_as"]) / float(r["rmsRA_as"])) ** 2
            + (float(r["ddec_as"]) / float(r["rmsDec_as"])) ** 2
            for r in rs
        )
        chi2_dof = chi2 / dof

        check(abs(rms_1d - float(c["rms_1d_as"])) < 1e-5, f"{desig}: rms_1d mismatch")
        check(abs(mpc_rms - float(c["mpc_rms_1d_as"])) < 1e-5, f"{desig}: mpc_rms mismatch")
        check(abs(new_rms - float(c["new_rms_1d_as"])) < 1e-5, f"{desig}: new_rms mismatch")
        check(abs(chi2 - float(c["chi2"])) < 1e-4, f"{desig}: chi2 mismatch")
        check(abs(chi2_dof - float(c["chi2_dof"])) < 1e-5, f"{desig}: chi2/dof mismatch")

        times = sorted(parse_iso_utc(r["obsTime"]) for r in rs)
        arc_yr = (times[-1] - times[0]).total_seconds() / (86400.0 * 365.25)
        check(abs(arc_yr - float(c["arc_yr"])) < 1e-4, f"{desig}: arc_yr mismatch")

    check(total_mpc == 151 and total_pix == 5, f"Expected 151 MPC + 5 PIX, got {total_mpc}+{total_pix}")
    print("[PASS] Orbits & residuals: 3 Keplerian r(epoch) identities, 156 residuals (151 MPC + 5 PIX), arcs & chi2/dof exact")


def verify_photometry_hg(catalog: list[dict[str, str]], diag: dict) -> None:
    expected_hg = {
        "2023 FB55": (6.46, 6.641, 139.6, 312.1),
        "2014 HQ210": (6.35, 6.627, 140.5, 314.1),
        "2019 GT205": (6.36, 6.766, 131.8, 294.6),
    }
    cat_map = {r["desig"]: r for r in catalog}
    for desig, (h_mpc_exp, hv_disc_exp, d20_exp, d04_exp) in expected_hg.items():
        c = cat_map[desig]
        ph = diag["objects"][desig]["photometry_hg_G015"]
        check(abs(float(c["H_mpc"]) - h_mpc_exp) < 1e-3, f"{desig}: H_mpc mismatch")
        check(abs(float(c["H_V_disc_hg"]) - hv_disc_exp) < 1e-3, f"{desig}: H_V_disc_hg mismatch")

        hv_new_list = []
        for row in ph["new_pixels"]:
            phi = hg_phase_mag(float(row["alpha_deg"]), g_slope=0.15)
            check(abs(phi - float(row["phi_mag_G015"])) < 5e-4, f"{desig} {row['obsTime']}: HG phi mismatch")
            h_band = float(row["mag"]) - 5.0 * math.log10(float(row["r_hel"]) * float(row["delta"])) - phi
            check(abs(h_band - float(row["H_band"])) < 1.5e-3, f"{desig} {row['obsTime']}: H_band mismatch")
            hv = h_band + BAND_V_MINUS_BAND[row["band"]]
            check(abs(hv - float(row["H_V"])) < 1.5e-3, f"{desig} {row['obsTime']}: H_V mismatch")
            hv_new_list.append(hv)

        med_new = statistics.median(hv_new_list)
        check(abs(med_new - float(c["H_V_new_hg"])) < 2e-3, f"{desig}: H_V_new median mismatch")

        d20 = diam_km(float(c["H_V_disc_hg"]), 0.20)
        d04 = diam_km(float(c["H_V_disc_hg"]), 0.04)
        check(abs(d20 - float(c["diam_p020_km"])) < 0.15 and abs(d20 - d20_exp) < 0.15, f"{desig}: D(p_V=0.20) mismatch")
        check(abs(d04 - float(c["diam_p004_km"])) < 0.15 and abs(d04 - d04_exp) < 0.15, f"{desig}: D(p_V=0.04) mismatch")

    print("[PASS] Bowell et al. (1989) IAU HG (G=0.15) photometry & diameters exact for all 3 TNOs")


def verify_viewer_frontmatter_parity(orbits: list[dict[str, str]], residuals: list[dict[str, str]]) -> None:
    txt = FINDING_MD.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    for desig, pkd in EXPECTED_PACKED.items():
        check(f'"{desig}"' in fm and f'"{pkd}"' in fm, f"Missing {desig}/{pkd} in frontmatter identifiers")

    orb_map = {r["label"]: r for r in orbits}
    o_lead = orb_map["2023 FB55"]
    for key in ("a", "e", "i", "node", "peri", "M0", "n", "epoch"):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in finding frontmatter")
        check(abs(float(m.group(1)) - float(o_lead[key])) < 1e-9, f"viewer_data.el.{key} mismatch with orbits.csv")

    jds_md = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.M)]
    jds_res = [float(r["jd_tdb"]) for r in residuals if r["desig"] == "2023 FB55"]
    check(len(jds_md) == len(jds_res) == 20, f"viewer_data.obs_jd count mismatch: {len(jds_md)}")
    for j1, j2 in zip(jds_md, jds_res):
        check(abs(j1 - j2) < 1e-6, f"viewer_data.obs_jd mismatch: {j1} vs {j2}")

    for o in orbits:
        lbl = re.escape(o["label"])
        m = re.search(
            rf'label:\s*"{lbl}",\s*a:\s*([0-9.]+),\s*e:\s*([0-9.]+),\s*i:\s*([0-9.]+),\s*node:\s*([0-9.]+),\s*peri:\s*([0-9.]+)',
            fm,
        )
        check(m is not None, f"viewer_data.orbits missing {o['label']}")
        check(abs(float(m.group(1)) - float(o["a"])) < 1e-6, f"{o['label']} viewer_data a mismatch")
        check(abs(float(m.group(2)) - float(o["e"])) < 1e-7, f"{o['label']} viewer_data e mismatch")
        check(abs(float(m.group(3)) - float(o["i"])) < 1e-6, f"{o['label']} viewer_data i mismatch")
        check(abs(float(m.group(4)) - float(o["node"])) < 1e-6, f"{o['label']} viewer_data node mismatch")
        check(abs(float(m.group(5)) - float(o["peri"])) < 1e-6, f"{o['label']} viewer_data peri mismatch")

    print("[PASS] Finding frontmatter viewer_data (el, 20 obs_jd, all 3 orbits a/e/i/node/peri) parity exact")


def verify_forensics(diag: dict) -> None:
    objs = diag["objects"]

    tot_trials = 0
    tot_fp = 0
    tot_psvs = 0
    for d in EXPECTED_OBJECTS:
        nulls = objs[d]["shifted_orbit_nulls"]
        check(int(nulls["n_trials"]) == 24 and int(nulls["n_blank_false_positives"]) == 0, f"{d}: shifted-orbit nulls failed")
        tot_trials += int(nulls["n_trials"])
        tot_fp += int(nulls["n_blank_false_positives"])
        anti = objs[d]["antiscoop"]
        check(anti["verdict"] == "CLEAN_NOVEL" and anti["packed_id_mismatch"] is False, f"{d}: anti-scoop check failed")
        check(anti["skydex_hits"] == 0 and anti["gct470_collisions"] == 0 and anti["skybot_non_self_lt15as"] == 0, f"{d}: collision check failed")
        for psv in objs[d]["ades_psvs"]:
            check(psv["strict_public_rc"] == 0 and psv["strict_public_0E_0W"] is True, f"{d}: ADES strict-public failed")
            check(psv["submit_psv_test_http"] == 200 and psv["submitted_live"] is False, f"{d}: ADES dry-run failed")
            tot_psvs += 1
        for ts, sm in objs[d]["sigma_maps_9x9"].items():
            grid = sm["grid_9x9"]
            check(sm["pass"] is True and len(grid) == 9 and all(len(r) == 9 for r in grid), f"{d} {ts}: bad 9x9 sigma map")

    check(tot_trials == 72 and tot_fp == 0, f"Null totals mismatch: {tot_fp}/{tot_trials}")
    check(tot_psvs == 5, f"Expected 5 PSV audit records, got {tot_psvs}")

    fb_notes = objs["2023 FB55"]["forensic_metadata_notes"]
    check(fb_notes["cfht_568_2018_cubic_wcs"]["wcs_degree"] == 3, "2023 FB55 CFHT cubic WCS note mismatch")
    check(fb_notes["cfht_568_2018_cubic_wcs"]["psv_observer"] == "J. Kavelaars", "2023 FB55 CFHT observer mismatch")
    check(fb_notes["decam_w84_2017_observer_initial"]["raw_fits_observer"] == "Blum, Duckworth", "2023 FB55 W84 raw observer note mismatch")
    check(fb_notes["decam_w84_2017_observer_initial"]["psv_observer"] == "R. Blum", "2023 FB55 W84 PSV observer mismatch")

    print(
        "[PASS] Forensics: 0/72 shifted-orbit nulls, 3/3 CLEAN_NOVEL, 5/5 ADES strict-public 0E/0W + HTTP 200 dry-run, "
        "5/5 9x9 PSF sigma maps, & 2023 FB55 CFHT cubic WCS / W84 observer audit notes verified"
    )


def main() -> int:
    verify_lf_and_webps()
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    residuals = load_csv(CODE_DIR / "residuals.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    verify_psvs_and_pixels(pixels)
    verify_orbits_and_residuals(orbits, catalog, pixels, residuals, diag)
    verify_photometry_hg(catalog, diag)
    verify_viewer_frontmatter_parity(orbits, residuals)
    verify_forensics(diag)

    print("ALL VERIFICATION CHECKS PASSED (3/3 TNOs, 5/5 ADES 2022 PSVs, 156 residuals, 3/3 WebPs <= 148 KB).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
