#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`thirteen-multi-opp-archival-tno-locks-cfht-decam`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0) and trailing LF across all text, CSV, PSV,
     JSON, PY, and Markdown files in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 26 split single-block ADES 2022 PSVs contain exclusively archival
     W84/568 observations (0 X05 rows, single # observers block, exact resolved
     observer provenance) and match all 27 rows in pixels.csv identically.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_BARY / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 13 TNOs.
  5. Bowell et al. (1989) IAU HG (G = 0.15) phase curve and albedo diameter
     bounds (p_V = 0.20-0.04) across all 13 TNOs.
  6. Exact parity across orbits.csv, catalog.csv, diagnostics.json, and finding
     Markdown frontmatter (viewer_data.el, 33 obs_jd, all 13 orbits) and table.
  7. All 13 standalone blind 2026 holdouts < 1.0 sigma and cold LOOOs <= 1.90 sigma.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import re


SLUG = "thirteen-multi-opp-archival-tno-locks-cfht-decam"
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
    "2025 NN190",
    "2025 MW349",
    "2025 LW6",
    "2025 MN397",
    "2025 MW348",
    "2025 MC350",
    "2025 NE192",
    "2025 NQ192",
    "2025 NH192",
    "2025 MA388",
    "2025 NZ190",
    "2025 NN548",
    "2025 NW550",
]

EXPECTED_PACKED = {
    "2025 NN190": "K25NJ0N",
    "2025 MW349": "K25MY9W",
    "2025 LW6": "K25L06W",
    "2025 MN397": "K25Md7N",
    "2025 MW348": "K25MY8W",
    "2025 MC350": "K25MZ0C",
    "2025 NE192": "K25NJ2E",
    "2025 NQ192": "K25NJ2Q",
    "2025 NH192": "K25NJ2H",
    "2025 MA388": "K25Mc8A",
    "2025 NZ190": "K25NJ0Z",
    "2025 NN548": "K25Ns8N",
    "2025 NW550": "K25Nt0W",
}

EXPECTED_PSVS = [
    "2025_LW6_568_2005_g1_ades2022.psv",
    "2025_LW6_W84_2019_g2_ades2022.psv",
    "2025_MA388_W84_2019_g1_ades2022.psv",
    "2025_MA388_W84_2021_g2_ades2022.psv",
    "2025_MC350_W84_2019_g1_ades2022.psv",
    "2025_MN397_W84_2019_g1_ades2022.psv",
    "2025_MN397_W84_2021_g2_ades2022.psv",
    "2025_MW348_W84_2019_g2_ades2022.psv",
    "2025_MW348_W84_2021_g1_ades2022.psv",
    "2025_MW349_W84_2017_g1_ades2022.psv",
    "2025_MW349_W84_2018_g2_ades2022.psv",
    "2025_MW349_W84_2019_g3_ades2022.psv",
    "2025_NE192_W84_2018_g2_ades2022.psv",
    "2025_NE192_W84_2019_g1_ades2022.psv",
    "2025_NH192_W84_2018_g1_ades2022.psv",
    "2025_NH192_W84_2019_g2_ades2022.psv",
    "2025_NN190_W84_2019_g1_ades2022.psv",
    "2025_NN190_W84_2021_g2_ades2022.psv",
    "2025_NN548_W84_2019_g2_ades2022.psv",
    "2025_NN548_W84_2021_g1_ades2022.psv",
    "2025_NQ192_W84_2018_g1_ades2022.psv",
    "2025_NQ192_W84_2019_g2_ades2022.psv",
    "2025_NW550_568_2022_g1_ades2022.psv",
    "2025_NW550_W84_2021_g2_ades2022.psv",
    "2025_NZ190_W84_2019_g2_ades2022.psv",
    "2025_NZ190_W84_2021_g1_ades2022.psv",
]

EXPECTED_WEBPS = [
    "bright_and_high_i_blinkers.webp",
    "etnos_and_21yr_blinkers.webp",
    "orbits_and_blind2026_residuals.webp",
]

RESOLVED_OBSERVERS = {
    "2025_LW6_568_2005_g1_ades2022.psv": ["P. Forshay"],
    "2025_MA388_W84_2019_g1_ades2022.psv": ["A. Drlica-Wagner"],
    "2025_NW550_568_2022_g1_ades2022.psv": ["L. Wells"],
}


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
    print(f"[PASS] Pure LF ({len(text_files)} files, CR=0) & 3 WebPs <= 148 KB: {sizes}")


def verify_psvs_and_pixels(pixels: list[dict[str, str]]) -> None:
    psv_paths = sorted(PSV_DIR.glob("*.psv"))
    check(
        [p.name for p in psv_paths] == EXPECTED_PSVS,
        f"Unexpected PSV set: {[p.name for p in psv_paths]}",
    )

    psv_rows: dict[tuple[str, str], dict[str, str]] = {}
    for p in psv_paths:
        txt = p.read_text(encoding="utf-8")
        lines = txt.splitlines()
        check(lines[0] == "# version=2022", f"{p.name}: line 1 must be # version=2022")
        check(txt.count("# observatory") == 1, f"{p.name}: must be single-block")
        check(txt.count("# observers") == 1, f"{p.name}: must have single # observers block")
        check("# contacts" not in txt, f"{p.name}: must not contain # contacts")

        sec = None
        obs_names: list[str] = []
        astrom_line = ""
        for ln in lines:
            if ln.startswith("# "):
                sec = ln[2:].strip()
            elif sec == "observers" and ln.startswith("! name "):
                nm = ln[7:].strip()
                check("," not in nm and ";" not in nm, f"{p.name}: joined observer {nm!r}")
                check(not nm.lower().endswith("observer"), f"{p.name}: placeholder observer {nm!r}")
                check("cfhtls" not in nm.lower(), f"{p.name}: survey placeholder {nm!r}")
                obs_names.append(nm)
            elif sec == "software" and ln.startswith("! astrometry "):
                astrom_line = ln[13:].strip()
            elif sec == "comment" and ln.startswith("! line "):
                check(len(ln) <= 100, f"{p.name}: comment line > 100 chars")
        check(len(obs_names) >= 1, f"{p.name}: empty # observers")
        check("deg=2" in astrom_line, f"{p.name}: missing deg=2 WCS declaration")
        if p.name in RESOLVED_OBSERVERS:
            check(
                obs_names == RESOLVED_OBSERVERS[p.name],
                f"{p.name}: expected {RESOLVED_OBSERVERS[p.name]}, got {obs_names}",
            )

        pipe = [ln.strip() for ln in lines if "|" in ln]
        check(len(pipe) >= 2, f"{p.name}: no PSV data rows")
        cols = [c.strip() for c in pipe[0].split("|")]
        for dln in pipe[1:]:
            row = dict(zip(cols, [c.strip() for c in dln.split("|")]))
            check(row["stn"] in ("W84", "568"), f"{p.name}: non-archival stn {row['stn']!r}")
            check(row["stn"] != "X05", f"{p.name}: forbidden X05 row")
            check(row["mode"] == "CCD", f"{p.name}: bad mode {row['mode']!r}")
            check(row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3", f"{p.name}: bad cat")
            row["_psv_rel"] = f"psvs/{p.name}"
            row["_observers"] = "; ".join(obs_names)
            key = (row["provID"], row["obsTime"])
            check(key not in psv_rows, f"Duplicate PSV row {key}")
            psv_rows[key] = row

    check(len(psv_rows) == 27 and len(pixels) == 27, f"Expected 27 pixel rows, got {len(psv_rows)}/{len(pixels)}")
    for px in pixels:
        key = (px["desig"], px["obsTime"])
        check(key in psv_rows, f"pixels.csv row {key} missing from PSVs")
        check(px["packed"] == EXPECTED_PACKED[px["desig"]], f"{key}: packed mismatch")
        pr = psv_rows[key]
        check(pr["_psv_rel"] == px["psv_file"], f"{key}: psv_file mismatch")
        check(pr["stn"] == px["stn"] and pr["band"] == px["band"], f"{key}: stn/band mismatch")
        check(pr["_observers"] == px["observers"], f"{key}: observers mismatch")
        check(abs(float(pr["ra"]) - float(px["ra_deg"])) < 1e-6, f"{key}: RA mismatch")
        check(abs(float(pr["dec"]) - float(px["dec_deg"])) < 1e-6, f"{key}: Dec mismatch")
        check(abs(float(pr["rmsRA"]) - float(px["rmsRA_as"])) < 1e-4, f"{key}: rmsRA mismatch")
        check(abs(float(pr["rmsDec"]) - float(px["rmsDec_as"])) < 1e-4, f"{key}: rmsDec mismatch")
        check(abs(float(pr["mag"]) - float(px["mag"])) < 1e-3, f"{key}: mag mismatch")
        check(abs(float(pr["rmsMag"]) - float(px["rmsMag"])) < 1e-3, f"{key}: rmsMag mismatch")
        check(int(px["wcs_deg"]) == 2 and int(px["wcs_nstars"]) >= 42, f"{key}: WCS check failed")
        check(float(px["wcs_loo_as"]) <= 0.025, f"{key}: WCS LOO too large")
        check(int(px["gaia_lt3"]) == 0, f"{key}: Gaia <3as veto failed")
        check(float(px["snr_opt"]) >= 5.5, f"{key}: optimal SNR < 5.5")
        check(float(px["pk_share_3x3"]) <= 0.30, f"{key}: cosmic-ray peak share > 0.30")
    print("[PASS] All 26 ADES 2022 PSVs (0 X05 rows, resolved observers) match all 27 rows in pixels.csv")


def verify_orbits_and_photometry(
    orbits: list[dict[str, str]],
    catalog: list[dict[str, str]],
    diag: dict,
) -> None:
    check([r["desig"] for r in orbits] == EXPECTED_OBJECTS, "orbits.csv object list mismatch")
    check([r["desig"] for r in catalog] == EXPECTED_OBJECTS, "catalog.csv object list mismatch")
    check(
        diag["n_objects"] == 13 and diag["n_psvs"] == 26 and diag["n_pixels"] == 27,
        "diagnostics.json counts mismatch",
    )

    check(abs(hg_phase_mag(0.0, 0.15)) < 1e-12, "HG(0 deg) != 0")
    check(0.15 < hg_phase_mag(1.0, 0.15) < 0.25, "HG(1 deg) out of physical bounds")

    max_dr = 0.0
    max_b26_sig = 0.0
    max_looo = 0.0
    for orb, cat in zip(orbits, catalog):
        des = orb["desig"]
        check(orb["packed"] == EXPECTED_PACKED[des] == cat["packed"], f"{des}: packed mismatch")
        a = float(orb["a_au"])
        e = float(orb["e"])
        q = float(orb["q_au"])
        big_q = float(orb["Q_au"])
        m0 = float(orb["M0_deg"])
        n_day = float(orb["n_deg_day"])
        r_bary = float(orb["r_bary_au"])

        check(abs(q - a * (1.0 - e)) < 1e-3, f"{des}: q != a(1-e)")
        check(abs(big_q - a * (1.0 + e)) < 2e-3, f"{des}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
        check(abs(n_day - n_calc) < 1e-6, f"{des}: mean motion n mismatch")
        r_calc = solve_kepler_r(a, e, m0)
        dr = abs(r_calc - r_bary)
        max_dr = max(max_dr, dr)
        check(dr < 5e-4, f"{des}: Kepler r(epoch) mismatch {dr:.6f} AU")

        check(abs(float(cat["a_au"]) - a) < 1e-5, f"{des}: catalog/orbit a mismatch")
        check(abs(float(cat["q_au"]) - q) < 1e-5, f"{des}: catalog/orbit q mismatch")
        b26_sig = float(cat["blind_2026_sigma"])
        looo_sig = float(cat["looo_max_sigma"])
        max_b26_sig = max(max_b26_sig, b26_sig)
        max_looo = max(max_looo, looo_sig)
        check(b26_sig < 1.0, f"{des}: blind 2026 sigma {b26_sig} >= 1.0")
        check(looo_sig <= 1.90, f"{des}: LOOO sigma {looo_sig} > 1.90")

        h_v = float(cat["H_V_hg"])
        d_min = diam_km(h_v, 0.20)
        d_max = diam_km(h_v, 0.04)
        check(abs(d_min - float(cat["diam_hv_min_km"])) <= 0.15, f"{des}: d_min mismatch")
        check(abs(d_max - float(cat["diam_hv_max_km"])) <= 0.15, f"{des}: d_max mismatch")
        dobj = diag["objects"][des]
        check(abs(dobj["H_V_hg"] - h_v) < 1e-6, f"{des}: diagnostics H_V mismatch")
        check(abs(dobj["blind_2026_sigma"] - b26_sig) < 1e-6, f"{des}: diagnostics blind26 mismatch")

    print(
        f"[PASS] All 13 DE441 Kepler orbits (max |dr|={max_dr:.6f} AU), Bowell HG diameters, "
        f"blind 2026 <= {max_b26_sig:.3f} sigma, LOOOs <= {max_looo:.3f} sigma"
    )


def verify_markdown_parity(orbits: list[dict[str, str]], diag: dict) -> None:
    md_text = FINDING_MD.read_text(encoding="utf-8")
    parts = md_text.split("---\n", 2)
    check(len(parts) == 3, "Finding Markdown missing YAML frontmatter delimiters")
    fm, body = parts[1], parts[2]

    check(f"id: {SLUG}" in fm, "Frontmatter id mismatch")
    check("batch_count: 13" in fm, "Frontmatter batch_count must be 13")
    check('reported_to: "not yet"' in fm, 'Frontmatter reported_to must be "not yet"')
    check("repo: null" in fm, "Frontmatter reproduce.repo must be null")
    check("viewer: solar-orbit" in fm, "Frontmatter viewer must be solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "Frontmatter ORCID mismatch")

    flagship = orbits[0]
    for key, col in [
        ("a", "a_au"),
        ("e", "e"),
        ("i", "i_deg"),
        ("node", "node_deg"),
        ("peri", "peri_deg"),
        ("M0", "M0_deg"),
        ("n", "n_deg_day"),
        ("epoch", "epoch_jd_tdb"),
    ]:
        m = re.search(rf"^\s+{key}:\s*([0-9.\-]+)\s*$", fm, re.MULTILINE)
        check(m is not None, f"viewer_data.el.{key} missing from frontmatter")
        check(abs(float(m.group(1)) - float(flagship[col])) < 1e-6, f"viewer_data.el.{key} mismatch")

    obs_jds = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.MULTILINE)]
    exp_jds = diag["viewer_flagship_2025_NN190_obs_jd"]
    check(len(obs_jds) == len(exp_jds) == 33, f"Expected 33 obs_jd, got {len(obs_jds)}/{len(exp_jds)}")
    for a_jd, b_jd in zip(obs_jds, exp_jds):
        check(abs(a_jd - b_jd) < 1e-5, f"obs_jd mismatch {a_jd} vs {b_jd}")

    for orb in orbits:
        des = orb["desig"]
        check(f'label: "{des}", a: {orb["a_au"]}' in fm, f"{des}: missing from viewer_data.orbits")
        check(f"|{des} (`{orb['packed']}`)|" in body, f"{des}: missing from Results table")

    for heading in [
        "## Plain-language summary",
        "## Introduction",
        "## Methods",
        "## Results",
        "## Discussion",
    ]:
        check(heading in body, f"Missing section heading: {heading}")

    print("[PASS] Finding Markdown frontmatter (viewer_data.el, 33 obs_jd, 13 orbits), 5 sections & table parity OK")


def main() -> None:
    verify_lf_and_webps()
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))
    verify_psvs_and_pixels(pixels)
    verify_orbits_and_photometry(orbits, catalog, diag)
    verify_markdown_parity(orbits, diag)
    print(f"\nALL CHECKS PASSED FOR {SLUG} (13 objects, 26 PSVs, 27 pixels, 3 WebPs).")


if __name__ == "__main__":
    main()
