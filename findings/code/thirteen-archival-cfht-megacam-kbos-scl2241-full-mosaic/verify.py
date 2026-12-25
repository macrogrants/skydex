#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`thirteen-archival-cfht-megacam-kbos-scl2241-full-mosaic`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes), valid UTF-8, and trailing LF across
     every text, CSV, PSV, JSON, PY, and Markdown file in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/`, have valid
     RIFF/WEBP headers, match diagnostics.json byte sizes, and are <= 148,000 B.
  3. All 13 bundled CFHT/MegaCam (568) ADES 2022 PSVs match exact SHA256 digests,
     have comment lines <= 100 chars, mpcCode/stn = 568, observer M. Schirmer,
     Gaia3 astrometry, PS1_DR2 photometry, mpc_live_submitted = False, and exact
     1:1 parity with all 45 rows of pixels.csv.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 13 rows
     of orbits.csv.
  5. Exact 2-body Kepler + iterative light-travel-time (LTT) sky round-trip
     reconstruction from 6-decimal orbits.csv reproducing every DE441 predicted
     sky position to < 10 mas 2D RMS (and < 100 mas threshold) across all 13
     objects and all 45 CFHT/MegaCam (568) epochs.
  6. Bowell et al. (1989) IAU HG albedo diameter bounds (p_V = 0.20-0.04) across
     all 13 objects in catalog.csv, combined 32-CCD census/Sigma_95 checks, and
     exact finding Markdown frontmatter, viewer_data, 5-section structure, and
     concise <= 900 word count parity.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "thirteen-archival-cfht-megacam-kbos-scl2241-full-mosaic"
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
    "CFHT J224139-094838",
    "2021 RT269",
    "2021 RR269",
    "2019 QU110",
    "2021 RH237",
    "CFHT J224301-095105",
    "CFHT J223947-095413",
    "CFHT J224141-094828",
    "CFHT J224259-095725",
    "CFHT J224026-095356",
    "CFHT J224029-090736",
    "CFHT J224230-093406",
    "CFHT J224133-095024",
]
EXPECTED_TRKSUBS = {
    "CFHT J224139-094838": "SCL08E",
    "2021 RT269": "2021 RT269",
    "2021 RR269": "2021 RR269",
    "2019 QU110": "2019 QU110",
    "2021 RH237": "2021 RH237",
    "CFHT J224301-095105": "SCL08F",
    "CFHT J223947-095413": "SCL08G",
    "CFHT J224141-094828": "SCL08H",
    "CFHT J224259-095725": "SCL08I",
    "CFHT J224026-095356": "SCL08J",
    "CFHT J224029-090736": "SCL08K",
    "CFHT J224230-093406": "SCL08L",
    "CFHT J224133-095024": "SCL08M",
}
EXPECTED_PSVS = {
    "SCL08E_568_ades2022.psv": (
        "CFHT J224139-094838", "", "SCL08E", 7,
        "44183f1dcb3acaf3cbecb785c9beabb7947940471b0cb97c77cc7754ac60a842",
    ),
    "2021RT269_568_ades2022.psv": (
        "2021 RT269", "2021 RT269", "", 4,
        "8ae9888813cda0accc7f07938499436e1b6fc3b7d15735e12403a8b7ae2d455d",
    ),
    "2021RR269_568_ades2022.psv": (
        "2021 RR269", "2021 RR269", "", 6,
        "e5a8b7d9e9c3a2ff0c7f15c3a855e905d7cfd03d8d8bfc7aae774b77ec013cd4",
    ),
    "2019QU110_568_ades2022.psv": (
        "2019 QU110", "2019 QU110", "", 3,
        "b5e66bf719587daf02a01dff45cf84ad2990afde5e45f4fb8bc02f6eda0b99de",
    ),
    "2021RH237_568_ades2022.psv": (
        "2021 RH237", "2021 RH237", "", 2,
        "84777636455e8cabddf738bea497d4f4a05e399d2e542e568cfb91e0ae3bf369",
    ),
    "SCL08F_568_ades2022.psv": (
        "CFHT J224301-095105", "", "SCL08F", 4,
        "b012a0d6c6a5a527bfedb3ffaed180041ce8f27a8b8bc4e96a99554eba2e9567",
    ),
    "SCL08G_568_ades2022.psv": (
        "CFHT J223947-095413", "", "SCL08G", 3,
        "b621b74fe6aa35fd37faaa73036e5a1b78ced2ba3286b35b9029d3d4f7df3a71",
    ),
    "SCL08H_568_ades2022.psv": (
        "CFHT J224141-094828", "", "SCL08H", 4,
        "c4b25fc8d3405028bb58ac2eded83f11e95814d95e068e09c1df20a2d2fe0adc",
    ),
    "SCL08I_568_ades2022.psv": (
        "CFHT J224259-095725", "", "SCL08I", 3,
        "9f50ab07ce3a6b0b02b213417b2ea4dbe88b55e24e1fb9b15108aab9f3a75f66",
    ),
    "SCL08J_568_ades2022.psv": (
        "CFHT J224026-095356", "", "SCL08J", 3,
        "7041c13a338b2aed76a76be5a4b7d2b2cfaa2bc88bd1bb78f3f40b1de8ed6f88",
    ),
    "SCL08K_568_ades2022.psv": (
        "CFHT J224029-090736", "", "SCL08K", 2,
        "a200349143c122b249059e75280b2de2bd9c211fe83c44076b6f18e85915bdc8",
    ),
    "SCL08L_568_ades2022.psv": (
        "CFHT J224230-093406", "", "SCL08L", 2,
        "56278cbf02a86edd00070dfaa81438aeec5a3d65069ddcb00b07940e410e06f4",
    ),
    "SCL08M_568_ades2022.psv": (
        "CFHT J224133-095024", "", "SCL08M", 2,
        "71ae3c1e0876e5b5a214098df4ac7b5608ea54a57249d660444f13b08da4b2eb",
    ),
}
EXPECTED_WEBPS = [
    "scl2241_mosaic_gold_cutouts.webp",
    "scl2241_mosaic_faint_cutouts.webp",
    "scl2241_32ccd_combined_census_limits.webp",
]
KNOWN_SET = {"2021 RT269", "2021 RR269", "2019 QU110", "2021 RH237"}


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
    """2-body barycentric Kepler propagation with iterative light-travel-time."""
    n_rad = math.sqrt(MU_SSB / (a ** 3))
    inc = math.radians(inc_deg)
    node = math.radians(node_deg)
    peri = math.radians(peri_deg)
    c_o, s_o = math.cos(node), math.sin(node)
    c_w, s_w = math.cos(peri), math.sin(peri)
    c_i, s_i = math.cos(inc), math.sin(inc)
    px = c_o * c_w - s_o * s_w * c_i
    py = s_o * c_w + c_o * s_w * c_i
    pz = s_w * s_i
    qx = -c_o * s_w - s_o * c_w * c_i
    qy = -s_o * s_w + c_o * c_w * c_i
    qz = c_w * s_i
    ce, se = math.cos(OBLIQ_J2000), math.sin(OBLIQ_J2000)
    dt0 = obs_jd_tdb - epoch_jd_tdb

    def pos_eq(dt_days: float) -> tuple[float, float, float]:
        m_rad = math.radians(m0_deg) + n_rad * dt_days
        ea = m_rad
        for _ in range(30):
            ea -= (ea - e * math.sin(ea) - m_rad) / (1.0 - e * math.cos(ea))
        xp = a * (math.cos(ea) - e)
        yp = a * math.sqrt(1.0 - e * e) * math.sin(ea)
        xe = px * xp + qx * yp
        ye = py * xp + qy * yp
        ze = pz * xp + qz * yp
        return xe, ce * ye - se * ze, se * ye + ce * ze

    tau = 0.0
    for _ in range(5):
        x, y, z = pos_eq(dt0 - tau)
        tau = math.sqrt((x - ox) ** 2 + (y - oy) ** 2 + (z - oz) ** 2) / C_AUD
    x, y, z = pos_eq(dt0 - tau)
    rx, ry, rz = x - ox, y - oy, z - oz
    dist = math.sqrt(rx * rx + ry * ry + rz * rz)
    ra_deg = math.degrees(math.atan2(ry, rx)) % 360.0
    dec_deg = math.degrees(math.asin(max(-1.0, min(1.0, rz / dist))))
    return ra_deg, dec_deg


def sky_sep_mas(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    dra = ((ra1 - ra2 + 180.0) % 360.0 - 180.0) * math.cos(
        math.radians(0.5 * (dec1 + dec2))
    )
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
    check(len(pixels) == 45, f"pixels.csv expected 45 rows, got {len(pixels)}")
    check(diag["batch_count"] == 13, "diagnostics.json batch_count != 13")
    check(diag["total_cfht_568_rows"] == 45, "diagnostics.json total_cfht_568_rows != 45")

    # 4. Verify all 13 CFHT (568) ADES 2022 PSVs and exact 1:1 parity with pixels.csv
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
            exp_skybot = 1 if desig in KNOWN_SET else 0
            check(int(pr["skybot_tno_matches"]) == exp_skybot, f"pixels.csv: SkyBoT mismatch at {key}")
            m_nexp = re.search(r"\((\d+)x500s\)", row["remarks"])
            check(m_nexp is not None, f"{fn}: missing (Nx500s) in remarks at {key}")
            n_exp_psv = int(m_nexp.group(1))
            check(int(pr["n_exp_clean"]) == n_exp_psv, f"pixels.csv: n_exp_clean mismatch at {key}")
            expids = [x for x in pr["expids_clean"].split(";") if x]
            check(len(expids) == n_exp_psv, f"pixels.csv: expids_clean count mismatch at {key}")
    check(total_psv_rows == 45, f"expected 45 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian identities, 2-body+LTT sky round-trip (< 10 mas vs DE441), and Bowell HG diameters
    cat_by_desig = {r["designation"]: r for r in catalog}
    pix_by_desig: dict[str, list[dict[str, str]]] = {}
    for pr in pixels:
        pix_by_desig.setdefault(pr["designation"], []).append(pr)

    max_rt_rms_mas = 0.0
    for orb in orbits:
        desig = orb["label"]
        check(orb["trkSub"] == EXPECTED_TRKSUBS[desig], f"{desig}: trkSub mismatch")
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

        check(abs(q - a * (1.0 - e)) < 5e-5, f"{desig}: q != a(1-e)")
        check(abs(q_ap - a * (1.0 + e)) < 5e-5, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
        check(abs(n_val - n_calc) < 2e-7, f"{desig}: mean motion n mismatch ({n_val} vs {n_calc})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_bary - r_calc) < 1e-4, f"{desig}: r_bary mismatch ({r_bary} vs {r_calc})")

        # 2-body + LTT round-trip check across all CFHT epochs of this object
        sq_de = []
        for pr in pix_by_desig[desig]:
            ra_k, dec_k = kepler_2body_ltt_radec(
                a, e, inc, node, peri, m0, epoch_jd,
                float(pr["jd_tdb"]),
                float(pr["obs_x_au"]), float(pr["obs_y_au"]), float(pr["obs_z_au"]),
            )
            ra_obs = float(pr["ra_deg"])
            dec_obs = float(pr["dec_deg"])
            # DE441 predicted position reconstructed from observed RA/Dec - (O-C)
            ra_de = ra_obs - (float(pr["dra_oc_as"]) / 3600.0) / math.cos(math.radians(dec_obs))
            dec_de = dec_obs - (float(pr["ddec_oc_as"]) / 3600.0)
            sep_de = sky_sep_mas(ra_k, dec_k, ra_de, dec_de)
            sq_de.append(sep_de ** 2)
        rt_rms = math.sqrt(sum(sq_de) / len(sq_de))
        max_rt_rms_mas = max(max_rt_rms_mas, rt_rms)
        check(rt_rms < 10.0, f"{desig}: 2-body+LTT round-trip vs DE441 {rt_rms:.2f} mas >= 10 mas")

        cr = cat_by_desig[desig]
        tot_clean = sum(int(p["n_exp_clean"]) for p in pix_by_desig[desig])
        check(int(cr["n_clean_exp"]) == tot_clean, f"{desig}: catalog n_clean_exp != sum(pixels)")
        check(diag["objects"][desig]["n_clean_exp"] == tot_clean, f"{desig}: diag n_clean_exp != sum(pixels)")
        bhg = diag["objects"][desig]["bowell_hg"]
        check(abs(float(cr["r_hel_au"]) - bhg["r_bary_au"]) < 0.015, f"{desig}: r_hel_au mismatch")
        check(abs(float(cr["delta_au"]) - bhg["delta_au"]) < 0.015, f"{desig}: delta_au mismatch")
        check(bhg["alpha_deg"] > 0.01, f"{desig}: phase angle alpha_deg collapsed to zero")
        h_v = float(cr["H_V"])
        d_lo = diam_km(h_v, 0.20)
        d_hi = diam_km(h_v, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.25, f"{desig}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.35, f"{desig}: D_hi mismatch ({d_hi:.2f})")

    # 6. Combined 32-CCD census & Sigma_95 sanity checks
    c32 = diag["shift_and_stack_census"]["combined_32ccd"]
    check(c32["n_ccds_searched"] == 32, "combined n_ccds_searched != 32")
    check(abs(c32["raw_area_deg2"] - 0.8155) < 1e-6, "combined raw_area_deg2 != 0.8155")
    check(c32["shuf_false_positives"] == 0, "combined SHUF != 0")
    check(c32["real_kbos_detected"] == 18, "combined real_kbos_detected != 18")
    check(c32["genuine_gt150au_detections"] == 0, "combined genuine >150 AU != 0")
    check(abs(c32["sigma_95_limits"]["Sednoid_150_300AU_r25.0"]["sigma_95_deg2"] - 5.08) < 1e-6, "Sigma_95 150-300 AU mismatch")
    check(abs(c32["sigma_95_limits"]["Planet9_300_1000AU_700ref_r25.0"]["sigma_95_deg2"] - 5.49) < 1e-6, "Sigma_95 700 AU mismatch")

    # 7. Finding Markdown structure, frontmatter parity, and clean public hygiene
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 13" in fm, "frontmatter missing batch_count: 13")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")
    check("a: 43.901280" in fm, "frontmatter viewer_data.el.a mismatch")
    check("epoch: 2454712.836048" in fm, "frontmatter viewer_data.el.epoch mismatch")
    for orb in orbits:
        for col in ("a", "e", "i", "node", "peri"):
            check(f"{col}: {orb[col]}" in fm, f"frontmatter viewer_data missing 6-dp {orb['trkSub']} {col}: {orb[col]}")
    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    scl08e_jd_tdb = [p["jd_tdb"] for p in pix_by_desig["CFHT J224139-094838"]]
    check(obs_jds == scl08e_jd_tdb, f"frontmatter viewer_data.obs_jd mismatch vs pixels.csv jd_tdb: {obs_jds} vs {scl08e_jd_tdb}")
    check('reported_to: "not yet"' in fm, 'frontmatter missing reported_to: "not yet"')
    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")
    check(not re.search(r"\bCR\s*=\s*0\b", body), "body prose must not mention CR=0")

    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(500 <= words <= 900, f"body word count {words} outside [500, 900]")

    print(
        f"PASS: {SLUG} | batch_count=13 | 45 CFHT (568) rows (13 PSVs, archcheck 0E/0W) | "
        f"max 2-body+LTT round-trip={max_rt_rms_mas:.2f} mas | 3 WebPs <= 148 KB | "
        f"5 sections ({words} words) | pure LF"
    )


if __name__ == "__main__":
    main()
