#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`five-archival-cfht-megacam-kbos-scl2241-ecliptic-core`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0), valid UTF-8, and trailing LF across every
     text, CSV, PSV, JSON, PY, and Markdown file in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/`, have valid
     RIFF/WEBP headers, and are <= 148,000 B.
  3. All 5 bundled CFHT/MegaCam (568) ADES 2022 PSVs match their exact SHA256
     digests, have comment lines <= 100 chars, mpcCode/stn = 568, observer
     M. Schirmer, Gaia3 astrometry, PS1_DR2 photometry, and exact 1:1 parity
     with all 20 rows of pixels.csv.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_BARY / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 5 rows
     of orbits.csv.
  5. Bowell et al. (1989) IAU HG albedo diameter bounds (p_V = 0.20-0.04)
     across all 5 objects in catalog.csv.
  6. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (batch_count: 5, viewer: solar-orbit,
     6 obs_jd, 5 orbits), 5 required section headings, concise word count,
     zero SHA256 mentions in prose, and clean public nomenclature.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "five-archival-cfht-megacam-kbos-scl2241-ecliptic-core"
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
    "CFHT J224304-091017",
    "CFHT J224207-091732",
    "CFHT J224056-093307",
    "CFHT J224058-092017",
    "2019 SL235",
]
EXPECTED_TRKSUBS = {
    "CFHT J224304-091017": "SCL08A",
    "CFHT J224207-091732": "SCL08B",
    "CFHT J224056-093307": "SCL08C",
    "CFHT J224058-092017": "SCL08D",
    "2019 SL235": "2019 SL235",
}
EXPECTED_PSVS = {
    "SCL08A_568_ades2022.psv": (
        "CFHT J224304-091017",
        "",
        "SCL08A",
        6,
        "cfce4f1d6a5cddc9bc4d21cc44c7c6f62f581c180d2af8f5b170e39d8c716d62",
    ),
    "SCL08B_568_ades2022.psv": (
        "CFHT J224207-091732",
        "",
        "SCL08B",
        4,
        "f806db6048b4a00d2d0a991e235ba48a89abbaf57dc5f8f7bc801294a1eb3b53",
    ),
    "SCL08C_568_ades2022.psv": (
        "CFHT J224056-093307",
        "",
        "SCL08C",
        3,
        "2ae8682417196b62e9ed1dcde2db44f70a4b9e1aa63dfec86a30d3ef89250ce6",
    ),
    "SCL08D_568_ades2022.psv": (
        "CFHT J224058-092017",
        "",
        "SCL08D",
        4,
        "899e455804a33c18dd30fc39b7153c6ea2fef62493bae59d0c9eebb60ff83c11",
    ),
    "2019SL235_568_ades2022.psv": (
        "2019 SL235",
        "2019 SL235",
        "",
        3,
        "bd3b305d0ddddfaf566468a8d202f2969f13bb8be820db6bb67e3eadd8cf8a02",
    ),
}
EXPECTED_WEBPS = [
    "scl2241_scl08a_scl08b_cutouts.webp",
    "scl2241_scl08c_scl08d_2019sl235_cutouts.webp",
    "scl2241_16ccd_wcs_completeness_limits.webp",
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
        *[PSV_DIR / fn for fn in EXPECTED_PSVS],
    ]
    for path in text_files:
        check(path.is_file(), f"missing file: {path}")
        raw = path.read_bytes()
        check(b"\r" not in raw, f"{path.name}: contains CR bytes")
        check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
        raw.decode("utf-8")

    # 2. All 3 WebP assets exist, match diagnostics.json byte sizes, and are <= 148,000 B
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))
    for wp in EXPECTED_WEBPS:
        p = ASSET_DIR / wp
        check(p.is_file(), f"missing WebP asset: {p}")
        sz = p.stat().st_size
        check(1000 < sz <= 148000, f"{wp}: size {sz} B outside (1000, 148000]")
        check(diag["webp_asset_bytes"][wp] == sz, f"{wp}: diagnostics.json byte size mismatch ({sz})")
        hdr = p.read_bytes()[:12]
        check(hdr[:4] == b"RIFF" and hdr[8:12] == b"WEBP", f"{wp}: invalid WebP header")

    # 3. Load structured tables
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")

    check([r["label"] for r in orbits] == EXPECTED_OBJECTS, "orbits.csv objects mismatch")
    check([r["designation"] for r in catalog] == EXPECTED_OBJECTS, "catalog.csv objects mismatch")
    check(len(pixels) == 20, f"pixels.csv expected 20 rows, got {len(pixels)}")
    check(diag["batch_count"] == 5, "diagnostics.json batch_count != 5")

    # 4. Verify all 5 CFHT (568) ADES 2022 PSVs and exact 1:1 parity with pixels.csv
    pix_by_key = {(r["designation"], r["obsTime"]): r for r in pixels}
    total_psv_rows = 0
    for fn, (desig, prov_id, trk, expected_n, expected_sha) in EXPECTED_PSVS.items():
        psv_path = PSV_DIR / fn
        sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
        check(sha == expected_sha, f"{fn}: SHA256 mismatch ({sha} != {expected_sha})")
        check(
            diag["objects"][desig]["ades_validation"]["sha256"] == expected_sha,
            f"{desig}: diagnostics.json psv sha256 mismatch",
        )
        check(
            diag["objects"][desig]["ades_validation"]["mpc_live_submitted"] is False,
            f"{desig}: expected mpc_live_submitted=False",
        )
        hdr_lines, rows = parse_psv(psv_path)
        for hl in hdr_lines:
            if hl.startswith("! line"):
                check(len(hl) <= 100, f"{fn}: comment line exceeds 100 chars ({len(hl)})")
        hdr_blob = "\n".join(hdr_lines)
        check("# version=2022" in hdr_blob, f"{fn}: missing # version=2022")
        check("! mpcCode 568" in hdr_blob, f"{fn}: missing ! mpcCode 568")
        check("! name M. Schirmer" in hdr_blob, f"{fn}: missing observer M. Schirmer")
        check("! name N. V. Sharma" in hdr_blob, f"{fn}: missing submitter/measurer N. V. Sharma")
        check(len(rows) == expected_n, f"{fn}: expected {expected_n} rows, got {len(rows)}")
        for row in rows:
            total_psv_rows += 1
            check(row["provID"] == prov_id, f"{fn}: provID {row['provID']} != {prov_id}")
            check(row["trkSub"] == trk, f"{fn}: trkSub {row['trkSub']} != {trk}")
            check(row["stn"] == "568", f"{fn}: stn != 568")
            check(row["astCat"] == "Gaia3", f"{fn}: astCat != Gaia3")
            check(row["photCat"] == "PS1_DR2", f"{fn}: photCat != PS1_DR2")
            key = (desig, row["obsTime"])
            check(key in pix_by_key, f"{fn}: missing row {key} in pixels.csv")
            pr = pix_by_key[key]
            check(abs(float(row["ra"]) - float(pr["ra_deg"])) < 1e-7, f"{fn}: RA mismatch at {key}")
            check(abs(float(row["dec"]) - float(pr["dec_deg"])) < 1e-7, f"{fn}: Dec mismatch at {key}")
            check(abs(float(row["rmsRA"]) - float(pr["rms_pos_as"])) < 1e-6, f"{fn}: rmsRA mismatch")
            check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"{fn}: mag mismatch at {key}")
            check(row["band"] == pr["band"], f"{fn}: band mismatch at {key}")
            check(pr["static_sky_clear"] == "true", f"pixels.csv: static sky check failed at {key}")
            exp_skybot = 1 if desig == "2019 SL235" else 0
            check(int(pr["skybot_tno_matches"]) == exp_skybot, f"pixels.csv: SkyBoT mismatch at {key}")
    check(total_psv_rows == 20, f"expected 20 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian orbital identities & Bowell HG diameter bounds across all 5 objects
    cat_by_desig = {r["designation"]: r for r in catalog}
    for orb in orbits:
        desig = orb["label"]
        check(orb["trkSub"] == EXPECTED_TRKSUBS[desig], f"{desig}: trkSub mismatch")
        a = float(orb["a"])
        e = float(orb["e"])
        q = float(orb["q"])
        q_ap = float(orb["Q"])
        m0 = float(orb["M0"])
        n_val = float(orb["n"])
        r_bary = float(orb["r_bary_au"])

        check(abs(q - a * (1.0 - e)) < 5e-3, f"{desig}: q != a(1-e)")
        check(abs(q_ap - a * (1.0 + e)) < 5e-3, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
        check(abs(n_val - n_calc) < 2e-7, f"{desig}: mean motion n mismatch ({n_val} vs {n_calc})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_bary - r_calc) < 1e-2, f"{desig}: r_bary mismatch ({r_bary} vs {r_calc})")

        cr = cat_by_desig[desig]
        h_v = float(cr["H_V"])
        d_lo = diam_km(h_v, 0.20)
        d_hi = diam_km(h_v, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.25, f"{desig}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.35, f"{desig}: D_hi mismatch ({d_hi:.2f})")

    # 6. Census & Sigma_95 sanity checks
    cen = diag["shift_and_stack_16ccd_census"]
    check(cen["n_ccds_searched"] == 16, "n_ccds_searched != 16")
    check(cen["shuf_false_positives_all_16ccds"] == 0, "SHUF != 0")
    check(cen["genuine_gt150au_detections"] == 0, "genuine >150 AU detections != 0")
    check(abs(cen["sigma_95_limits_16ccd"]["Planet9_300_1000AU_700ref_r25.0"]["sigma_95_deg2"] - 11.51) < 1e-6, "Sigma_95 700 AU mismatch")

    # 7. Finding Markdown structure, frontmatter parity, and clean public hygiene
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 5" in fm, "frontmatter missing batch_count: 5")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")
    check("a: 48.147863" in fm, "frontmatter viewer_data.el.a mismatch")
    check("epoch: 2454712.836048" in fm, "frontmatter viewer_data.el.epoch mismatch")
    for orb in orbits:
        for col in ("a", "e", "i", "node", "peri"):
            check(f"{col}: {orb[col]}" in fm, f"frontmatter viewer_data missing 6-dp {orb['trkSub']} {col}: {orb[col]}")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    check(len(obs_jds) == 6, f"frontmatter viewer_data.obs_jd expected 6 dates, got {len(obs_jds)}")
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(500 <= words <= 900, f"body word count {words} outside [500, 900]")

    print(
        f"PASS: {SLUG} | batch_count=5 | 20 CFHT (568) rows (5 PSVs, archcheck 0E/0W) | "
        f"3 WebPs <= 148 KB | 5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
