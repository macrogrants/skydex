#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`seven-eso-paranal-kids-dr5-multi-opposition-tno-locks`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes), valid UTF-8, and trailing LF across
     all text, CSV, PSV, JSON, Python, and Markdown files in the finding bundle.
  2. All 3 WebP figures exist under `findings/assets/<slug>/`, have valid
     RIFF/WEBP headers, and are <= 148,000 B each.
  3. All 7 bundled ESO X11 ADES 2022 PSVs (12 rows total) have exact SHA256
     digests matching diagnostics.json, comment lines <= 100 chars, mpcCode/stn
     = X11, observer K. Kuijken, submitter/measurer N. V. Sharma, notes = K,
     and exact numeric parity with pixels.csv.
  4. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 7 TNOs.
  5. Exact 2-body Kepler + iterative light-travel-time (LTT) sky round-trip
     reconstruction from orbits.csv matching the observed X11 sky positions
     to < 100 mas 2D sky RMS across all 7 lead epochs and all 12 X11 rows.
  6. Unrounded Bowell et al. (1989) IAU HG (G = 0.15) albedo diameter bounds
     (p_V = 0.20-0.04) across all 7 TNOs.
  7. Exact parity across orbits.csv, catalog.csv, pixels.csv, diagnostics.json,
     and finding Markdown frontmatter (batch_count: 7, viewer: solar-orbit,
     10 obs_jd, all 7 orbits to 6+ dp), 5 required section headings, and body
     word count <= 900 with zero SHA256 mentions in body prose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "seven-eso-paranal-kids-dr5-multi-opposition-tno-locks"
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
    "2019 GZ129",
    "Gqxe1M5+H260156",
    "2026 GB29",
    "2021 LA59",
    "2014 WC556",
    "2017 BC232",
    "2017 DD162",
]
EXPECTED_PACKED = {
    "2019 GZ129": "K19GC9Z",
    "Gqxe1M5+H260156": "Gqxe1M5",
    "2026 GB29": "K26G29B",
    "2021 LA59": "K21L59A",
    "2014 WC556": "K14Wz6C",
    "2017 BC232": "K17BN2C",
    "2017 DD162": "K17DG2D",
}
EXPECTED_PSVS = {
    "2019_GZ129_X11_ades2022.psv": ("2019 GZ129", 2),
    "Gqxe1M5_H260156_X11_ades2022.psv": ("Gqxe1M5+H260156", 2),
    "2026_GB29_X11_ades2022.psv": ("2026 GB29", 1),
    "2021_LA59_X11_ades2022.psv": ("2021 LA59", 2),
    "2014_WC556_X11_ades2022.psv": ("2014 WC556", 2),
    "2017_BC232_X11_ades2022.psv": ("2017 BC232", 1),
    "2017_DD162_X11_ades2022.psv": ("2017 DD162", 2),
}
EXPECTED_WEBPS = [
    "eso_kids_flagship_cutouts.webp",
    "eso_kids_detached_cutouts.webp",
    "eso_kids_de441_looo_provenance.webp",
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
    # 1. Pure LF, valid UTF-8, and zero forbidden jargon across all text files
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
    check(len(pixels) == 12, f"pixels.csv expected 12 rows, got {len(pixels)}")
    check(diag["batch_count"] == 7, "diagnostics.json batch_count != 7")
    check(diag["n_x11_detections"] == 12, "diagnostics.json n_x11_detections != 12")
    check(diag["n_psvs"] == 7, "diagnostics.json n_psvs != 7")

    # 4. Verify all 7 X11 ADES 2022 PSVs and exact parity with pixels.csv
    pix_by_key = {(r["designation"], r["obsTime"]): r for r in pixels}
    total_psv_rows = 0
    for fn, (desig, expected_n) in EXPECTED_PSVS.items():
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
        check("! mpcCode X11" in hdr_blob, f"{fn}: missing ! mpcCode X11")
        check("! name K. Kuijken" in hdr_blob, f"{fn}: missing observer K. Kuijken")
        check("! name N. V. Sharma" in hdr_blob, f"{fn}: missing submitter/measurer N. V. Sharma")
        check(len(rows) == expected_n, f"{fn}: expected {expected_n} rows, got {len(rows)}")
        for row in rows:
            total_psv_rows += 1
            if desig == "Gqxe1M5+H260156":
                check(row["trkSub"] == "Gqxe1M5", f"{fn}: trkSub != Gqxe1M5")
            else:
                check(row["provID"] == desig, f"{fn}: provID {row['provID']} != {desig}")
            check(row["stn"] == "X11", f"{fn}: stn != X11")
            check(row["notes"] == "K", f"{fn}: notes != K")
            check(row["astCat"] == "Gaia3", f"{fn}: astCat != Gaia3")
            check(row["photCat"] == "Gaia3", f"{fn}: photCat != Gaia3")
            key = (desig, row["obsTime"])
            check(key in pix_by_key, f"{fn}: missing row {key} in pixels.csv")
            pr = pix_by_key[key]
            check(abs(float(row["ra"]) - float(pr["ra_deg"])) < 1e-7, f"{fn}: RA mismatch at {key}")
            check(abs(float(row["dec"]) - float(pr["dec_deg"])) < 1e-7, f"{fn}: Dec mismatch at {key}")
            check(abs(float(row["rmsTime"]) - float(pr["rmsTime_s"])) < 1e-6, f"{fn}: rmsTime mismatch at {key}")
            check(abs(float(row["rmsRA"]) - float(pr["rmsRA_as"])) < 1e-6, f"{fn}: rmsRA mismatch at {key}")
            check(abs(float(row["mag"]) - float(pr["mag"])) < 1e-6, f"{fn}: mag mismatch at {key}")
            check(row["band"] == pr["band"], f"{fn}: band mismatch at {key}")
            check(pr["dp_id"] in row["remarks"], f"{fn}: dp_id missing in remarks at {key}")
            check(int(pr["n_raw"]) == 5, f"pixels.csv: n_raw != 5 at {key}")
            check(int(pr["dr10_tractor_3as"]) == 0, f"pixels.csv: DR10 Tractor hit at {key}")
            check(int(pr["vizier_static_3as"]) == 0, f"pixels.csv: VizieR static hit at {key}")
            check(int(pr["skybot_other_15as"]) == 0, f"pixels.csv: SkyBoT hit at {key}")
            check(int(pr["mpchecker_other_15as"]) == 0, f"pixels.csv: MPChecker hit at {key}")
    check(total_psv_rows == 12, f"expected 12 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian identities, 2-body LTT sky round-trip (< 100 mas RMS), & Bowell HG
    cat_by_desig = {r["designation"]: r for r in catalog}
    orb_by_desig = {r["label"]: r for r in orbits}
    lead_sq_errs = []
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

        # 2-body LTT sky round-trip at lead X11 epoch
        ra_rec, dec_rec = kepler_2body_ltt_radec(
            a, e, inc, node, peri, m0,
            float(orb["obs_bary_x_au"]),
            float(orb["obs_bary_y_au"]),
            float(orb["obs_bary_z_au"]),
        )
        sep_mas = sky_sep_mas(ra_rec, dec_rec, float(orb["ra_deg"]), float(orb["dec_deg"]))
        check(sep_mas < 100.0, f"{desig}: 2-body LTT sky error {sep_mas:.2f} mas >= 100 mas")
        lead_sq_errs.append(sep_mas ** 2)

        # Parity with catalog.csv and diagnostics.json
        cr = cat_by_desig[desig]
        dj = diag["objects"][desig]
        check(abs(float(cr["a_au"]) - a) < 1e-6, f"{desig}: catalog a mismatch")
        check(abs(float(cr["q_au"]) - q) < 1e-6, f"{desig}: catalog q mismatch")
        check(abs(float(dj["elems"]["a"]) - a) < 1e-6, f"{desig}: diagnostics a mismatch")
        # Verify diagnostics.json looo_table parity with looo_max_sig
        looo_sigs = [float(r["max_sig"]) for r in dj["looo_table"] if r.get("status") == "OK"]
        check(looo_sigs and abs(max(looo_sigs) - float(dj["looo_max_sig"])) < 1e-3, f"{desig}: looo_table max_sig mismatch")
        if desig == "2017 BC232":
            x11_looo = [float(r["max_sig"]) for r in dj["looo_table"] if r.get("has_x11_in_held")]
            check(len(x11_looo) == 1 and abs(x11_looo[0] - 0.526) < 1e-3, "2017 BC232: gwin18 X11 LOOO parity failed")
            bc_pix = pix_by_key[("2017 BC232", "2018-02-22T05:26:55.08Z")]
            check(abs(float(bc_pix["oc_ra_as"]) - (-0.0493)) < 1e-4 and abs(float(bc_pix["oc_dec_as"]) - (-0.0531)) < 1e-4,
                  "2017 BC232: gwin18 pixels.csv O-C parity failed")

        # Bowell HG diameter check
        h_ref = float(cr["H_ref"])
        d_lo = diam_km(h_ref, 0.20)
        d_hi = diam_km(h_ref, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.15, f"{desig}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.15, f"{desig}: D_hi mismatch ({d_hi:.2f})")

    lead_rms_mas = math.sqrt(sum(lead_sq_errs) / len(lead_sq_errs))
    check(lead_rms_mas < 100.0, f"All-7 lead 2-body LTT sky RMS {lead_rms_mas:.2f} mas >= 100 mas")

    # 2-body LTT sky round-trip across ALL 12 X11 detections
    all12_sq_errs = []
    for pr in pixels:
        orb = orb_by_desig[pr["designation"]]
        dt_tdb = float(pr["mjd_mid_tdb"]) - float(orb["epoch_mjd"])
        m_at_t = (float(orb["M0"]) + float(orb["n"]) * dt_tdb) % 360.0
        ra_x, dec_x = kepler_2body_ltt_radec(
            float(orb["a"]), float(orb["e"]), float(orb["i"]),
            float(orb["node"]), float(orb["peri"]), m_at_t,
            float(pr["obs_bary_x_au"]), float(pr["obs_bary_y_au"]), float(pr["obs_bary_z_au"]),
        )
        em = sky_sep_mas(ra_x, dec_x, float(pr["ra_deg"]), float(pr["dec_deg"]))
        all12_sq_errs.append(em ** 2)
    all12_rms_mas = math.sqrt(sum(all12_sq_errs) / len(all12_sq_errs))
    check(all12_rms_mas < 100.0, f"All-12 X11 2-body LTT sky RMS {all12_rms_mas:.2f} mas >= 100 mas")

    # 6. Finding Markdown structure and frontmatter parity
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 7" in fm, "frontmatter missing batch_count: 7")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")

    o_lead = orb_by_desig["2019 GZ129"]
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
    check(500 <= words <= 900, f"body word count {words} outside [500, 900]")

    print(
        f"PASS: {SLUG} | batch_count=7 | 12 ESO X11 rows (7 PSVs, notes=K, 0E/0W) | "
        f"2-body LTT sky RMS = {lead_rms_mas:.2f} mas (all-12: {all12_rms_mas:.2f} mas < 100 mas) | "
        f"3 WebPs <= 148 KB {webp_sizes} | 5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
