#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`eso-vst-kids-dr5-tno-precoveries-2026-dd90-2015-kg465-2019-ge185`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0), UTF-8, and trailing LF across every text,
     CSV, PSV, JSON, PY, and Markdown file in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 3 bundled ESO X11 ADES 2022 PSVs have exact SHA256 digests, comment lines
     <= 100 chars, mpcCode/stn = X11, observer K. Kuijken, stacked-image flag
     notes = K, exact rmsTime, deg=2 WCS, and match all 10 rows of pixels.csv.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_BARY / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 3 TNOs.
  5. Unrounded Bowell et al. (1989) IAU HG (G = 0.15) albedo diameter bounds
     (p_V = 0.20-0.04) across all 3 TNOs.
  6. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (batch_count: 3, viewer: solar-orbit,
     24 obs_jd, 3 orbits), 5 required section headings, and word count [550, 900].
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "eso-vst-kids-dr5-tno-precoveries-2026-dd90-2015-kg465-2019-ge185"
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

EXPECTED_OBJECTS = ["2026 DD90", "2015 KG465", "2019 GE185"]
EXPECTED_PACKED = {
    "2026 DD90": "K26D90D",
    "2015 KG465": "K15Kk5G",
    "2019 GE185": "K19GI5E",
}
EXPECTED_PSVS = {
    "2026_DD90_X11_kuijken.psv": (
        "2026 DD90",
        5,
        "04365fdbb4b0a20d95bf889d75811a180d7aa9a0e6cfeac8455d080d9bca947b",
        "2026-12-22T00:13:12.601_000015dI",
    ),
    "2015_KG465_X11_kuijken.psv": (
        "2015 KG465",
        3,
        "e4fe3b354ac342545d2e75626d6d1e33fc1dca73b5bd6a41171f8056bf012cca",
        "2026-12-22T00:13:13.519_000015dJ",
    ),
    "2019_GE185_X11_kuijken.psv": (
        "2019 GE185",
        2,
        "b316c8a3bc3a76c0318e6fd489b74fa5c82d0bab31026a096f9d7c087f819614",
        "2026-12-22T00:13:14.438_000015dK",
    ),
}
EXPECTED_WEBPS = [
    "2026_dd90_eso_x11_blinkers.webp",
    "2015_kg465_and_2019_ge185_eso_x11_blinkers.webp",
    "orbits_trailing_and_looo_summary.webp",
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

    # 2. All 3 WebP assets exist and are <= 148,000 B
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

    check([r["label"] for r in orbits] == EXPECTED_OBJECTS, "orbits.csv objects mismatch")
    check([r["designation"] for r in catalog] == EXPECTED_OBJECTS, "catalog.csv objects mismatch")
    check(len(pixels) == 10, f"pixels.csv expected 10 rows, got {len(pixels)}")
    check(diag["batch_count"] == 3, "diagnostics.json batch_count != 3")

    # 4. Verify all 3 X11 ADES 2022 PSVs and exact parity with pixels.csv
    pix_by_key = {(r["designation"], r["obsTime"]): r for r in pixels}
    total_psv_rows = 0
    for fn, (desig, expected_n, expected_sha, expected_dr_id) in EXPECTED_PSVS.items():
        psv_path = PSV_DIR / fn
        sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
        check(sha == expected_sha, f"{fn}: SHA256 mismatch ({sha} != {expected_sha})")
        check(
            diag["objects"][desig]["ades_validation"]["psv_sha256"] == expected_sha,
            f"{desig}: diagnostics.json psv_sha256 mismatch",
        )
        check(
            diag["objects"][desig]["ades_validation"]["dryrun_id"] == expected_dr_id,
            f"{desig}: diagnostics.json dryrun_id mismatch",
        )
        hdr_lines, rows = parse_psv(psv_path)
        for hl in hdr_lines:
            if hl.startswith("! line"):
                check(len(hl) <= 100, f"{fn}: comment line exceeds 100 chars ({len(hl)})")
        hdr_blob = "\n".join(hdr_lines)
        check("# version=2022" in hdr_blob, f"{fn}: missing # version=2022")
        check("! mpcCode X11" in hdr_blob, f"{fn}: missing ! mpcCode X11")
        check("! name K. Kuijken" in hdr_blob, f"{fn}: missing observer K. Kuijken")
        check("! name N. V. Sharma" in hdr_blob, f"{fn}: missing submitter/measurer N. V. Sharma")
        check("deg=2" in hdr_blob, f"{fn}: missing deg=2 WCS declaration")
        check(len(rows) == expected_n, f"{fn}: expected {expected_n} rows, got {len(rows)}")
        for row in rows:
            total_psv_rows += 1
            check(row["provID"] == desig, f"{fn}: provID {row['provID']} != {desig}")
            check(row["stn"] == "X11", f"{fn}: stn != X11")
            check(row["notes"] == "K", f"{fn}: notes != K")
            check(row["astCat"] == "Gaia3", f"{fn}: astCat != Gaia3")
            key = (desig, row["obsTime"])
            check(key in pix_by_key, f"{fn}: missing row {key} in pixels.csv")
            pr = pix_by_key[key]
            check(abs(float(row["ra"]) - float(pr["ra"])) < 1e-7, f"{fn}: RA mismatch at {key}")
            check(abs(float(row["dec"]) - float(pr["dec"])) < 1e-7, f"{fn}: Dec mismatch at {key}")
            check(abs(float(row["rmsTime"]) - float(pr["rmsTime_s"])) < 1e-6, f"{fn}: rmsTime mismatch at {key}")
            check(abs(float(row["rmsRA"]) - float(pr["rms_pos_as"])) < 1e-6, f"{fn}: rmsRA mismatch")
            check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"{fn}: mag mismatch at {key}")
            check(row["band"] == pr["band"], f"{fn}: band mismatch at {key}")
            check(pr["dp_id"] in row["remarks"], f"{fn}: dp_id missing in remarks at {key}")
            check(int(pr["gaia_deg"]) == 2, f"pixels.csv: non-deg2 WCS at {key}")
            check(int(pr["null_trig_eq"]) == 0 and int(pr["null_eval"]) == 24, f"pixels.csv: null test failed at {key}")
            check(int(pr["skybot_other_15as"]) == 0, f"pixels.csv: SkyBoT hit at {key}")
            check(abs(float(pr["obs_minus_wmid_s"])) <= 0.01, f"pixels.csv: obsTime offset > 0.01s at {key}")
    check(total_psv_rows == 10, f"expected 10 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian orbital identities & Bowell HG diameter bounds
    cat_by_desig = {r["designation"]: r for r in catalog}
    for orb in orbits:
        desig = orb["label"]
        check(orb["packed"] == EXPECTED_PACKED[desig], f"{desig}: packed mismatch")
        a = float(orb["a"])
        e = float(orb["e"])
        q = float(orb["q"])
        q_ap = float(orb["Q"])
        m0 = float(orb["M0"])
        n_val = float(orb["n"])
        r_bary = float(orb["r_bary_au"])

        check(abs(q - a * (1.0 - e)) < 1e-3, f"{desig}: q != a(1-e)")
        check(abs(q_ap - a * (1.0 + e)) < 2e-3, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
        check(abs(n_val - n_calc) < 2e-7, f"{desig}: mean motion n mismatch ({n_val} vs {n_calc})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_bary - r_calc) < 5e-3, f"{desig}: r_bary mismatch ({r_bary} vs {r_calc})")

        # Parity with catalog.csv and diagnostics.json
        cr = cat_by_desig[desig]
        dj = diag["objects"][desig]
        check(abs(float(cr["a_au"]) - a) < 1e-5, f"{desig}: catalog a mismatch")
        check(abs(float(cr["q_au"]) - q) < 1e-5, f"{desig}: catalog q mismatch")
        check(abs(float(dj["elems"]["a"]) - a) < 1e-4, f"{desig}: diagnostics a mismatch")

        # Bowell HG diameter check
        h_v = float(cr["H_V_adopted_hg"])
        d_lo = diam_km(h_v, 0.20)
        d_hi = diam_km(h_v, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.25, f"{desig}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.35, f"{desig}: D_hi mismatch ({d_hi:.2f})")
        check(dj["looo"]["pass"] is True, f"{desig}: LOOO pass is not True")

    # 6. Finding Markdown structure and frontmatter parity
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 3" in fm, "frontmatter missing batch_count: 3")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")
    check("a: 46.09637" in fm, "frontmatter viewer_data.el.a mismatch")
    check("epoch: 2461144.210431" in fm, "frontmatter viewer_data.el.epoch mismatch")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    check(len(obs_jds) == 24, f"frontmatter viewer_data.obs_jd expected 24 dates, got {len(obs_jds)}")
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(550 <= words <= 900, f"body word count {words} outside [550, 900]")

    print(
        f"PASS: {SLUG} | batch_count=3 | 10 ESO X11 rows (3 PSVs, notes=K, deg=2) | "
        f"3 WebPs <= 148 KB | 5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
