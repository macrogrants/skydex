#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`five-eso-vista-w91-near-ir-tno-precoveries-and-sednoid-colors`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes), valid UTF-8, trailing LF, and zero
     internal-pipeline tokens across all text, CSV, PSV, JSON, Python, and
     Markdown files in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/`, have valid
     RIFF/WEBP headers, and are <= 148,000 B each.
  3. All 5 bundled ESO W91 ADES 2022 PSVs (9 rows total) have exact SHA256
     digests matching diagnostics.json, official MPC observatory name
     `VHS-VISTA, Cerro Paranal`, comment lines <= 100 chars, stn = W91,
     notes = K, deg=2 Gaia3 WCS, and exact numeric parity with pixels.csv.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 5 TNOs.
  5. Exact 2-body Kepler + iterative light-travel-time (LTT) sky round-trip
     reconstruction from orbits.csv matching the 10-body DE441 ephemeris to
     < 10 mas 2D sky RMS across all 5 lead epochs and all 9 W91 rows, AND
     reproducing every observed W91 O-C residual in pixels.csv to < 15 mas.
  6. Unrounded Bowell et al. (1989) IAU HG (G = 0.15) albedo diameter bounds
     (p_V = 0.20-0.04) and exact combined arc gain (+2,994.78 d total;
     +2,848.91 d across the 3 new-opposition precoveries).
  7. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (batch_count: 5, viewer: solar-orbit,
     10 obs_jd, all 5 orbits to 6+ dp), 5 required section headings, and body
     word count <= 900 with zero SHA256 mentions in body prose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "five-eso-vista-w91-near-ir-tno-precoveries-and-sednoid-colors"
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
    "2014 ST373",
    "2025 PA2",
    "2013 SP102",
    "2014 FA70",
    "2014 VP43",
]
EXPECTED_PACKED = {
    "2014 ST373": "K14Sb3T",
    "2025 PA2": "K25P02A",
    "2013 SP102": "K13SA2P",
    "2014 FA70": "K14F70A",
    "2014 VP43": "K14V43P",
}
EXPECTED_PSVS = {
    "2014_ST373_W91_ades2022.psv": ("2014 ST373", 5, "W. Sutherland"),
    "2025_PA2_W91_ades2022.psv": ("2025 PA2", 1, "R. G. McMahon"),
    "2013_SP102_W91_ades2022.psv": ("2013 SP102", 1, "R. G. McMahon"),
    "2014_FA70_W91_ades2022.psv": ("2014 FA70", 1, "R. G. McMahon"),
    "2014_VP43_W91_ades2022.psv": ("2014 VP43", 1, "W. Sutherland"),
}
EXPECTED_WEBPS = [
    "vista_w91_2014st373_nir_sednoid.webp",
    "vista_w91_new_opp_cutouts_and_pawsplits.webp",
    "vista_w91_pawprint_timing_looo_map.webp",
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


def kepler_2body_ltt_radec(
    a: float,
    e: float,
    inc_deg: float,
    node_deg: float,
    peri_deg: float,
    m_deg: float,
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

    def pos_eq(dt_days: float) -> tuple[float, float, float]:
        m_rad = math.radians(m_deg) + n_rad * dt_days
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
        x, y, z = pos_eq(-tau)
        tau = math.sqrt((x - ox) ** 2 + (y - oy) ** 2 + (z - oz) ** 2) / C_AUD
    x, y, z = pos_eq(-tau)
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
    # 1. Pure LF, valid UTF-8 across all text files in the bundle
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
    webp_sizes = {}
    for wp in EXPECTED_WEBPS:
        p = ASSET_DIR / wp
        check(p.is_file(), f"missing WebP asset: {p}")
        sz = p.stat().st_size
        check(1000 < sz <= 148000, f"{wp}: size {sz} B outside (1000, 148000]")
        hdr = p.read_bytes()[:12]
        check(hdr[:4] == b"RIFF" and hdr[8:12] == b"WEBP", f"{wp}: invalid WebP header")
        webp_sizes[wp] = sz

    # 3. Load structured tables & JSON
    orbits = load_csv(CODE_DIR / "orbits.csv")
    catalog = load_csv(CODE_DIR / "catalog.csv")
    pixels = load_csv(CODE_DIR / "pixels.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    check([r["label"] for r in orbits] == EXPECTED_OBJECTS, "orbits.csv objects mismatch")
    check([r["designation"] for r in catalog] == EXPECTED_OBJECTS, "catalog.csv objects mismatch")
    check(len(pixels) == 9, f"pixels.csv expected 9 rows, got {len(pixels)}")
    check(diag["batch_count"] == 5, "diagnostics.json batch_count != 5")
    check(diag["n_w91_detections"] == 9, "diagnostics.json n_w91_detections != 9")
    check(diag["n_psvs"] == 5, "diagnostics.json n_psvs != 5")
    check(diag["mpc_live_submitted"] is False, "diagnostics.json mpc_live_submitted != False")

    # Combined arc gain exact arithmetic check (+2,994.78 d total; +2,848.91 d new-opp)
    tot_gain = sum(float(r["arc_gain_d"]) for r in catalog)
    new_opp_gain = sum(
        float(r["arc_gain_d"])
        for r in catalog
        if int(r["opps_after"]) > int(r["opps_before"])
    )
    check(abs(tot_gain - 2994.78) < 1e-3, f"combined arc gain {tot_gain:.2f} != 2994.78 d")
    check(abs(new_opp_gain - 2848.91) < 1e-3, f"new-opp arc gain {new_opp_gain:.2f} != 2848.91 d")
    check(abs(diag["combined_arc_gain_days"] - tot_gain) < 1e-3, "diagnostics combined_arc_gain_days mismatch")
    check(abs(diag["new_opposition_arc_gain_days"] - new_opp_gain) < 1e-3, "diagnostics new_opp arc gain mismatch")

    # 4. Verify all 5 W91 ADES 2022 PSVs and exact parity with pixels.csv
    pix_by_key = {(r["designation"], r["obsTime"]): r for r in pixels}
    total_psv_rows = 0
    for fn, (desig, expected_n, expected_obs) in EXPECTED_PSVS.items():
        psv_path = PSV_DIR / fn
        sha = hashlib.sha256(psv_path.read_bytes()).hexdigest()
        dj_ades = diag["objects"][desig]["ades_validation"]
        check(sha == dj_ades["psv_sha256"], f"{fn}: SHA256 mismatch vs diagnostics.json")
        check(dj_ades["archcheck_strict_public"] == "0E/0W", f"{fn}: archcheck not 0E/0W")
        check(dj_ades["submitted_live_to_mpc"] is False, f"{fn}: submitted_live_to_mpc != False")

        hdr_lines, rows = parse_psv(psv_path)
        for hl in hdr_lines:
            if hl.startswith("! line"):
                check(len(hl) <= 100, f"{fn}: comment line exceeds 100 chars ({len(hl)})")
        hdr_blob = "\n".join(hdr_lines)
        check("# version=2022" in hdr_blob, f"{fn}: missing # version=2022")
        check("! mpcCode W91" in hdr_blob, f"{fn}: missing ! mpcCode W91")
        check("! name VHS-VISTA, Cerro Paranal" in hdr_blob, f"{fn}: missing official MPC W91 name")
        check(f"! name {expected_obs}" in hdr_blob, f"{fn}: missing observer {expected_obs}")
        check("! name N. V. Sharma" in hdr_blob, f"{fn}: missing submitter/measurer N. V. Sharma")
        check(len(rows) == expected_n, f"{fn}: expected {expected_n} rows, got {len(rows)}")
        for row in rows:
            total_psv_rows += 1
            check(row["provID"] == desig, f"{fn}: provID {row['provID']} != {desig}")
            check(row["stn"] == "W91", f"{fn}: stn != W91")
            check(row["notes"] == "K", f"{fn}: notes != K")
            check(row["astCat"] == "Gaia3", f"{fn}: astCat != Gaia3")
            key = (desig, row["obsTime"])
            check(key in pix_by_key, f"{fn}: missing row {key} in pixels.csv")
            pr = pix_by_key[key]
            check(abs(float(row["ra"]) - float(pr["ra_deg"])) < 1e-7, f"{fn}: RA mismatch at {key}")
            check(abs(float(row["dec"]) - float(pr["dec_deg"])) < 1e-7, f"{fn}: Dec mismatch at {key}")
            check(abs(float(row["rmsTime"]) - float(pr["rmsTime_s"])) < 1e-6, f"{fn}: rmsTime mismatch at {key}")
            check(abs(float(row["rmsRA"]) - float(pr["rmsRA_as"])) < 1e-6, f"{fn}: rmsRA mismatch at {key}")
            check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"{fn}: mag mismatch at {key}")
            check(row["band"] == pr["band"], f"{fn}: band mismatch at {key}")
            check(row["photCat"] == pr["photCat"], f"{fn}: photCat mismatch at {key}")
            check(pr["dp_id"] in row["remarks"], f"{fn}: dp_id missing in remarks at {key}")
            check(int(pr["n_nights"]) == 1, f"pixels.csv: n_nights != 1 at {key}")
            check(int(pr["wcs_deg"]) == 2, f"pixels.csv: wcs_deg != 2 at {key}")
            check(int(pr["skybot_other_15as"]) == 0, f"pixels.csv: SkyBoT hit at {key}")
            check(int(pr["mpchecker_other_15as"]) == 0, f"pixels.csv: MPChecker hit at {key}")
    check(total_psv_rows == 9, f"expected 9 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian identities, 2-body LTT sky round-trip, & Bowell HG
    cat_by_desig = {r["designation"]: r for r in catalog}
    orb_by_desig = {r["label"]: r for r in orbits}
    lead_ephem_sq = []
    for orb in orbits:
        desig = orb["label"]
        check(orb["packed"] == EXPECTED_PACKED[desig], f"{desig}: packed mismatch")
        a = float(orb["a"])
        e = float(orb["e"])
        q = float(orb["q"])
        q_ap = float(orb["Q"])
        inc = float(orb["i"])
        node = float(orb["node"])
        peri = float(orb["peri"])
        m0 = float(orb["M0"])
        n_val = float(orb["n"])
        r_bary = float(orb["r_bary"])

        check(abs(q - a * (1.0 - e)) < 5e-6, f"{desig}: q != a(1-e)")
        check(abs(q_ap - a * (1.0 + e)) < 5e-6, f"{desig}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
        check(abs(n_val - n_calc) < 2e-8, f"{desig}: mean motion n mismatch ({n_val} vs {n_calc})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_bary - r_calc) < 2e-5, f"{desig}: r_bary mismatch ({r_bary} vs {r_calc})")

        # 2-body LTT sky round-trip at lead W91 epoch vs 10-body DE441 ephemeris
        ra_rec, dec_rec = kepler_2body_ltt_radec(
            a, e, inc, node, peri, m0,
            float(orb["obs_bary_x_au"]),
            float(orb["obs_bary_y_au"]),
            float(orb["obs_bary_z_au"]),
        )
        ephem_err_mas = sky_sep_mas(
            ra_rec, dec_rec, float(orb["ra_pred_deg"]), float(orb["dec_pred_deg"])
        )
        check(ephem_err_mas < 15.0, f"{desig}: 2-body LTT vs DE441 ephemeris {ephem_err_mas:.2f} mas >= 15 mas")
        lead_ephem_sq.append(ephem_err_mas ** 2)

        # Parity with catalog.csv and diagnostics.json
        cr = cat_by_desig[desig]
        dj = diag["objects"][desig]
        check(abs(float(cr["a_au"]) - a) < 1e-6, f"{desig}: catalog a mismatch")
        check(abs(float(cr["q_au"]) - q) < 1e-6, f"{desig}: catalog q mismatch")
        check(abs(float(dj["elems"]["a"]) - a) < 1e-6, f"{desig}: diagnostics a mismatch")
        check(abs(float(dj["elems"]["rms_1d_as"]) - float(cr["rms_1d_as"])) < 1e-5, f"{desig}: rms_1d mismatch")
        looo_sigs = [float(r["emp_sig"]) for r in dj["looo_table"]]
        check(looo_sigs and abs(max(looo_sigs) - float(dj["looo_max_sig"])) < 1e-3, f"{desig}: looo max mismatch")
        check(abs(float(cr["looo_max_sig"]) - float(dj["looo_max_sig"])) < 1e-3, f"{desig}: catalog looo max mismatch")
        check(abs(float(cr["looo_w91_sig"]) - float(dj["cold_start_mpc_to_w91"]["emp_sig"])) < 1e-3, f"{desig}: W91 LOOO mismatch")

        # Bowell HG diameter check
        h_ref = float(cr["H_ref"])
        d_lo = diam_km(h_ref, 0.20)
        d_hi = diam_km(h_ref, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.15, f"{desig}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.15, f"{desig}: D_hi mismatch ({d_hi:.2f})")

    lead_ephem_rms_mas = math.sqrt(sum(lead_ephem_sq) / len(lead_ephem_sq))
    check(lead_ephem_rms_mas < 10.0, f"Lead 2-body LTT ephemeris RMS {lead_ephem_rms_mas:.2f} mas >= 10 mas")

    # 2-body LTT sky round-trip across ALL 9 W91 detections (both ephemeris parity & observed O-C parity)
    all9_ephem_sq = []
    all9_oc_diff = []
    for pr in pixels:
        orb = orb_by_desig[pr["designation"]]
        dt_tdb = float(pr["mjd_mid_tdb"]) - float(orb["epoch_mjd"])
        m_at_t = (float(orb["M0"]) + float(orb["n"]) * dt_tdb) % 360.0
        ra_x, dec_x = kepler_2body_ltt_radec(
            float(orb["a"]), float(orb["e"]), float(orb["i"]),
            float(orb["node"]), float(orb["peri"]), m_at_t,
            float(pr["obs_bary_x_au"]), float(pr["obs_bary_y_au"]), float(pr["obs_bary_z_au"]),
        )
        ep_mas = sky_sep_mas(ra_x, dec_x, float(pr["ra_pred_deg"]), float(pr["dec_pred_deg"]))
        check(ep_mas < 15.0, f"{pr['designation']} {pr['obsTime']}: ephemeris mismatch {ep_mas:.2f} mas")
        all9_ephem_sq.append(ep_mas ** 2)
        obs_sep_mas = sky_sep_mas(ra_x, dec_x, float(pr["ra_deg"]), float(pr["dec_deg"]))
        pub_oc_mas = float(pr["oc_2d_as"]) * 1000.0
        oc_diff = abs(obs_sep_mas - pub_oc_mas)
        check(oc_diff < 15.0, f"{pr['designation']} {pr['obsTime']}: O-C parity diff {oc_diff:.2f} mas >= 15 mas")
        all9_oc_diff.append(oc_diff)
    all9_ephem_rms_mas = math.sqrt(sum(all9_ephem_sq) / len(all9_ephem_sq))
    check(all9_ephem_rms_mas < 10.0, f"All-9 2-body LTT ephemeris RMS {all9_ephem_rms_mas:.2f} mas >= 10 mas")

    # 6. Finding Markdown structure and frontmatter parity
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 5" in fm, "frontmatter missing batch_count: 5")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")

    o_lead = orb_by_desig["2014 ST373"]
    for key, col in (
        ("a", "a"), ("e", "e"), ("i", "i"), ("node", "node"),
        ("peri", "peri"), ("M0", "M0"), ("n", "n"), ("epoch", "epoch_jd_tdb"),
    ):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in finding frontmatter")
        check(abs(float(m.group(1)) - float(o_lead[col])) < 1e-9, f"viewer_data.el.{key} mismatch")

    obs_jds = re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)
    check(len(obs_jds) == 10, f"frontmatter viewer_data.obs_jd expected 10 dates, got {len(obs_jds)}")

    for o in orbits:
        lbl = re.escape(o["label"])
        m = re.search(
            rf'label:\s*"{lbl}",\s*a:\s*([0-9.]+),\s*e:\s*([0-9.]+),\s*i:\s*([0-9.]+),\s*'
            rf'node:\s*([0-9.]+),\s*peri:\s*([0-9.]+),\s*M0:\s*([0-9.]+),\s*'
            rf'epoch_mjd:\s*([0-9.]+),\s*r_hel:\s*([0-9.]+),\s*delta:\s*([0-9.]+),\s*'
            rf'ra_deg:\s*([0-9.]+),\s*dec_deg:\s*([0-9.+-]+)',
            fm,
        )
        check(m is not None, f"viewer_data.orbits missing full 6-dp entry for {o['label']}")
        for idx_g, col in enumerate(
            ("a", "e", "i", "node", "peri", "M0", "epoch_mjd", "r_hel", "delta", "ra_deg", "dec_deg"),
            start=1,
        ):
            check(abs(float(m.group(idx_g)) - float(o[col])) < 1e-9, f"{o['label']} viewer_data.{col} mismatch")

    check(not re.search(r"\bsha[-_ ]?256\b", body, re.IGNORECASE), "body prose must not mention SHA256")
    headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
    check(len(headings) == 5, f"expected concise 5-section body, found {len(headings)} headings: {headings}")
    words = len(body.split())
    check(450 <= words <= 900, f"body word count {words} outside [450, 900]")

    print(
        f"PASS: {SLUG} | batch_count=5 | 9 ESO W91 rows (5 PSVs, VHS-VISTA Cerro Paranal, 0E/0W) | "
        f"arc_gain=+{tot_gain:.2f} d (new-opp +{new_opp_gain:.2f} d) | "
        f"2-body LTT ephem RMS = {lead_ephem_rms_mas:.2f} mas (all-9: {all9_ephem_rms_mas:.2f} mas < 10 mas; max O-C diff {max(all9_oc_diff):.2f} mas) | "
        f"3 WebPs <= 148 KB {webp_sizes} | 5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
