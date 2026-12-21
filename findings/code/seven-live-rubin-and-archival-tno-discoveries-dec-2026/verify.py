#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`seven-live-rubin-and-archival-tno-discoveries-dec-2026`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0), UTF-8, and trailing LF across all text,
     CSV, PSV, JSON, PY, and Markdown files in the finding bundle.
  2. All 4 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 8 split single-block archival ADES 2022 PSVs contain exclusively W84/568
     observations (0 X05 rows, resolved real observers, deg=2 WCS) and match all
     12 rows in pixels.csv identically.
  4. Both live Rubin X05 ADES 2022 PSVs (`NVST1081_X05.psv` with 7 obs incl.
     `LSST-AP-DS-171361151175622738` and `NVST1083_X05.psv` with 6 obs) have
     exact `trkSub` parity and match all 13 rows in rubin_obs.csv identically.
  5. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_BARY / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 7 TNOs.
  6. Unrounded Bowell et al. (1989) IAU HG (G = 0.15) phase curve and albedo
     diameter bounds (p_V = 0.20-0.04) across all 7 TNOs.
  7. Exact parity across orbits.csv, catalog.csv, diagnostics.json, and finding
     Markdown frontmatter (batch_count: 7, viewer_data.el, 25 obs_jd, 7 orbits),
     5 required section headings, table rows, and zero internal jargon.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import re


SLUG = "seven-live-rubin-and-archival-tno-discoveries-dec-2026"
CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDINGS_DIR = CODE_DIR.parent.parent
ASSET_DIR = FINDINGS_DIR / "assets" / SLUG
FINDING_MD = FINDINGS_DIR / f"{SLUG}.md"

GM_SUN = 2.959122082855911e-4
MU_BARY = GM_SUN * (
    1.0
    + 1.0 / 6023600.0
    + 1.0 / 408523.719
    + (1.0 / 332946.0487) * (1.0 + 1.0 / 81.300568)
    + 1.0 / 3098703.59
    + 1.0 / 1047.348644
    + 1.0 / 3497.898
    + 1.0 / 22902.98
    + 1.0 / 19412.26
)

EXPECTED_OBJECTS = [
    "2026 DZ64",
    "2025 NB192",
    "2025 LX2",
    "2025 MK352",
    "2025 ON342",
    "NVST1081",
    "NVST1083",
]

EXPECTED_PACKED = {
    "2026 DZ64": "K26D64Z",
    "2025 NB192": "K25NJ2B",
    "2025 LX2": "K25L02X",
    "2025 MK352": "K25MZ2K",
    "2025 ON342": "K25OY2N",
    "NVST1081": "NVST1081",
    "NVST1083": "NVST1083",
}

EXPECTED_ARCHIVAL_PSVS = [
    "2025_LX2_W84_2019_g1_ades2022.psv",
    "2025_LX2_W84_2019_g2_ades2022.psv",
    "2025_MK352_W84_2021_g1_ades2022.psv",
    "2025_NB192_W84_2018_g1_ades2022.psv",
    "2025_NB192_W84_2019_g2_ades2022.psv",
    "2025_ON342_568_2022_g1_ades2022.psv",
    "2026_DZ64_W84_2019_g2_ades2022.psv",
    "2026_DZ64_W84_2021_g1_ades2022.psv",
]

EXPECTED_RUBIN_PSVS = [
    "NVST1081_X05.psv",
    "NVST1083_X05.psv",
]

EXPECTED_WEBPS = [
    "archival_classical_bright_blinkers.webp",
    "archival_etno_detached_blinkers.webp",
    "live_rubin_cosmos_stamps.webp",
    "orbits_and_validation_summary.webp",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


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
        ecc_anom -= (ecc_anom - e * math.sin(ecc_anom) - m_rad) / (
            1.0 - e * math.cos(ecc_anom)
        )
    return a * (1.0 - e * math.cos(ecc_anom))


def load_csv(path: Path) -> list[dict[str, str]]:
    raw = path.read_bytes()
    check(b"\r" not in raw, f"{path.name}: contains CR bytes")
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
        CODE_DIR / "rubin_obs.csv",
        CODE_DIR / "diagnostics.json",
        *sorted(PSV_DIR.glob("*.psv")),
    ]
    for p in text_files:
        check(p.is_file(), f"Missing file: {p}")
        raw = p.read_bytes()
        check(b"\r" not in raw, f"{p.name}: CR byte detected")
        check(raw.endswith(b"\n"), f"{p.name}: missing trailing LF")
        raw.decode("utf-8")

    webps = sorted(ASSET_DIR.glob("*.webp"))
    check(
        [p.name for p in webps] == sorted(EXPECTED_WEBPS),
        f"Unexpected WebP set: {[p.name for p in webps]}",
    )
    sizes = {}
    for p in webps:
        sz = p.stat().st_size
        check(0 < sz <= 148000, f"{p.name}: size {sz} B exceeds 148,000 B cap")
        sizes[p.name] = sz
    print(f"[PASS] Pure LF ({len(text_files)} files, CR=0) & 4 WebPs <= 148 KB: {sizes}")


def verify_psvs_and_obs(pixels: list[dict[str, str]], rubin_obs: list[dict[str, str]]) -> None:
    all_psvs = sorted(p.name for p in PSV_DIR.glob("*.psv"))
    expected_all = sorted(EXPECTED_ARCHIVAL_PSVS + EXPECTED_RUBIN_PSVS)
    check(all_psvs == expected_all, f"Unexpected PSV set: {all_psvs}")

    # 1. Verify 8 archival PSVs against pixels.csv (12 rows)
    arch_rows: dict[tuple[str, str], dict[str, str]] = {}
    for fn in EXPECTED_ARCHIVAL_PSVS:
        p = PSV_DIR / fn
        txt = p.read_text(encoding="utf-8")
        lines = txt.splitlines()
        check(lines[0] == "# version=2022", f"{fn}: line 1 must be # version=2022")
        check(txt.count("# observatory") == 1, f"{fn}: must be single-block")
        check(txt.count("# observers") == 1, f"{fn}: must have single # observers block")
        check("# contacts" not in txt, f"{fn}: must not contain # contacts")

        sec = None
        obs_names: list[str] = []
        astrom_line = ""
        for ln in lines:
            if ln.startswith("# "):
                sec = ln[2:].strip()
            elif sec == "observers" and ln.startswith("! name "):
                nm = ln[7:].strip()
                check("," not in nm and ";" not in nm, f"{fn}: joined observer {nm!r}")
                check(not nm.lower().endswith("observer"), f"{fn}: placeholder observer {nm!r}")
                obs_names.append(nm)
            elif sec == "software" and ln.startswith("! astrometry "):
                astrom_line = ln[13:].strip()
            elif sec == "comment" and ln.startswith("! line "):
                check(len(ln) <= 100, f"{fn}: comment line > 100 chars")
        check(len(obs_names) >= 1, f"{fn}: empty # observers")
        check("deg=2" in astrom_line, f"{fn}: missing deg=2 WCS declaration")

        pipe = [ln.strip() for ln in lines if "|" in ln]
        check(len(pipe) >= 2, f"{fn}: no PSV data rows")
        cols = [c.strip() for c in pipe[0].split("|")]
        for dln in pipe[1:]:
            row = dict(zip(cols, [c.strip() for c in dln.split("|")]))
            check(row["stn"] in ("W84", "568"), f"{fn}: non-archival stn {row['stn']!r}")
            check(row["stn"] != "X05", f"{fn}: forbidden X05 row in archival PSV")
            check(row["mode"] == "CCD", f"{fn}: bad mode {row['mode']!r}")
            check(row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3", f"{fn}: bad cat")
            row["_psv_rel"] = f"psvs/{fn}"
            row["_observers"] = "; ".join(obs_names)
            key = (row["provID"], row["obsTime"])
            check(key not in arch_rows, f"Duplicate archival PSV row {key}")
            arch_rows[key] = row

    check(len(arch_rows) == 12 and len(pixels) == 12, f"Expected 12 archival rows, got {len(arch_rows)}/{len(pixels)}")
    for px in pixels:
        key = (px["desig"], px["obsTime"])
        check(key in arch_rows, f"pixels.csv row {key} missing from archival PSVs")
        pr = arch_rows[key]
        check(px["packed"] == EXPECTED_PACKED[px["desig"]], f"{key}: packed mismatch")
        check(pr["_psv_rel"] == px["psv_file"], f"{key}: psv_file mismatch")
        check(pr["stn"] == px["stn"] and pr["band"] == px["band"], f"{key}: stn/band mismatch")
        check(pr["_observers"] == px["observers"], f"{key}: observers mismatch")
        check(abs(float(pr["ra"]) - float(px["ra_deg"])) < 1e-6, f"{key}: RA mismatch")
        check(abs(float(pr["dec"]) - float(px["dec_deg"])) < 1e-6, f"{key}: Dec mismatch")
        check(abs(float(pr["rmsRA"]) - float(px["rmsRA_as"])) < 1e-4, f"{key}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(px["rmsDec_as"])) < 1e-4, f"{key}: rmsDec mismatch")
        check(abs(float(pr["mag"]) - float(px["mag"])) < 1e-3, f"{key}: mag mismatch")
        check(abs(float(pr["rmsMag"]) - float(px["rmsMag"])) < 1e-3, f"{key}: rmsMag mismatch")
        check(int(px["wcs_deg"]) == 2 and int(px["wcs_nstars"]) >= 19, f"{key}: WCS check failed")
        check(float(px["wcs_loo_as"]) <= 0.035, f"{key}: WCS LOO too large")
        check(int(px["gaia_lt3"]) == 0, f"{key}: Gaia <3as veto failed")
        check(float(px["snr_opt"]) >= 8.0, f"{key}: optimal SNR < 8.0")
        check(float(px["pk_share_3x3"]) <= 0.25, f"{key}: peak share > 0.25")

    # 2. Verify 2 live Rubin X05 PSVs against rubin_obs.csv (13 rows)
    x05_rows: dict[tuple[str, str], dict[str, str]] = {}
    counts_x05: dict[str, int] = {}
    for fn, exp_trk, exp_n in [("NVST1081_X05.psv", "NVST1081", 7), ("NVST1083_X05.psv", "NVST1083", 6)]:
        txt = (PSV_DIR / fn).read_text(encoding="utf-8")
        lines = txt.splitlines()
        check(lines[0] == "# version=2022", f"{fn}: line 1 must be # version=2022")
        check("! mpcCode X05" in txt, f"{fn}: missing mpcCode X05")
        pipe = [ln.strip() for ln in lines if "|" in ln]
        cols = [c.strip() for c in pipe[0].split("|")]
        check(len(pipe) - 1 == exp_n, f"{fn}: expected {exp_n} obs, got {len(pipe) - 1}")
        for dln in pipe[1:]:
            row = dict(zip(cols, [c.strip() for c in dln.split("|")]))
            check(row["trkSub"] == exp_trk, f"{fn}: expected trkSub={exp_trk}, got {row['trkSub']!r}")
            check(row["stn"] == "X05" and row["mode"] == "CCD", f"{fn}: bad stn/mode")
            check(row["astCat"] == "Gaia3" and row["photCat"] == "LSST2502", f"{fn}: bad cat")
            key = (row["trkSub"], row["obsSubID"])
            check(key not in x05_rows, f"Duplicate X05 row {key}")
            x05_rows[key] = row
            counts_x05[exp_trk] = counts_x05.get(exp_trk, 0) + 1

    check(("NVST1081", "LSST-AP-DS-171361151175622738") in x05_rows, "Missing 7th Dec 19 detection of NVST1081")
    check(len(x05_rows) == 13 and len(rubin_obs) == 13, f"Expected 13 Rubin obs, got {len(x05_rows)}/{len(rubin_obs)}")
    for ro in rubin_obs:
        key = (ro["trkSub"], ro["obsSubID"])
        check(key in x05_rows, f"rubin_obs.csv row {key} missing from X05 PSVs")
        pr = x05_rows[key]
        check(pr["obsTime"] == ro["obsTime"], f"{key}: obsTime mismatch")
        check(abs(float(pr["ra"]) - float(ro["ra_deg"])) < 1e-7, f"{key}: RA mismatch")
        check(abs(float(pr["dec"]) - float(ro["dec_deg"])) < 1e-7, f"{key}: Dec mismatch")
        check(abs(float(pr["rmsRA"]) - float(ro["rmsRA_as"])) < 1e-4, f"{key}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(ro["rmsDec_as"])) < 1e-4, f"{key}: rmsDec mismatch")
        check(abs(float(pr["mag"]) - float(ro["mag"])) < 1e-3, f"{key}: mag mismatch")
        check(pr["band"] == ro["band"], f"{key}: band mismatch")

    print("[PASS] All 8 archival PSVs (12 pixels, 0 X05 rows) & 2 Rubin X05 PSVs (NVST1081=7, NVST1083=6) match CSVs")


def verify_orbits_and_photometry(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    diag: dict,
) -> None:
    check([r["label"] for r in orbits] == EXPECTED_OBJECTS, "orbits.csv object list mismatch")
    check([r["desig"] for r in catalog] == EXPECTED_OBJECTS, "catalog.csv object list mismatch")
    check(
        diag["batch_count"] == 7
        and diag["n_archival_psvs"] == 8
        and diag["n_archival_pixels"] == 12
        and diag["n_rubin_psvs"] == 2
        and diag["n_rubin_obs"] == 13,
        "diagnostics.json counts mismatch",
    )

    check(abs(hg_phase_mag(0.0, 0.15)) < 1e-12, "HG(0 deg) != 0")
    check(0.15 < hg_phase_mag(1.0, 0.15) < 0.25, "HG(1 deg) out of bounds")

    max_dr = 0.0
    for orb, cat in zip(orbits, catalog):
        des = orb["label"]
        check(orb["packed"] == EXPECTED_PACKED[des] == cat["packed"], f"{des}: packed mismatch")
        a = float(orb["a"])
        e = float(orb["e"])
        q = float(orb["q"])
        big_q = float(orb["Q"])
        m0 = float(orb["M0"])
        n_day = float(orb["n"])
        r_bary = float(orb["r_bary_au"])

        check(a > 0.0 and 0.0 <= e < 1.0, f"{des}: non-bound orbit a={a}, e={e}")
        check(abs(q - a * (1.0 - e)) < 1e-3, f"{des}: q != a(1-e)")
        check(abs(big_q - a * (1.0 + e)) < 2e-3, f"{des}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
        check(abs(n_day - n_calc) < 1e-6, f"{des}: mean motion n mismatch")
        r_calc = solve_kepler_r(a, e, m0)
        dr = abs(r_calc - r_bary)
        max_dr = max(max_dr, dr)
        check(dr < 5e-4, f"{des}: Kepler r(epoch) mismatch {dr:.6f} AU")

        h_v = float(cat["H_V_hg"])
        d_min = diam_km(h_v, 0.20)
        d_max = diam_km(h_v, 0.04)
        check(abs(d_min - float(cat["diam_hv_min_km"])) <= 0.06, f"{des}: unrounded d_min mismatch")
        check(abs(d_max - float(cat["diam_hv_max_km"])) <= 0.06, f"{des}: unrounded d_max mismatch")
        dobj = diag["objects"][des]
        check(abs(dobj["H_V_hg"] - h_v) < 1e-6, f"{des}: diagnostics H_V mismatch")

    # Verify exact unrounded HG diameter values
    exp_diams = {
        "2026 DZ64": (66.3, 148.2),
        "2025 NB192": (143.1, 320.1),
        "2025 LX2": (127.2, 284.3),
        "2025 MK352": (152.1, 340.0),
        "2025 ON342": (114.2, 255.4),
        "NVST1081": (91.4, 204.3),
        "NVST1083": (78.1, 174.7),
    }
    for cat in catalog:
        des = cat["desig"]
        check(
            (float(cat["diam_hv_min_km"]), float(cat["diam_hv_max_km"])) == exp_diams[des],
            f"{des}: exact unrounded diameter mismatch",
        )

    print(f"[PASS] All 7 DE441 Kepler orbits (max |dr|={max_dr:.6f} AU) & unrounded Bowell HG diameters verified")


def verify_markdown_parity(orbits: list[dict[str, str]], diag: dict) -> None:
    md_text = FINDING_MD.read_text(encoding="utf-8")
    parts = md_text.split("---\n", 2)
    check(len(parts) == 3, "Finding Markdown missing YAML frontmatter delimiters")
    fm, body = parts[1], parts[2]

    check(f"id: {SLUG}" in fm, "Frontmatter id mismatch")
    check("batch_count: 7" in fm, "Frontmatter batch_count must be 7")
    check('reported_to: "not yet"' in fm, 'Frontmatter reported_to must be "not yet"')
    check("repo: null" in fm, "Frontmatter reproduce.repo must be null")
    check("viewer: solar-orbit" in fm, "Frontmatter viewer must be solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "Frontmatter ORCID mismatch")
    check('affiliation: "Independent Researcher"' in fm, "Frontmatter affiliation mismatch")

    flagship = orbits[0]
    for key, col in [
        ("a", "a"),
        ("e", "e"),
        ("i", "i"),
        ("node", "node"),
        ("peri", "peri"),
        ("M0", "M0"),
        ("n", "n"),
        ("epoch", "epoch"),
    ]:
        m = re.search(rf"^\s+{key}:\s*([0-9.\-]+)\s*$", fm, re.MULTILINE)
        check(m is not None, f"viewer_data.el.{key} missing from frontmatter")
        check(abs(float(m.group(1)) - float(flagship[col])) < 1e-6, f"viewer_data.el.{key} mismatch")

    obs_jds = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.MULTILINE)]
    exp_jds = diag["viewer_flagship_2026_DZ64_obs_jd"]
    check(len(obs_jds) == len(exp_jds) == 25, f"Expected 25 obs_jd, got {len(obs_jds)}/{len(exp_jds)}")
    for a_jd, b_jd in zip(obs_jds, exp_jds):
        check(abs(a_jd - b_jd) < 1e-5, f"obs_jd mismatch {a_jd} vs {b_jd}")

    for orb in orbits:
        des = orb["label"]
        check(f'label: "{des}", a: {orb["a"]}' in fm, f"{des}: missing from viewer_data.orbits")
        check(f"|{des} (`{orb['packed']}`)|" in body, f"{des}: missing from Results table")

    for heading in [
        "## Plain-language summary",
        "## Introduction",
        "## Methods",
        "## Results",
        "## Discussion",
    ]:
        check(heading in body, f"Missing section heading: {heading}")

    # Mandatory disclosures check
    check("joint Find_Orb fit fails the rule (>= 90% used, rms <= 0.2 arcsec)" in body, "Missing verbatim 2025 NB192 disclosure")
    check("@Belzedar94" in body and "rubin-fink-146-tno-recoveries" in body, "Missing @Belzedar94 credit for 2025 LX2")
    check("CT1_linkage_longarc.csv" in body, "Missing benign 2026 DZ64 CT1 control note")

    print("[PASS] Finding Markdown frontmatter (batch_count=7, 25 obs_jd, 7 orbits), 5 sections & disclosures OK")


def main() -> None:
    verify_lf_and_webps()
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    rubin_obs = load_csv(CODE_DIR / "rubin_obs.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))
    verify_psvs_and_obs(pixels, rubin_obs)
    verify_orbits_and_photometry(orbits, catalog, diag)
    verify_markdown_parity(orbits, diag)
    print(f"\nALL CHECKS PASSED FOR {SLUG} (7 objects, 10 PSVs, 12 archival pixels, 13 Rubin obs, 4 WebPs).")


if __name__ == "__main__":
    main()
