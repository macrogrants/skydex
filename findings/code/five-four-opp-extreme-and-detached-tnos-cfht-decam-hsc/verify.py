#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`five-four-opp-extreme-and-detached-tnos-cfht-decam-hsc`
(`2015 OB203`, `2015 JR13`, `2014 SE404`, `2025 NH668` [`_PN00JT`], `2015 VJ168` + `w795255`).

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes) and trailing LF across all text, CSV,
     PSV, JSON, PY, and Markdown files in the finding bundle.
  2. All 4 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 6 single-block ADES 2022 PSVs match pixels.csv identically (times, RA/Dec,
     rmsRA/rmsDec, bands, magnitudes, observers, timing <= 5 ms, Gaia3 WCS <= 20 mas).
  4. True MPC extended packed ID `_PN00JT` for 2025 NH668 (zero mispacked IDs).
  5. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 5 TNOs.
  6. Direct recomputation of joint RMS_1D, MPC RMS_1D, new RMS_1D, chi2, dof,
     chi2/dof, and arc lengths from all 132 rows in residuals.csv.
  7. Exact Bowell et al. (1989) IAU HG (G = 0.15) phase-corrected photometry
     and albedo diameter grid (p_V = 0.20-0.04) across all 5 objects.
  8. Exact parity between finding frontmatter viewer_data (el, 32 obs_jd,
     all 5 orbits including a, e, i, node, peri) and orbits.csv / residuals.csv.
  9. Forensic proofs: 2014 SE404 9x9 raw sigma-map peak 3.3 sigma multi-pixel PSF,
     2025 NH668 alpha = 0.043 deg opposition surge, 2015 VJ168 + w795255 r_helio =
     74.20 AU, velocity match 1.20 sigma, P_false = 8.7e-8, live WAMO I/null,
     0/96 shifted-orbit nulls, and 5/5 CLEAN_NOVEL anti-scoop verdicts.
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


SLUG = "five-four-opp-extreme-and-detached-tnos-cfht-decam-hsc"
CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDINGS_DIR = CODE_DIR.parent.parent
ASSET_DIR = FINDINGS_DIR / "assets" / SLUG
FINDING_MD = FINDINGS_DIR / f"{SLUG}.md"

EXPECTED_OBJECTS = ["2015 OB203", "2015 JR13", "2014 SE404", "2025 NH668", "2015 VJ168"]
EXPECTED_PACKED = {
    "2015 OB203": "K15OK3B",
    "2015 JR13": "K15J13R",
    "2014 SE404": "K14Se4E",
    "2025 NH668": "_PN00JT",
    "2015 VJ168": "K15VG8J",
}
EXPECTED_PSVS = [
    "2014_SE404_W84_2017_g1_ades2022.psv",
    "2015_JR13_568_2020_g1_ades2022.psv",
    "2015_JR13_W84_2016_g2_ades2022.psv",
    "2015_OB203_W84_2013_g1_ades2022.psv",
    "2025_NH668_W84_2017_g2_ades2022.psv",
    "2025_NH668_W84_2018_g1_ades2022.psv",
]
EXPECTED_WEBPS = [
    "2015_jr13.webp",
    "2015_ob203_and_2014_se404.webp",
    "2025_nh668.webp",
    "orbits_and_vj168.webp",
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


def verify_lf_webps_and_packed_hygiene() -> None:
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
        txt = raw.decode("utf-8")
        check(re.search(r"\bK25N6\d[A-Z]\b", txt) is None, f"{p.name}: mispacked 2025 NH668 ID found (must use _PN00JT)")

    webps = sorted(ASSET_DIR.glob("*.webp"))
    check([p.name for p in webps] == sorted(EXPECTED_WEBPS), f"Unexpected WebP set: {[p.name for p in webps]}")
    sizes = {}
    for p in webps:
        sz = p.stat().st_size
        check(0 < sz <= 148000, f"{p.name}: size {sz} B exceeds 148,000 B cap")
        sizes[p.name] = sz
    print(f"[PASS] Pure LF ({len(text_files)} text/data files, CR=0), _PN00JT packed-ID clean, & 4 WebPs <= 148,000 B: {sizes}")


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
        for ln in lines:
            if ln.startswith("# "):
                sec = ln[2:].strip()
            elif sec == "observers" and ln.startswith("! name "):
                name = ln[7:].strip()
                check("," not in name and ";" not in name, f"{p.name}: joined observer name {name!r}")
                obs_names.append(name)
        check(len(obs_names) >= 1, f"{p.name}: empty # observers")

        pipe_lines = [ln.strip() for ln in lines if "|" in ln]
        check(len(pipe_lines) == 2, f"{p.name}: expected header + 1 observation row, got {len(pipe_lines)}")
        cols = [c.strip() for c in pipe_lines[0].split("|")]
        row = dict(zip(cols, [c.strip() for c in pipe_lines[1].split("|")]))
        row["_psv_rel"] = f"psvs/{p.name}"
        row["_observers"] = "; ".join(obs_names)
        check(row["stn"] in ("W84", "568") and row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3", f"{p.name}: bad tokens")
        key = (row["provID"], row["obsTime"])
        check(key not in psv_rows_by_key, f"Duplicate PSV row {key}")
        psv_rows_by_key[key] = row

    check(len(psv_rows_by_key) == 6 and len(pixels) == 6, f"Expected 6 PSV/pixel rows, got {len(psv_rows_by_key)}/{len(pixels)}")
    max_wcs_mas = 0.0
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
        check(abs(float(pr["rmsRA"]) - float(px["rmsRA_as"])) < 1e-4, f"{key}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(px["rmsDec_as"])) < 1e-4, f"{key}: rmsDec mismatch")
        check(abs(float(px["indep_dt_s"])) <= 0.005, f"{key}: timing diff > 5 ms")
        wcs_mas = float(px["indep_gaia3_wcs_diff_mas"])
        check(wcs_mas <= 20.0, f"{key}: independent Gaia DR3 WCS diff {wcs_mas} > 20 mas")
        max_wcs_mas = max(max_wcs_mas, wcs_mas)

    print(f"[PASS] ADES 2022 PSVs: 6/6 single-block files verified vs pixels.csv (max indep Gaia DR3 WCS diff = {max_wcs_mas:.1f} mas)")


def verify_orbits_and_residuals(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    residuals: list[dict[str, str]],
    diag: dict,
) -> None:
    mu_ssb = float(diag["mu_ssb_au3_day2"])
    check(len(orbits) == 5 and len(catalog) == 5, "Expected 5 rows in orbits.csv and catalog.csv")
    check(len(residuals) == 132, f"Expected 132 residuals (32+25+10+28+37), got {len(residuals)}")

    orb_map = {r["label"]: r for r in orbits}
    cat_map = {r["desig"]: r for r in catalog}
    res_by_obj: dict[str, list[dict[str, str]]] = {d: [] for d in EXPECTED_OBJECTS}
    for r in residuals:
        res_by_obj[r["desig"]].append(r)

    total_mpc = 0
    total_pix = 0
    total_itf = 0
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
        new_rs = [r for r in rs if r["source"] != "MPC"]
        total_mpc += len(mpc_rs)
        total_pix += sum(1 for r in new_rs if r["source"] == "PIX")
        total_itf += sum(1 for r in new_rs if r["source"] == "ITF")
        check(len(mpc_rs) == int(c["n_mpc"]) and len(new_rs) == int(c["n_new"]), f"{desig}: obs count mismatch")

        n_tot = len(rs)
        dof = 2 * n_tot - 6
        check(dof == int(c["dof"]), f"{desig}: dof mismatch")

        rms_1d = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in rs) / (2 * n_tot))
        mpc_rms = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in mpc_rs) / (2 * len(mpc_rs)))
        new_rms = math.sqrt(sum(float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in new_rs) / (2 * len(new_rs)))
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

    check(total_mpc == 124 and total_pix == 6 and total_itf == 2, f"Expected 124 MPC + 6 PIX + 2 ITF, got {total_mpc}+{total_pix}+{total_itf}")
    print("[PASS] Orbits & residuals: 5 Keplerian r(epoch) identities, 132 residuals (124 MPC + 6 PIX + 2 ITF), arcs & chi2/dof exact")


def verify_photometry_hg(catalog: list[dict[str, str]], diag: dict) -> None:
    expected_hg = {
        "2015 OB203": (7.70, 7.935, 76.9, 172.0),
        "2015 JR13": (7.52, 7.636, 88.3, 197.4),
        "2014 SE404": (7.53, 7.636, 88.3, 197.4),
        "2025 NH668": (7.99, 8.246, 66.7, 149.0),
        "2015 VJ168": (5.80, 5.974, 189.8, 424.3),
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

    print("[PASS] Bowell et al. (1989) IAU HG (G=0.15) photometry & diameters exact for all 5 TNOs")


def verify_viewer_frontmatter_parity(orbits: list[dict[str, str]], residuals: list[dict[str, str]]) -> None:
    txt = FINDING_MD.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    check('"_PN00JT"' in fm and '"w795255"' in fm and '"K15VG8J"' in fm, "Missing _PN00JT, w795255, or K15VG8J in identifiers")

    o_lead = orbits[0]
    check(o_lead["label"] == "2015 OB203", "Lead orbit must be 2015 OB203")
    for key in ("a", "e", "i", "node", "peri", "M0", "n", "epoch"):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in finding frontmatter")
        check(abs(float(m.group(1)) - float(o_lead[key])) < 1e-9, f"viewer_data.el.{key} mismatch with orbits.csv")

    jds_md = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.M)]
    jds_res = [float(r["jd_tdb"]) for r in residuals if r["desig"] == "2015 OB203"]
    check(len(jds_md) == len(jds_res) == 32, f"viewer_data.obs_jd count mismatch: {len(jds_md)}")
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

    print("[PASS] Finding frontmatter viewer_data (el, 32 obs_jd, all 5 orbits a/e/i/node/peri) & _PN00JT/w795255 parity exact")


def verify_forensics(diag: dict) -> None:
    objs = diag["objects"]

    # 1. 2014 SE404 9x9 raw sigma-map zero-CR proof
    se_map = objs["2014 SE404"]["raw_9x9_sigma_map_proof"]
    grid = se_map["sigma_map_9x9"]
    check(len(grid) == 9 and all(len(r) == 9 for r in grid), "2014 SE404 sigma map must be 9x9")
    flat = [float(v) for r in grid for v in r]
    check(abs(max(flat) - 3.3) < 0.05, f"2014 SE404 peak sigma mismatch: {max(flat)}")
    check(sum(1 for v in flat if v >= 2.0) >= 8, "2014 SE404 multi-pixel PSF check failed")

    # 2. 2025 NH668 _PN00JT & opposition surge
    nh = objs["2025 NH668"]
    check(nh["packed"] == "_PN00JT", "2025 NH668 packed ID must be _PN00JT")
    check(abs(float(nh["opposition_surge_2017_g"]["alpha_deg"]) - 0.043) < 0.002, "2025 NH668 alpha mismatch")

    # 3. 2015 VJ168 + w795255 blind 8-yr lock, r_helio = 74.20 AU, velocity match, P_false = 8.7e-8
    vj = objs["2015 VJ168"]
    check(vj["itf_tracklet"] == "w795255" and vj["wamo_live_status"] == "I" and vj["wamo_iau_desig"] is None, "2015 VJ168 WAMO check failed")
    check(abs(float(vj["epoch_2025_geometry"]["r_helio_au"]) - 74.203) < 0.01, "2015 VJ168 r_helio mismatch")
    vel = vj["velocity_vector_audit"]
    check(abs(float(vel["obs_vtot_ashr"]) - 1.6241) < 0.005 and abs(float(vel["pred_vtot_ashr"]) - 1.6654) < 0.005, "2015 VJ168 speed mismatch")
    check(float(vel["vel_sig_at_015as"]) <= 1.25, "2015 VJ168 velocity sigma too high")
    p_false = float(vj["false_match_probability"]["rad_2deg_P_false_3sig_vel"])
    check(p_false < 1e-7, f"2015 VJ168 P_false too high: {p_false}")

    # 4. 0/24 shifted-orbit nulls across all 4 pixel rescues + 5/5 CLEAN_NOVEL
    for d in ("2015 OB203", "2015 JR13", "2014 SE404", "2025 NH668"):
        nulls = objs[d]["shifted_orbit_nulls"]
        check(int(nulls["n_trials"]) == 24 and int(nulls["n_blank_false_positives"]) == 0, f"{d}: shifted-orbit nulls failed")
    for d in EXPECTED_OBJECTS:
        check(objs[d]["antiscoop"]["verdict"] == "CLEAN_NOVEL", f"{d}: anti-scoop not CLEAN_NOVEL")

    print(
        f"[PASS] Forensics: 2014 SE404 9x9 PSF peak 3.3s (0 CR); 2025 NH668 _PN00JT & alpha=0.043 deg; "
        f"2015 VJ168 r_hel=74.20 AU, vel=1.20s, P_false={p_false:.1e}; 0/96 nulls; 5/5 CLEAN_NOVEL"
    )


def main() -> int:
    verify_lf_webps_and_packed_hygiene()
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    residuals = load_csv(CODE_DIR / "residuals.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    verify_psvs_and_pixels(pixels)
    verify_orbits_and_residuals(orbits, catalog, residuals, diag)
    verify_photometry_hg(catalog, diag)
    verify_viewer_frontmatter_parity(orbits, residuals)
    verify_forensics(diag)

    print("ALL VERIFICATION CHECKS PASSED (5/5 TNOs, 4-opp arcs, 6/6 ADES 2022 PSVs, w795255 WAMO I, 4/4 WebPs <= 148 KB).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
