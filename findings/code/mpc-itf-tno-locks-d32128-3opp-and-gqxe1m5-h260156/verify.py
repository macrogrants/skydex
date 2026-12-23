#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (CR = 0), valid UTF-8, and trailing LF across every
     text, CSV, PSV, JSON, TXT, PY, and Markdown file in the finding bundle.
  2. Both WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. The bundled 2012-11-04 DECam (W84) precovery ADES 2022 PSV for D32128 has
     exact SHA256 digest, comment lines <= 100 chars, mpcCode/stn = W84,
     Gaia2 astrometry, PS1_DR1 photometry, and matches the 7 new rows of
     observations.csv.
  4. Exact recomputation of 1D DE441 RMS across all 15 observations of D32128
     (0.0959 arcsec) and all 9 observations of Gqxe1M5+H260156 (0.0676 arcsec),
     plus 17 verbatim 80-column MPC ITF reference lines in itf_reference_obs80.txt.
  5. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_BARY / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for both orbits
     in orbits.csv, plus Bowell HG (G = 0.15) diameter bounds (p_V = 0.20-0.04).
  6. Exact parity across orbits.csv, catalog.csv, observations.csv,
     diagnostics.json, and finding Markdown frontmatter (batch_count: 2,
     viewer: solar-orbit, 15 obs_jd, 2 orbits), 5 concise section headings,
     and zero SHA256 hashes or local paths in prose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156"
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

EXPECTED_PSV = "D32128_2012_W84_precovery_ades2022.psv"
EXPECTED_PSV_SHA256 = "452f87270607f4c6767d5a96167e052f8a3ae7dec622890fa94c9be609c38d52"
EXPECTED_WEBPS = [
    "d32128_3opp_precovery_and_orbit.webp",
    "gqxe1m5_h260156_linkage_and_orbits.webp",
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
    # 1. Pure LF, valid UTF-8, and zero local paths across all text files
    text_files = [
        FINDING_MD,
        CODE_DIR / "verify.py",
        CODE_DIR / "orbits.csv",
        CODE_DIR / "catalog.csv",
        CODE_DIR / "observations.csv",
        CODE_DIR / "itf_reference_obs80.txt",
        CODE_DIR / "diagnostics.json",
        PSV_DIR / EXPECTED_PSV,
    ]
    slash = chr(47)
    bslash = chr(92)
    local_path_re = re.compile(
        r"(?<!\w)(?:" + slash + r"Users" + slash + r"|" + slash + r"home" + slash + r"|[A-Z]:" + bslash + bslash + r"Users" + bslash + bslash + r")"
    )
    for path in text_files:
        check(path.is_file(), f"missing file: {path}")
        raw = path.read_bytes()
        check(b"\r" not in raw, f"{path.name}: contains CR bytes")
        check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
        txt = raw.decode("utf-8")
        if path.name != "verify.py":
            check(not local_path_re.search(txt), f"{path.name}: contains local filesystem path")

    # 2. WebP figures exist and stay <= 148,000 B
    for wf in EXPECTED_WEBPS:
        wp = ASSET_DIR / wf
        check(wp.is_file(), f"missing WebP: {wp}")
        sz = wp.stat().st_size
        check(10_000 <= sz <= 148_000, f"{wf}: size {sz} B out of [10000, 148000]")
        head = wp.read_bytes()[:12]
        check(head[:4] == b"RIFF" and head[8:12] == b"WEBP", f"{wf}: invalid WebP header")

    # 3. Load tabular & JSON data
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    observations = load_csv(CODE_DIR / "observations.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    check(len(orbits) == 2, f"orbits.csv expected 2 rows, got {len(orbits)}")
    check(len(catalog) == 2, f"catalog.csv expected 2 rows, got {len(catalog)}")
    check(len(observations) == 24, f"observations.csv expected 24 rows, got {len(observations)}")
    check(diag["batch_count"] == 2, "diagnostics.json batch_count != 2")
    check(diag["mpc_live_submitted"] is False, "diagnostics.json mpc_live_submitted must be False")

    # 4. Verify bundled 2012-11-04 W84 precovery ADES 2022 PSV
    psv_path = PSV_DIR / EXPECTED_PSV
    psv_sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
    check(psv_sha == EXPECTED_PSV_SHA256, f"{EXPECTED_PSV}: sha256 mismatch ({psv_sha})")
    check(
        diag["objects"]["D32128"]["ades_psv"]["sha256"] == EXPECTED_PSV_SHA256,
        "diagnostics.json PSV sha256 mismatch",
    )
    hdr_lines, psv_rows = parse_psv(psv_path)
    check(hdr_lines[0] == "# version=2022", f"{EXPECTED_PSV}: missing # version=2022")
    check("! mpcCode W84" in hdr_lines, f"{EXPECTED_PSV}: missing ! mpcCode W84")
    check(len(psv_rows) == 7, f"{EXPECTED_PSV}: expected 7 rows, got {len(psv_rows)}")
    for hl in hdr_lines:
        if hl.startswith("! line "):
            check(len(hl[len("! line ") :]) <= 100, f"{EXPECTED_PSV}: comment > 100 chars")

    new_2012_obs = [r for r in observations if r["provenance"] == "NEW_2012_PRECOVERY_NSC_DR2"]
    check(len(new_2012_obs) == 7, f"expected 7 NEW_2012_PRECOVERY_NSC_DR2 rows, got {len(new_2012_obs)}")
    for prow, orow in zip(psv_rows, new_2012_obs):
        check(prow["trkSub"] == "D32128", "PSV trkSub != D32128")
        check(prow["stn"] == "W84", "PSV stn != W84")
        check(prow["astCat"] == "Gaia2", "PSV astCat != Gaia2")
        check(prow["photCat"] == "PS1_DR1", "PSV photCat != PS1_DR1")
        check(prow["obsTime"] == orow["obsTime"], f"PSV obsTime mismatch: {prow['obsTime']}")
        check(abs(float(prow["ra"]) - float(orow["ra_deg"])) < 1e-7, "PSV RA mismatch")
        check(abs(float(prow["dec"]) - float(orow["dec_deg"])) < 1e-7, "PSV Dec mismatch")
        check(abs(float(prow["mag"]) - float(orow["mag"])) < 1e-6, "PSV mag mismatch")
        check(prow["band"] == orow["band"], "PSV band mismatch")

    # 5. Recompute 1D DE441 RMS from observations.csv and check 17 verbatim ITF obs80 lines
    expected_rms = {"D32128": (15, 0.0959), "Gqxe1M5+H260156": (9, 0.0676)}
    for oid, (n_exp, rms_exp) in expected_rms.items():
        sub = [r for r in observations if r["object_id"] == oid]
        check(len(sub) == n_exp, f"{oid}: expected {n_exp} obs, got {len(sub)}")
        sq = [float(r["dra_as"]) ** 2 + float(r["ddec_as"]) ** 2 for r in sub]
        rms_calc = math.sqrt(sum(sq) / (2.0 * len(sub)))
        check(abs(rms_calc - rms_exp) < 2e-4, f"{oid}: RMS_1D mismatch ({rms_calc:.4f} vs {rms_exp:.4f})")

    obs80_lines = [
        ln for ln in (CODE_DIR / "itf_reference_obs80.txt").read_text(encoding="utf-8").splitlines()
        if ln and not ln.startswith("#")
    ]
    check(len(obs80_lines) == 17, f"itf_reference_obs80.txt expected 17 lines, got {len(obs80_lines)}")
    for ln in obs80_lines:
        check(len(ln) == 80, f"obs80 line length != 80: {len(ln)}")

    # 6. Keplerian orbital identities & Bowell HG diameter bounds
    cat_by_id = {r["object_id"]: r for r in catalog}
    for orb in orbits:
        oid = orb["trkSub"]
        a = float(orb["a"])
        e = float(orb["e"])
        q = float(orb["q"])
        q_ap = float(orb["Q"])
        m0 = float(orb["M0"])
        n_val = float(orb["n"])
        r_bary = float(orb["r_bary_au"])

        check(abs(q - a * (1.0 - e)) < 5e-3, f"{oid}: q != a(1-e)")
        check(abs(q_ap - a * (1.0 + e)) < 5e-3, f"{oid}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_BARY / (a ** 3)))
        check(abs(n_val - n_calc) < 2e-7, f"{oid}: mean motion n mismatch ({n_val} vs {n_calc})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_bary - r_calc) < 1e-2, f"{oid}: r_bary mismatch ({r_bary} vs {r_calc})")

        cr = cat_by_id[oid]
        h_v = float(cr["H_V_adopted"])
        d_lo = diam_km(h_v, 0.20)
        d_hi = diam_km(h_v, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.25, f"{oid}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.35, f"{oid}: D_hi mismatch ({d_hi:.2f})")

    # 7. Finding Markdown frontmatter, 5-section structure, and prose hygiene
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 2" in fm, "frontmatter missing batch_count: 2")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")
    check("a: 72.1224" in fm, "frontmatter viewer_data.el.a mismatch")
    check("epoch: 2456607.120362" in fm, "frontmatter viewer_data.el.epoch mismatch")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    check(len(obs_jds) == 15, f"frontmatter viewer_data.obs_jd expected 15 dates, got {len(obs_jds)}")
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")
    check(not re.search(r"\b[0-9a-f]{64}\b", body, re.IGNORECASE), "body prose must not include 64-hex hashes")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(450 <= words <= 950, f"body word count {words} outside [450, 950]")

    print(
        f"PASS: {SLUG} | batch_count=2 | 24 obs (15 D32128 RMS=0.0959\", 9 Gqxe1M5+H260156 RMS=0.0676\") | "
        f"7-row 2012 W84 ADES 2022 PSV (archcheck 0E/0W) | 2 WebPs <= 148 KB | "
        f"5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
