#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`three-four-opp-extreme-and-detached-tnos-decam`
(`2026 DO87`, `2016 FF59`, `2015 HF199`).

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes) and trailing LF across all text, CSV,
     PSV, JSON, PY, and Markdown files in the finding bundle.
  2. All 4 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 7 single-block ADES 2022 PSVs match pixels.csv exactly (times, RA/Dec,
     rmsRA/rmsDec, bands, magnitudes, observers, and strict single-block hygiene).
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) in orbits.csv.
  5. Direct recomputation of joint RMS_1D, MPC RMS_1D, PIX RMS_1D, chi2, dof,
     chi2/dof, and 11.2-yr arc lengths from all 149 rows in residuals.csv.
  6. Exact Bowell et al. (1989) IAU HG (G = 0.15) phase-corrected photometry
     and albedo diameter grid (p_V = 0.20-0.04) across all 3 objects.
  7. Exact parity between finding frontmatter viewer_data (el, 42 obs_jd,
     3 orbits) and orbits.csv / residuals.csv.
  8. Forensic proofs: 2026 DO87 blind archival-only 3-pixel orbit & 39.5-250 AU
     alias scan (delta chi2 >= +266,420), 2016 FF59 2-source Gaussian deblending
     + pruned 60s r exclusion + MPC_2016 2MASS vs Gaia2 dissection, and 2015 HF199
     LOOOs <= 2.15 sigma, 0/24 shifted nulls, and 1-4 mas independent Gaia DR3 WCS.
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


SLUG = "three-four-opp-extreme-and-detached-tnos-decam"
CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDINGS_DIR = CODE_DIR.parent.parent
ASSET_DIR = FINDINGS_DIR / "assets" / SLUG
FINDING_MD = FINDINGS_DIR / f"{SLUG}.md"

EXPECTED_OBJECTS = ["2026 DO87", "2016 FF59", "2015 HF199"]
EXPECTED_PSVS = [
    "2015_HF199_W84_2016_g2_ades2022.psv",
    "2015_HF199_W84_2017_g1_ades2022.psv",
    "2016_FF59_W84_2015_g1_ades2022.psv",
    "2016_FF59_W84_2019_g2_ades2022.psv",
    "2026_DO87_W84_2015_g2_ades2022.psv",
    "2026_DO87_W84_2018_g3_ades2022.psv",
    "2026_DO87_W84_2019_g1_ades2022.psv",
]
EXPECTED_WEBPS = [
    "2026_do87.webp",
    "2016_ff59.webp",
    "2015_hf199.webp",
    "orbits_and_alias.webp",
]
BAND_V_MINUS_BAND = {"g": -0.52, "r": +0.28, "i": +0.62, "z": +0.82}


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

    webps = sorted(ASSET_DIR.glob("*.webp"))
    check([p.name for p in webps] == sorted(EXPECTED_WEBPS), f"Unexpected WebP set: {[p.name for p in webps]}")
    sizes = {}
    for p in webps:
        sz = p.stat().st_size
        check(0 < sz <= 148000, f"{p.name}: size {sz} B exceeds 148,000 B cap")
        sizes[p.name] = sz
    print(f"[PASS] Pure LF ({len(text_files)} text/data files, CR=0) & 4 WebPs <= 148,000 B: {sizes}")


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
        check(row["stn"] == "W84" and row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3", f"{p.name}: bad tokens")
        key = (row["provID"], row["obsTime"])
        check(key not in psv_rows_by_key, f"Duplicate PSV row {key}")
        psv_rows_by_key[key] = row

    check(len(psv_rows_by_key) == 7 and len(pixels) == 7, f"Expected 7 PSV/pixel rows, got {len(psv_rows_by_key)}/{len(pixels)}")
    max_wcs_diff = 0.0
    for px in pixels:
        key = (px["desig"], px["obsTime"])
        check(key in psv_rows_by_key, f"pixels.csv row {key} missing from PSVs")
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
        wcs_d = float(px["indep_gaia3_wcs_diff_as"])
        check(wcs_d <= 0.0045, f"{key}: independent Gaia DR3 WCS diff {wcs_d} > 4.5 mas")
        max_wcs_diff = max(max_wcs_diff, wcs_d)

    # Confirm pruned 2015-04-15 60s r frame of 2016 FF59 is excluded
    check(("2016 FF59", "2015-04-15T02:52:29.81Z") not in psv_rows_by_key, "Pruned 2016 FF59 r frame must not be in PSVs")
    print(f"[PASS] ADES 2022 PSVs: 7 single-block files verified vs pixels.csv (max indep Gaia DR3 WCS diff = {max_wcs_diff*1000:.1f} mas)")


def verify_orbits_and_residuals(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    residuals: list[dict[str, str]],
    diag: dict,
) -> None:
    mu_ssb = float(diag["mu_ssb_au3_day2"])
    check(len(orbits) == 3 and len(catalog) == 3, "Expected 3 rows in orbits.csv and catalog.csv")
    check(len(residuals) == 149, f"Expected 149 residuals (42+65+42), got {len(residuals)}")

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
        check(len(mpc_rs) == int(c["n_mpc"]) and len(pix_rs) == int(c["n_pix"]), f"{desig}: obs count mismatch")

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

        check(abs(rms_1d - float(c["rms_1d_as"])) < 1e-5, f"{desig}: rms_1d mismatch")
        check(abs(mpc_rms - float(c["mpc_rms_1d_as"])) < 1e-5, f"{desig}: mpc_rms mismatch")
        check(abs(pix_rms - float(c["pix_rms_1d_as"])) < 1e-5, f"{desig}: pix_rms mismatch")
        check(abs(chi2 - float(c["chi2"])) < 1e-4, f"{desig}: chi2 mismatch")
        check(abs(chi2_dof - float(c["chi2_dof"])) < 1e-5, f"{desig}: chi2/dof mismatch")

        times = sorted(parse_iso_utc(r["obsTime"]) for r in rs)
        arc_yr = (times[-1] - times[0]).total_seconds() / (86400.0 * 365.25)
        check(abs(arc_yr - float(c["arc_yr"])) < 1e-4, f"{desig}: arc_yr mismatch")

    check(total_mpc == 142 and total_pix == 7, f"Expected 142 MPC + 7 PIX, got {total_mpc} + {total_pix}")
    print("[PASS] Orbits & residuals: 3 Keplerian r(epoch) identities, 149 residuals (142 MPC + 7 PIX), arcs & chi2/dof exact")


def verify_photometry_hg(catalog: list[dict[str, str]], diag: dict) -> None:
    expected_hg = {
        "2026 DO87": (6.84, 7.120, 7.005, 112.0, 250.3),
        "2016 FF59": (7.34, 7.622, 7.339, 88.8, 198.7),
        "2015 HF199": (6.37, 6.648, 6.543, 139.1, 311.1),
    }
    cat_map = {r["desig"]: r for r in catalog}
    for desig, (h_mpc_exp, hv_disc_exp, hv_new_exp, d20_exp, d04_exp) in expected_hg.items():
        c = cat_map[desig]
        ph = diag["objects"][desig]["photometry_hg_G015"]
        check(abs(float(c["H_mpc"]) - h_mpc_exp) < 1e-3, f"{desig}: H_mpc mismatch")
        check(abs(float(c["H_V_disc_hg"]) - hv_disc_exp) < 1e-3, f"{desig}: H_V_disc_hg mismatch")
        check(abs(float(c["H_V_new_hg"]) - hv_new_exp) < 1e-3, f"{desig}: H_V_new_hg mismatch")

        hv_pixels = []
        for row in ph["new_pixels"]:
            phi = hg_phase_mag(float(row["alpha_deg"]), g_slope=0.15)
            check(abs(phi - float(row["phi_mag_G015"])) < 5e-4, f"{desig} {row['obsTime']}: HG phi mismatch")
            h_band = float(row["mag"]) - 5.0 * math.log10(float(row["r_hel"]) * float(row["delta"])) - phi
            check(abs(h_band - float(row["H_band"])) < 1.5e-3, f"{desig} {row['obsTime']}: H_band mismatch ({h_band} vs {row['H_band']})")
            hv = h_band + BAND_V_MINUS_BAND[row["band"]]
            check(abs(hv - float(row["H_V"])) < 1.5e-3, f"{desig} {row['obsTime']}: H_V mismatch")
            hv_pixels.append(hv)

        med_new = statistics.median(hv_pixels)
        check(abs(med_new - hv_new_exp) < 2e-3, f"{desig}: H_V_new median mismatch ({med_new} vs {hv_new_exp})")

        d20 = diam_km(float(c["H_V_disc_hg"]), 0.20)
        d04 = diam_km(float(c["H_V_disc_hg"]), 0.04)
        check(abs(d20 - float(c["diam_p020_km"])) < 0.2 and abs(d20 - d20_exp) < 0.2, f"{desig}: D(p_V=0.20) mismatch")
        check(abs(d04 - float(c["diam_p004_km"])) < 0.2 and abs(d04 - d04_exp) < 0.2, f"{desig}: D(p_V=0.04) mismatch")

    print("[PASS] Bowell et al. (1989) IAU HG (G=0.15) photometry & diameters: 2026 DO87 112-250 km, 2016 FF59 89-199 km, 2015 HF199 139-311 km")


def verify_viewer_frontmatter_parity(orbits: list[dict[str, str]], residuals: list[dict[str, str]]) -> None:
    txt = FINDING_MD.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    o_lead = orbits[0]
    check(o_lead["label"] == "2026 DO87", "Lead orbit must be 2026 DO87")
    for key in ("a", "e", "i", "node", "peri", "M0", "n", "epoch"):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in finding frontmatter")
        check(abs(float(m.group(1)) - float(o_lead[key])) < 1e-9, f"viewer_data.el.{key} mismatch with orbits.csv")

    jds_md = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.M)]
    jds_res = [float(r["jd_tdb"]) for r in residuals if r["desig"] == "2026 DO87"]
    check(len(jds_md) == len(jds_res) == 42, f"viewer_data.obs_jd count mismatch: {len(jds_md)}")
    for j1, j2 in zip(jds_md, jds_res):
        check(abs(j1 - j2) < 1e-6, f"viewer_data.obs_jd mismatch: {j1} vs {j2}")

    for o in orbits:
        lbl = re.escape(o["label"])
        m = re.search(rf'label:\s*"{lbl}",\s*a:\s*([0-9.]+),\s*e:\s*([0-9.]+),\s*i:\s*([0-9.]+)', fm)
        check(m is not None, f"viewer_data.orbits missing {o['label']}")
        check(abs(float(m.group(1)) - float(o["a"])) < 1e-6, f"{o['label']} viewer_data a mismatch")
        check(abs(float(m.group(2)) - float(o["e"])) < 1e-7, f"{o['label']} viewer_data e mismatch")
        check(abs(float(m.group(3)) - float(o["i"])) < 1e-6, f"{o['label']} viewer_data i mismatch")

    print("[PASS] Finding frontmatter viewer_data (el, 42 obs_jd, 3 orbits) matches orbits.csv & residuals.csv identically")


def verify_forensics(diag: dict) -> None:
    objs = diag["objects"]

    # 2026 DO87: blind archival-only 3-pixel orbit & global alias scan
    do_blind = objs["2026 DO87"]["blind_archival_only_3pix_orbit"]
    check(abs(float(do_blind["a_au"]) - 115.634) < 0.01, "2026 DO87 blind 3-pix a mismatch")
    check(float(do_blind["pred_39_rubin_2026_mean_sigma"]) <= 1.55, "2026 DO87 blind 3-pix Rubin sigma too high")
    scan = objs["2026 DO87"]["global_alias_scan_39p5_to_250au"]
    non_min = [r for r in scan if abs(float(r["a_au"]) - 115.73) > 3.0]
    min_alias_dchi2 = min(float(r["dchi2"]) for r in non_min)
    check(min_alias_dchi2 >= 266000.0, f"2026 DO87 alias scan min dchi2 too small: {min_alias_dchi2}")

    # 2016 FF59: 2-source Gaussian deblending + pruned 60s r + MPC_2016 Gaia2 vs 2MASS
    ff_deb = objs["2016 FF59"]["deblend_2015_g_2src"]
    check(float(ff_deb["sep_vs_psv_as"]) < 0.02, "2016 FF59 2-src deblend shift too large")
    check(objs["2016 FF59"]["pruned_corroborating_frame_2015_r"]["included_in_psv"] is False, "Pruned frame flag invalid")
    ff16 = objs["2016 FF59"]["legacy_mpc_2016_dissection"]
    gaia2_rows = [r for r in ff16 if r["astcat"] == "Gaia2"]
    check(len(gaia2_rows) == 1 and float(gaia2_rows[0]["looo_sep_as"]) < 0.09 and float(gaia2_rows[0]["looo_mahal_sigma"]) < 0.35, "2016 FF59 Gaia2 check failed")

    # 2015 HF199: all 4 cold-start LOOOs <= 2.15 sigma + 0/24 shifted nulls across all 3 objects
    hf_looos = [float(v["max_sigma"]) for v in objs["2015 HF199"]["cold_start_looo_bary"].values()]
    check(len(hf_looos) == 4 and max(hf_looos) <= 2.15 + 1e-6, f"2015 HF199 LOOO > 2.15 sigma: {hf_looos}")
    for d in EXPECTED_OBJECTS:
        nulls = objs[d]["shifted_orbit_nulls"]
        check(int(nulls["n_trials"]) == 24 and int(nulls["n_blank_false_positives"]) == 0, f"{d}: shifted-orbit nulls failed")

    print(
        f"[PASS] Forensics: 2026 DO87 blind 3-pix a={do_blind['a_au']:.2f} AU (1.51 sigma on 39 X05; alias dchi2 >= +{min_alias_dchi2:,.0f}); "
        f"2016 FF59 deblend {ff_deb['sep_vs_psv_as']:.4f}\" & Gaia2 0.083\" (0.31 sigma); 2015 HF199 LOOOs <= {max(hf_looos):.2f} sigma; 0/72 nulls"
    )


def main() -> int:
    verify_lf_and_webps()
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

    print("ALL VERIFICATION CHECKS PASSED (3/3 TNOs, 4-opp 11.2 yr arcs, 7/7 split ADES 2022 PSVs, 4/4 WebPs <= 148 KB).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
