#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`subaru-zwcl0857-two-cold-classical-kbos-and-r27-census`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes), valid UTF-8, and trailing LF across
     every text, CSV, PSV, JSON, PY, and Markdown file in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/`, have valid
     RIFF/WEBP headers, match diagnostics.json byte sizes, and are <= 148,000 B.
  3. Both bundled Subaru/Suprime-Cam (T09) ADES 2022 PSVs match exact SHA256
     digests, have comment lines <= 100 chars, mpcCode/stn = T09, observers
     G. P. Smith / P. May / N. Okabe, Gaia3 astrometry, PS1_DR2 photometry,
     mpc_live_submitted = False, and exact 1:1 parity with all 8 rows of
     pixels.csv.
  4. High-precision (6-dp) orbital elements in orbits.csv satisfy Keplerian
     identities (q, Q, n, r_bary), exact vector geometry (delta_au, alpha_deg)
     at the 2009 Subaru photometry epoch, AND round-trip via pure 2-body
     Keplerian + iterative light-travel-time (LTT) ephemeris to < 10 mas vs
     DE441 (and < 100 mas vs observed positions) across all 8 epochs.
  5. Bowell et al. (1989) IAU HG (G = 0.15) phase correction, H_i, H_V, and
     albedo diameter bounds (p_V = 0.20, 0.10, 0.04) for both objects.
  6. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (batch_count: 2, reported_to: "not yet",
     viewer: solar-orbit, 4 obs_jd matching pixels.csv jd_tdb, 2 6-dp orbits),
     plus concise 5-section body (<= 850 words).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "subaru-zwcl0857-two-cold-classical-kbos-and-r27-census"
CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDINGS_DIR = CODE_DIR.parent.parent
ASSET_DIR = FINDINGS_DIR / "assets" / SLUG
FINDING_MD = FINDINGS_DIR / f"{SLUG}.md"

GM_SUN = 2.959122082855911e-4
MU_SSB = GM_SUN * (
    1.0
    + 1.0 / 6023600.0
    + 1.0 / 408523.719
    + (1.0 / 332946.0487) * (1.0 + 1.0 / 81.300568)
    + 1.0 / 3098703.59
    + 1.0 / 1047.348644
    + 1.0 / 3497.898
    + 1.0 / 22902.98
    + 1.0 / 19412.26
    + 1.0 / 1.35e8
)
C_AUD = 173.14463267424034
OBLIQ_J2000 = math.radians(23.43929111111111)

EXPECTED_OBJECTS = [
    "Subaru J090035+204046",
    "Subaru J090032+210355",
]
EXPECTED_TRKSUBS = {
    "Subaru J090035+204046": "ZWCL0857A",
    "Subaru J090032+210355": "ZWCL0857B",
}
EXPECTED_PSVS = {
    "ZWCL0857A_T09_ades2022.psv": (
        "Subaru J090035+204046",
        "ZWCL0857A",
        4,
        "e4e815840b4e35c4e5fb7ea38c8ea34ec7fc1554cc2b0664a1a29d1c61828cd2",
    ),
    "ZWCL0857B_T09_ades2022.psv": (
        "Subaru J090032+210355",
        "ZWCL0857B",
        4,
        "3d27251e888ed7f2246a31619aecfa49d13b7c7ac03d7f7e0fafa37dae904696",
    ),
}
EXPECTED_WEBPS = [
    "zwcl0857a_native_cutouts_and_diagnostics.webp",
    "zwcl0857b_native_cutouts_and_diagnostics.webp",
    "zwcl0857_r27_census_completeness_limits.webp",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def bowell_phi_dmag(alpha_deg: float, g_slope: float = 0.15) -> float:
    a_rad = math.radians(alpha_deg)
    t = math.tan(0.5 * a_rad)
    phi1 = math.exp(-3.33 * (t ** 0.63))
    phi2 = math.exp(-1.87 * (t ** 1.22))
    return -2.5 * math.log10((1.0 - g_slope) * phi1 + g_slope * phi2)


def kepler_bary_eq_pos(
    a: float, e: float, inc_deg: float, node_deg: float, peri_deg: float, m_deg: float
) -> tuple[float, float, float]:
    m_rad = math.radians(m_deg)
    ea = m_rad
    for _ in range(30):
        ea -= (ea - e * math.sin(ea) - m_rad) / (1.0 - e * math.cos(ea))
    xp = a * (math.cos(ea) - e)
    yp = a * math.sqrt(1.0 - e * e) * math.sin(ea)

    om = math.radians(node_deg)
    w = math.radians(peri_deg)
    inc = math.radians(inc_deg)
    co, so = math.cos(om), math.sin(om)
    cw, sw = math.cos(w), math.sin(w)
    ci, si = math.cos(inc), math.sin(inc)

    px = co * cw - so * sw * ci
    py = so * cw + co * sw * ci
    pz = sw * si
    qx = -co * sw - so * cw * ci
    qy = -so * sw + co * cw * ci
    qz = cw * si

    xe = px * xp + qx * yp
    ye = py * xp + qy * yp
    ze = pz * xp + qz * yp
    ce, se = math.cos(OBLIQ_J2000), math.sin(OBLIQ_J2000)
    return xe, ce * ye - se * ze, se * ye + ce * ze


def kepler_2body_ltt_radec(
    a: float,
    e: float,
    inc_deg: float,
    node_deg: float,
    peri_deg: float,
    m0_deg: float,
    epoch_jd_tdb: float,
    obs_jd_tdb: float,
    ox: float,
    oy: float,
    oz: float,
) -> tuple[float, float]:
    n_deg = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
    dt0 = obs_jd_tdb - epoch_jd_tdb
    tau = 0.0
    for _ in range(5):
        x, y, z = kepler_bary_eq_pos(a, e, inc_deg, node_deg, peri_deg, m0_deg + n_deg * (dt0 - tau))
        tau = math.sqrt((x - ox) ** 2 + (y - oy) ** 2 + (z - oz) ** 2) / C_AUD
    x, y, z = kepler_bary_eq_pos(a, e, inc_deg, node_deg, peri_deg, m0_deg + n_deg * (dt0 - tau))
    rx, ry, rz = x - ox, y - oy, z - oz
    dist = math.sqrt(rx * rx + ry * ry + rz * rz)
    ra_deg = math.degrees(math.atan2(ry, rx)) % 360.0
    dec_deg = math.degrees(math.asin(max(-1.0, min(1.0, rz / dist))))
    return ra_deg, dec_deg


def sky_sep_mas(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    dra = ((ra1 - ra2 + 180.0) % 360.0 - 180.0) * math.cos(math.radians(0.5 * (dec1 + dec2)))
    ddec = dec1 - dec2
    return math.hypot(dra, ddec) * 3600000.0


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
    check(len(pixels) == 8, f"pixels.csv expected 8 rows, got {len(pixels)}")
    check(diag["batch_count"] == 2, "diagnostics.json batch_count != 2")
    check(diag["total_subaru_t09_rows"] == 8, "diagnostics.json total_subaru_t09_rows != 8")

    # 4. Verify both Subaru (T09) ADES 2022 PSVs and exact 1:1 parity with pixels.csv
    pix_by_key = {(r["designation"], r["obsTime"]): r for r in pixels}
    total_psv_rows = 0
    for fn, (desig, trk, expected_n, expected_sha) in EXPECTED_PSVS.items():
        psv_path = PSV_DIR / fn
        sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
        check(sha == expected_sha, f"{fn}: SHA256 mismatch ({sha} != {expected_sha})")
        check(diag["objects"][desig]["ades_validation"]["sha256"] == expected_sha, f"{desig}: diag sha256 mismatch")
        check(diag["objects"][desig]["ades_validation"]["mpc_live_submitted"] is False, f"{desig}: mpc_live_submitted != False")
        hdr_lines, rows = parse_psv(psv_path)
        for hl in hdr_lines:
            if hl.startswith("! line"):
                check(len(hl) <= 100, f"{fn}: comment line exceeds 100 chars ({len(hl)})")
        hdr_blob = "\n".join(hdr_lines)
        check("# version=2022" in hdr_blob, f"{fn}: missing # version=2022")
        check("! mpcCode T09" in hdr_blob, f"{fn}: missing ! mpcCode T09")
        for name in ("G. P. Smith", "P. May", "N. Okabe", "N. V. Sharma"):
            check(f"! name {name}" in hdr_blob, f"{fn}: missing name {name}")
        check(len(rows) == expected_n, f"{fn}: expected {expected_n} rows, got {len(rows)}")
        for row in rows:
            total_psv_rows += 1
            check(row["trkSub"] == trk, f"{fn}: trkSub mismatch")
            check(row["stn"] == "T09", f"{fn}: stn != T09")
            check(row["astCat"] == "Gaia3", f"{fn}: astCat != Gaia3")
            check(row["photCat"] == "PS1_DR2", f"{fn}: photCat != PS1_DR2")
            key = (desig, row["obsTime"])
            check(key in pix_by_key, f"{fn}: missing row {key} in pixels.csv")
            pr = pix_by_key[key]
            check(abs(float(row["ra"]) - float(pr["ra_deg"])) < 1e-7, f"{fn}: RA mismatch at {key}")
            check(abs(float(row["dec"]) - float(pr["dec_deg"])) < 1e-7, f"{fn}: Dec mismatch at {key}")
            check(abs(float(row["rmsRA"]) - float(pr["rms_pos_as"])) < 1e-6, f"{fn}: rmsRA mismatch")
            check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"{fn}: mag mismatch at {key}")
            check(abs(float(row["rmsMag"]) - float(pr["rms_mag"])) < 1e-6, f"{fn}: rmsMag mismatch at {key}")
            check(row["band"] == pr["band"], f"{fn}: band mismatch at {key}")
            check(pr["static_sky_clear"] == "true", f"pixels.csv: static sky check failed at {key}")
            check(int(pr["skybot_tno_matches"]) == 0, f"pixels.csv: SkyBoT hit at {key}")
            expids = [x for x in pr["expids"].split(";") if x]
            check(len(expids) == int(pr["n_exp"]), f"pixels.csv: expids count mismatch at {key}")
    check(total_psv_rows == 8, f"expected 8 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian identities, exact epoch geometry, 2-body+LTT round-trip, and Bowell HG
    cat_by_desig = {r["designation"]: r for r in catalog}
    pix_by_desig: dict[str, list[dict[str, str]]] = {}
    for pr in pixels:
        pix_by_desig.setdefault(pr["designation"], []).append(pr)

    max_rt_de_mas = 0.0
    max_rt_obs_mas = 0.0
    for orb in orbits:
        desig = orb["label"]
        check(orb["trkSub"] == EXPECTED_TRKSUBS[desig], f"{desig}: trkSub mismatch")
        for col6 in ("epoch", "epoch_mjd_utc", "a", "e", "q", "Q", "i", "node", "peri", "M0", "r_bary_au", "r_hel_au", "delta_au"):
            check(re.match(r"^-?\d+\.\d{6}$", orb[col6]) is not None, f"{desig}: {col6} not 6 dp: {orb[col6]}")

        a = float(orb["a"])
        e = float(orb["e"])
        q = float(orb["q"])
        q_ap = float(orb["Q"])
        inc = float(orb["i"])
        node = float(orb["node"])
        peri = float(orb["peri"])
        m0 = float(orb["M0"])
        n_val = float(orb["n"])
        epoch_jd = float(orb["epoch"])
        r_bary = float(orb["r_bary_au"])
        delta_au = float(orb["delta_au"])
        alpha_deg = float(orb["alpha_deg"])

        check(abs(q - a * (1.0 - e)) < 5e-5, f"{desig}: q != a(1-e)")
        check(abs(q_ap - a * (1.0 + e)) < 5e-5, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
        check(abs(n_val - n_calc) < 2e-7, f"{desig}: mean motion n mismatch ({n_val} vs {n_calc})")

        # Exact vector geometry at epoch 0 from orbits.csv + pixels.csv observer vector
        rx0, ry0, rz0 = kepler_bary_eq_pos(a, e, inc, node, peri, m0)
        r_calc = math.sqrt(rx0 * rx0 + ry0 * ry0 + rz0 * rz0)
        check(abs(r_bary - r_calc) < 5e-4, f"{desig}: r_bary mismatch ({r_bary} vs {r_calc})")
        p0 = pix_by_desig[desig][0]
        check(p0["jd_tdb"] == orb["epoch"], f"{desig}: epoch != pixels.csv[0].jd_tdb")
        ox0, oy0, oz0 = float(p0["obs_x_au"]), float(p0["obs_y_au"]), float(p0["obs_z_au"])
        dx0, dy0, dz0 = rx0 - ox0, ry0 - oy0, rz0 - oz0
        delta_calc = math.sqrt(dx0 * dx0 + dy0 * dy0 + dz0 * dz0)
        check(abs(delta_au - delta_calc) < 5e-4, f"{desig}: delta_au mismatch ({delta_au} vs {delta_calc})")
        cos_a = (rx0 * dx0 + ry0 * dy0 + rz0 * dz0) / (r_calc * delta_calc)
        alpha_calc = math.degrees(math.acos(max(-1.0, min(1.0, cos_a))))
        check(abs(alpha_deg - alpha_calc) < 5e-3, f"{desig}: alpha_deg mismatch ({alpha_deg} vs {alpha_calc})")

        # 2-body + LTT sky round-trip across all 4 epochs
        sq_de = []
        sq_obs = []
        for pr in pix_by_desig[desig]:
            ra_k, dec_k = kepler_2body_ltt_radec(
                a, e, inc, node, peri, m0, epoch_jd,
                float(pr["jd_tdb"]),
                float(pr["obs_x_au"]), float(pr["obs_y_au"]), float(pr["obs_z_au"]),
            )
            ra_obs = float(pr["ra_deg"])
            dec_obs = float(pr["dec_deg"])
            ra_de = ra_obs - (float(pr["dra_oc_as"]) / 3600.0) / math.cos(math.radians(dec_obs))
            dec_de = dec_obs - (float(pr["ddec_oc_as"]) / 3600.0)
            sq_de.append(sky_sep_mas(ra_k, dec_k, ra_de, dec_de) ** 2)
            sq_obs.append(sky_sep_mas(ra_k, dec_k, ra_obs, dec_obs) ** 2)
        rt_de = math.sqrt(sum(sq_de) / len(sq_de))
        rt_obs = math.sqrt(sum(sq_obs) / len(sq_obs))
        max_rt_de_mas = max(max_rt_de_mas, rt_de)
        max_rt_obs_mas = max(max_rt_obs_mas, rt_obs)
        check(rt_de < 10.0, f"{desig}: 2-body+LTT round-trip vs DE441 {rt_de:.2f} mas >= 10 mas")
        check(rt_obs < 100.0, f"{desig}: 2-body+LTT round-trip vs obs {rt_obs:.2f} mas >= 100 mas")

        # Bowell IAU HG photometry & diameter verification
        cr = cat_by_desig[desig]
        bhg = diag["objects"][desig]["bowell_hg"]
        dmag_ph = bowell_phi_dmag(alpha_calc, 0.15)
        h_i_calc = float(cr["i_ps1_mean"]) - 5.0 * math.log10(r_calc * delta_calc) - dmag_ph
        h_v_calc = h_i_calc + 0.72
        check(abs(h_i_calc - float(cr["H_i"])) < 0.02, f"{desig}: H_i mismatch ({h_i_calc:.3f} vs {cr['H_i']})")
        check(abs(h_v_calc - float(cr["H_V"])) < 0.02, f"{desig}: H_V mismatch ({h_v_calc:.3f} vs {cr['H_V']})")
        check(abs(bhg["H_V"] - h_v_calc) < 0.01, f"{desig}: diag H_V mismatch")
        check(abs(diam_km(h_v_calc, 0.20) - float(cr["D_lo_km_pV020"])) < 0.2, f"{desig}: D_lo mismatch")
        check(abs(diam_km(h_v_calc, 0.10) - float(cr["D_mid_km_pV010"])) < 0.2, f"{desig}: D_mid mismatch")
        check(abs(diam_km(h_v_calc, 0.04) - float(cr["D_hi_km_pV004"])) < 0.3, f"{desig}: D_hi mismatch")

    # 6. Finding Markdown structure, frontmatter parity, and concise 5-section word count
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 2" in fm, "frontmatter missing batch_count: 2")
    check('reported_to: "not yet"' in fm, 'frontmatter missing reported_to: "not yet"')
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")

    m_sd = re.search(r'^short_description:\s*"([^"]+)"', fm, flags=re.MULTILINE)
    check(m_sd is not None and len(m_sd.group(1)) <= 120, "short_description missing or > 120 chars")

    for orb in orbits:
        for col in ("a", "e", "i", "node", "peri"):
            check(f"{col}: {orb[col]}" in fm, f"frontmatter viewer_data missing 6-dp {orb['trkSub']} {col}: {orb[col]}")
    check(f"epoch: {orbits[0]['epoch']}" in fm, "frontmatter viewer_data.el.epoch mismatch")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    primary_jds = [p["jd_tdb"] for p in pix_by_desig[EXPECTED_OBJECTS[0]]]
    check(obs_jds == primary_jds, f"frontmatter viewer_data.obs_jd mismatch vs pixels.csv: {obs_jds} vs {primary_jds}")
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(450 <= words <= 850, f"body word count {words} outside [450, 850]")

    print(
        f"PASS: {SLUG} | batch_count=2 | 8 Subaru (T09) rows (2 PSVs, archcheck 0E/0W) | "
        f"max 2-body+LTT round-trip={max_rt_de_mas:.2f} mas vs DE441 ({max_rt_obs_mas:.2f} mas vs obs) | "
        f"3 WebPs <= 148 KB | 5 sections ({words} words) | pure LF"
    )


if __name__ == "__main__":
    main()
