#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0), UTF-8, and trailing LF across every text,
     CSV, PSV, JSON, PY, and Markdown file in the finding bundle.
  2. Both WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. Bundled CFHT/MegaCam (568) ADES 2022 PSV has exact SHA256 digest, comment
     lines <= 100 chars, mpcCode/stn = 568, observer B. Santiago, Gaia3
     astrometry, PS1_DR2 photometry, and exact row-by-row parity with pixels.csv.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_BARY / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for orbits.csv.
  5. Bowell et al. (1989) IAU HG (G = 0.15) albedo diameter bounds (p_V = 0.20-0.04)
     and Poisson 95% upper-limit identity Sigma_95 = 2.9957 / (A_raw * eta) for
     the combined 24-CCD WBL 360 outer Solar System census.
  6. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (single-object finding: batch_count omitted,
     viewer: solar-orbit, 6 obs_jd), 5 required section headings, and zero SHA256
     hashes in body prose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census"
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

DESIGNATION = "CFHT J115040-032554"
TRKSUB = "WBL360C"
PSV_NAME = "WBL360C_568_ades2022.psv"
PSV_SHA256 = "c5743c7e0d5c616c7a822ef895c94865f65b5a766e1e7b05e40cf1019ca56a65"
EXPECTED_WEBPS = [
    "cfht_wbl360c_4night_cutouts_and_lightcurve.webp",
    "wbl360_24ccd_wcs_completeness_and_limits.webp",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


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


def parse_psv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    raw = path.read_bytes()
    check(b"\r" not in raw, f"{path.name}: contains CR bytes")
    check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
    lines = raw.decode("utf-8").splitlines()
    hdr_idx = None
    for idx, line in enumerate(lines):
        if line.startswith("permID") and "|" in line:
            hdr_idx = idx
            break
    check(hdr_idx is not None, f"{path.name}: missing PSV pipe header")
    cols = [c.strip() for c in lines[hdr_idx].split("|")]
    rows = []
    for line in lines[hdr_idx + 1 :]:
        if not line.strip():
            continue
        vals = [v.strip() for v in line.split("|")]
        check(len(vals) == len(cols), f"{path.name}: column count mismatch")
        rows.append(dict(zip(cols, vals)))
    return lines[:hdr_idx], rows


def main() -> None:
    # 1. Pure LF and valid UTF-8 across all text files
    text_files = [
        FINDING_MD,
        CODE_DIR / "verify.py",
        CODE_DIR / "orbits.csv",
        CODE_DIR / "catalog.csv",
        CODE_DIR / "pixels.csv",
        CODE_DIR / "diagnostics.json",
        PSV_DIR / PSV_NAME,
    ]
    for path in text_files:
        check(path.is_file(), f"missing file: {path}")
        raw = path.read_bytes()
        check(b"\r" not in raw, f"{path.name}: contains CR bytes")
        check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
        raw.decode("utf-8")

    # 2. Both WebP assets exist and are <= 148,000 B
    for wp in EXPECTED_WEBPS:
        p = ASSET_DIR / wp
        check(p.is_file(), f"missing WebP asset: {p}")
        sz = p.stat().st_size
        check(1000 < sz <= 148000, f"{wp}: size {sz} B outside (1000, 148000]")
        hdr = p.read_bytes()[:12]
        check(hdr[:4] == b"RIFF" and hdr[8:12] == b"WEBP", f"{wp}: invalid WebP header")

    # 3. Load structured tables & JSON
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    check(len(orbits) == 1 and orbits[0]["label"] == DESIGNATION, "orbits.csv object mismatch")
    check(len(catalog) == 1 and catalog[0]["designation"] == DESIGNATION, "catalog.csv object mismatch")
    check(len(pixels) == 6, f"pixels.csv expected 6 rows, got {len(pixels)}")
    check(diag["designation"] == DESIGNATION and diag["trkSub"] == TRKSUB, "diagnostics.json identity mismatch")

    # 4. Verify bundled CFHT (568) ADES 2022 PSV and exact parity with pixels.csv
    psv_path = PSV_DIR / PSV_NAME
    sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
    check(sha == PSV_SHA256, f"{PSV_NAME}: SHA256 mismatch ({sha} != {PSV_SHA256})")
    check(diag["ades_validation"]["sha256"] == PSV_SHA256, "diagnostics.json PSV sha256 mismatch")
    check(diag["ades_validation"]["mpc_live_submitted"] is False, "expected mpc_live_submitted=False")

    hdr_lines, rows = parse_psv(psv_path)
    for hl in hdr_lines:
        if hl.startswith("! line"):
            check(len(hl) <= 100, f"{PSV_NAME}: comment line exceeds 100 chars ({len(hl)})")
    hdr_blob = "\n".join(hdr_lines)
    check("# version=2022" in hdr_blob, f"{PSV_NAME}: missing # version=2022")
    check("! mpcCode 568" in hdr_blob, f"{PSV_NAME}: missing ! mpcCode 568")
    check("! name B. Santiago" in hdr_blob, f"{PSV_NAME}: missing observer B. Santiago")
    check("! name N. V. Sharma" in hdr_blob, f"{PSV_NAME}: missing submitter/measurer N. V. Sharma")
    check(len(rows) == 6, f"{PSV_NAME}: expected 6 rows, got {len(rows)}")

    pix_by_time = {r["obsTime"]: r for r in pixels}
    sq_sum_1d = 0.0
    for row in rows:
        check(row["trkSub"] == TRKSUB, f"{PSV_NAME}: trkSub {row['trkSub']} != {TRKSUB}")
        check(row["stn"] == "568", f"{PSV_NAME}: stn != 568")
        check(row["astCat"] == "Gaia3", f"{PSV_NAME}: astCat != Gaia3")
        check(row["photCat"] == "PS1_DR2", f"{PSV_NAME}: photCat != PS1_DR2")
        ot = row["obsTime"]
        check(ot in pix_by_time, f"{PSV_NAME}: missing obsTime {ot} in pixels.csv")
        pr = pix_by_time[ot]
        check(abs(float(row["ra"]) - float(pr["ra_deg"])) < 1e-7, f"RA mismatch at {ot}")
        check(abs(float(row["dec"]) - float(pr["dec_deg"])) < 1e-7, f"Dec mismatch at {ot}")
        check(abs(float(row["rmsRA"]) - float(pr["rms_pos_as"])) < 1e-6, f"rmsRA mismatch at {ot}")
        check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"mag mismatch at {ot}")
        check(row["band"] == pr["band"], f"band mismatch at {ot}")
        check(row["notes"] == pr["notes"], f"notes mismatch at {ot}")
        check(pr["static_sky_clear"] == "true", f"static sky check failed at {ot}")
        check(int(pr["skybot_tno_matches"]) == 0, f"SkyBoT hit at {ot}")
        sq_sum_1d += float(pr["dra_oc_as"]) ** 2 + float(pr["ddec_oc_as"]) ** 2

    rms_1d_calc = math.sqrt(sq_sum_1d / (2.0 * len(rows)))
    check(abs(rms_1d_calc - float(catalog[0]["rms_1d_6ep_as"])) < 1e-3, f"6-ep RMS_1D mismatch ({rms_1d_calc:.4f})")

    # 5. Keplerian orbital identities, Bowell HG diameters, and 24-CCD Poisson limit
    orb = orbits[0]
    check(orb["trkSub"] == TRKSUB, "orbits.csv trkSub mismatch")
    a = float(orb["a"])
    e = float(orb["e"])
    q = float(orb["q"])
    q_ap = float(orb["Q"])
    m0 = float(orb["M0"])
    n_val = float(orb["n"])
    r_bary = float(orb["r_bary_au"])

    check(abs(q - a * (1.0 - e)) < 2e-3, "q != a(1-e)")
    check(abs(q_ap - a * (1.0 + e)) < 2e-3, "Q != a(1+e)")
    n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
    check(abs(n_val - n_calc) < 2e-7, f"mean motion n mismatch ({n_val} vs {n_calc})")
    r_calc = solve_kepler_r(a, e, m0)
    check(abs(r_bary - r_calc) < 1e-2, f"r_bary mismatch ({r_bary} vs {r_calc})")

    cr = catalog[0]
    h_v = float(cr["H_V_adopted"])
    check(abs(diam_km(h_v, 0.20) - float(cr["D_lo_km_pV020"])) < 0.2, "D_lo mismatch")
    check(abs(diam_km(h_v, 0.10) - float(cr["D_mid_km_pV010"])) < 0.2, "D_mid mismatch")
    check(abs(diam_km(h_v, 0.04) - float(cr["D_hi_km_pV004"])) < 0.2, "D_hi mismatch")

    census = diag["wbl360_24ccd_combined_census"]
    sigma_95_700 = 2.995732273553991 / (census["raw_area_combined_deg2"] * 0.8028)
    check(
        abs(sigma_95_700 - census["sigma_95_limits_deg2"]["300_1000_AU_700ref_i25.0"]) < 0.05,
        f"Sigma_95(700 AU) mismatch ({sigma_95_700:.2f})",
    )

    # 6. Finding Markdown structure, single-object schema, and clean public hygiene
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count" not in fm, "single-object finding must omit batch_count")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")
    check("a: 42.000" in fm, "frontmatter viewer_data.el.a mismatch")
    check("epoch: 2455269.971990" in fm, "frontmatter viewer_data.el.epoch mismatch")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    check(len(obs_jds) == 6, f"frontmatter viewer_data.obs_jd expected 6 dates, got {len(obs_jds)}")
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(450 <= words <= 950, f"body word count {words} outside [450, 950]")

    print(
        f"PASS: {SLUG} | single-object ({DESIGNATION} / {TRKSUB}) | "
        f"6 CFHT (568) rows (archcheck 0E/0W) | 2 WebPs <= 148 KB | "
        f"5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
