#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0), UTF-8, and trailing LF across every text,
     CSV, PSV, JSON, PY, and Markdown file in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. The bundled 4-block per-PI CFHT (568) ADES 2022 PSV matches the exact
     live-submitted digest, has comment lines <= 100 chars, 4 observatory/PI blocks,
     and matches all 20 rows of `pixels.csv` 1-to-1.
  4. Keplerian orbital identities q = a(1-e), Q = a(1+e),
     n = deg(sqrt(MU_BARY / a^3)), P_yr = 360 / (n * 365.25), and
     Kepler's equation M0 -> E -> r_bary(epoch) = a(1 - e cos E).
  5. Unrounded Bowell et al. (1989) IAU HG (G = 0.15) diameter bounds
     (p_V = 0.20-0.04) and r - i color consistency.
  6. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (viewer: solar-orbit, el, 28 obs_jd),
     5 required section headings, word count [550, 900], and no digest strings
     in narrative prose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery"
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

PSV_NAME = "2025_NM669_568_cfht_multiblock_by_pi.psv"
EXPECTED_PSV_SHA = "e8dc3e4d0dee4b2287306068719813c2706a7b3d5ec288ed91764648c799cbdc"
EXPECTED_SUBMISSION_ID = "2026-12-22T18:42:14.999_0000CRYT"
EXPECTED_PIS = ["J. J. Kavelaars", "W. Fraser", "J. Richard", "K. Meech"]
EXPECTED_WEBPS = [
    "2025_nm669_2004_2013_2016_cfht_blinkers.webp",
    "2025_nm669_2013_13bf05_8exp_discovery_grid.webp",
    "2025_nm669_orbit_outlier_and_looo.webp",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def solve_kepler_r(a: float, e: float, m_deg: float) -> float:
    m_rad = math.radians(m_deg)
    ecc_anom = m_rad
    for _ in range(40):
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


def parse_multiblock_psv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    raw = path.read_bytes()
    check(b"\r" not in raw, f"{path.name}: contains CR bytes")
    check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
    lines = raw.decode("utf-8").splitlines()
    hdr_lines: list[str] = []
    cols: list[str] | None = None
    rows: list[dict[str, str]] = []
    for line in lines:
        if not line.strip():
            continue
        if line.startswith("#") or line.startswith("!"):
            hdr_lines.append(line)
        elif line.startswith("permID") and "|" in line:
            cols = [c.strip() for c in line.split("|")]
        else:
            check(cols is not None, f"{path.name}: data row before pipe header")
            vals = [v.strip() for v in line.split("|")]
            check(len(vals) == len(cols), f"{path.name}: column count mismatch")
            rows.append(dict(zip(cols, vals)))
    return hdr_lines, rows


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

    check(len(orbits) == 1 and orbits[0]["label"] == "2025 NM669", "orbits.csv mismatch")
    check(len(catalog) == 1 and catalog[0]["designation"] == "2025 NM669", "catalog.csv mismatch")
    check(len(pixels) == 20, f"pixels.csv expected 20 rows, got {len(pixels)}")
    check(diag["object_count"] == 1 and diag["designation"] == "2025 NM669", "diagnostics.json identity mismatch")

    # 4. Verify live-submitted 4-block ADES 2022 PSV and exact parity with pixels.csv
    psv_path = PSV_DIR / PSV_NAME
    psv_sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
    check(psv_sha == EXPECTED_PSV_SHA, f"{PSV_NAME}: SHA256 mismatch ({psv_sha})")
    check(diag["mpc_live_submission"]["psv_sha256"] == EXPECTED_PSV_SHA, "diagnostics psv_sha256 mismatch")
    check(diag["mpc_live_submission"]["submission_id"] == EXPECTED_SUBMISSION_ID, "diagnostics submission_id mismatch")
    check(catalog[0]["mpc_live_submission_id"] == EXPECTED_SUBMISSION_ID, "catalog submission_id mismatch")

    hdr_lines, rows = parse_multiblock_psv(psv_path)
    for hl in hdr_lines:
        if hl.startswith("! line"):
            check(len(hl) <= 100, f"{PSV_NAME}: comment line exceeds 100 chars ({len(hl)})")
    hdr_blob = "\n".join(hdr_lines)
    check(hdr_lines.count("# observatory") == 4, f"{PSV_NAME}: expected 4 observatory blocks")
    check(hdr_lines.count("! mpcCode 568") == 4, f"{PSV_NAME}: expected 4 mpcCode 568 entries")
    check("# version=2022" in hdr_blob, f"{PSV_NAME}: missing # version=2022")
    for pi in EXPECTED_PIS:
        check(f"! name {pi}" in hdr_blob, f"{PSV_NAME}: missing observer {pi}")
    check(len(rows) == 20, f"{PSV_NAME}: expected 20 rows, got {len(rows)}")

    pix_by_time = {r["obsTime"]: r for r in pixels}
    check(len(pix_by_time) == 20, "pixels.csv duplicate obsTime")
    for row in rows:
        check(row["provID"] == "2025 NM669", f"provID mismatch: {row['provID']}")
        check(row["stn"] == "568", f"stn mismatch: {row['stn']}")
        check(row["astCat"] == "Gaia3" and row["photCat"] == "Gaia3", "catalog must be Gaia3")
        t = row["obsTime"]
        check(t in pix_by_time, f"missing obsTime {t} in pixels.csv")
        pr = pix_by_time[t]
        check(abs(float(row["ra"]) - float(pr["ra"])) < 1e-7, f"RA mismatch at {t}")
        check(abs(float(row["dec"]) - float(pr["dec"])) < 1e-7, f"Dec mismatch at {t}")
        check(abs(float(row["rmsRA"]) - float(pr["rmsRA_as"])) < 1e-6, f"rmsRA mismatch at {t}")
        check(abs(float(row["rmsDec"]) - float(pr["rmsDec_as"])) < 1e-6, f"rmsDec mismatch at {t}")
        check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"mag mismatch at {t}")
        check(row["band"] == pr["band"], f"band mismatch at {t}")
        check(f"exp={pr['exp_id']}p" in row["remarks"], f"exp_id missing in remarks at {t}")
        check(int(pr["gaia_deg"]) == 2, f"non-deg2 WCS at {t}")
        check(float(pr["null24_max_snr_clean"]) < 5.0, f"clean null >=5sigma at {t}")
        if pr["program"] != "16BH42":
            check(int(pr["null24_gt5sig"]) == 0, f"unexpected raw null >5sigma at {t}")
        else:
            check(int(pr["null24_gt5sig"]) <= 1, f"unexpected raw null count on 16BH42 at {t}")
        check(int(pr["skybot_tno_hits"]) == 0, f"SkyBoT TNO hit at {t}")
        check(float(pr["oc_sky_as"]) <= 0.11, f"CFHT residual > 0.11 arcsec at {t}")

    # 5. Keplerian orbital identities & Bowell HG photometry
    orb = orbits[0]
    cr = catalog[0]
    check(orb["packed"] == "_PN00Jw", "packed designation mismatch")
    a = float(orb["a"])
    e = float(orb["e"])
    q = float(orb["q"])
    q_ap = float(orb["Q"])
    m0 = float(orb["M0"])
    n_val = float(orb["n"])
    p_yr = float(orb["P_yr"])
    r_bary = float(orb["r_bary_au"])

    check(abs(q - a * (1.0 - e)) < 1e-3, "q != a(1-e)")
    check(abs(q_ap - a * (1.0 + e)) < 2e-3, "Q != a(1+e)")
    n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
    check(abs(n_val - n_calc) < 2e-7, f"mean motion n mismatch ({n_val} vs {n_calc})")
    p_calc = 360.0 / (n_calc * 365.25)
    check(abs(p_yr - p_calc) < 0.05, f"period P_yr mismatch ({p_yr} vs {p_calc:.2f})")
    r_calc = solve_kepler_r(a, e, m0)
    check(abs(r_bary - r_calc) < 5e-3, f"r_bary mismatch ({r_bary} vs {r_calc:.5f})")

    check(abs(float(cr["a_au"]) - a) < 1e-5, "catalog a_au mismatch")
    check(abs(float(cr["q_au"]) - q) < 1e-5, "catalog q_au mismatch")
    gold_bary = diag["orbits_de441_10body"]["gold_4opp_clean_unweighted"]["barycentric"]
    check(abs(float(gold_bary["a_au"]) - a) < 1e-4, "diagnostics a_au mismatch")
    check(diag["cold_start_looo"]["pass"] is True, "LOOO pass must be True")

    h_r = float(cr["H_r_hg"])
    h_i = float(cr["H_i_hg"])
    h_v = float(cr["H_V_adopted_hg"])
    check(abs((h_r - h_i) - float(cr["r_minus_i_mag"])) < 0.002, "r - i color mismatch")
    check(abs((h_v - h_r) - 0.25) < 0.001, "H_V - H_r != 0.25")
    d_lo = diam_km(h_v, 0.20)
    d_hi = diam_km(h_v, 0.04)
    check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.1, f"D_lo mismatch ({d_lo:.2f})")
    check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.1, f"D_hi mismatch ({d_hi:.2f})")

    # 6. Finding Markdown structure and frontmatter parity
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")
    check("a: 148.58427" in fm, "frontmatter viewer_data.el.a mismatch")
    check("epoch: 2456567.423045" in fm, "frontmatter viewer_data.el.epoch mismatch")
    check(EXPECTED_SUBMISSION_ID in fm and EXPECTED_SUBMISSION_ID in body, "submission ID missing in MD")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    check(len(obs_jds) == 28, f"frontmatter viewer_data.obs_jd expected 28 dates, got {len(obs_jds)}")
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention digest labels")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(550 <= words <= 900, f"body word count {words} outside [550, 900]")

    print(
        f"PASS: {SLUG} | 2025 NM669 (_PN00Jw) | 20 CFHT (568) rows across 4 PI blocks | "
        f"3 WebPs <= 148 KB | 5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
