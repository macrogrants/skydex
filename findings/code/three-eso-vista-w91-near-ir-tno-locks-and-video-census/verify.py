#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`three-eso-vista-w91-near-ir-tno-locks-and-video-census`.

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes), valid UTF-8, and trailing LF across
     all text, CSV, PSV, JSON, Python, and Markdown files in the bundle.
  2. All 4 WebP figures exist under `findings/assets/<slug>/`, have valid
     RIFF/WEBP headers, and are <= 148,000 B each.
  3. All 3 bundled ESO W91 ADES 2022 PSVs (6 rows total) have exact SHA256
     digests matching diagnostics.json, official MPC observatory name
     `VHS-VISTA, Cerro Paranal`, comment lines <= 100 chars, stn = W91,
     notes = K, astCat = Gaia3, deg=2 WCS, and exact 1:1 parity with pixels.csv.
  4. Exact aggregate opposition upgrades (+5 new oppositions, +1 intra-opp
     extension) and combined arc gain (+1,965.62 d / +5.38 yr), plus 6/6
     same-night VIKING Y motion detections and 18/18 blank KiDS g/r/i bands.
  5. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     Kepler's equation M -> E -> r_bary, exact 2-body Kepler + iterative LTT
     sky round-trip (< 10 mas at all 3 lead epochs and < 100 mas across all 6
     W91 detections), exact triangle-inequality geometry (r_hel, delta, alpha),
     and Bowell et al. (1989) HG (G = 0.15) photometry and diameter bounds.
  6. Combined 1.0065 deg^2 (0.9244 deg^2 net) VIDEO XMM1 + ECDFS3 blind Near-IR
     Y-band census Poisson Sigma_95 = -ln(0.05) / A_eff arithmetic verification.
  7. Exact parity across orbits.csv, catalog.csv, pixels.csv, video_census.csv,
     diagnostics.json, and finding Markdown frontmatter (batch_count: 3,
     viewer: solar-orbit, reported_to: "not yet", short_description <= 120,
     7 obs_jd aligned 1:1 to JD_TDB with obs_jd[0] == el.epoch, all 3 orbits),
     5 required section headings, and body word count <= 860 with zero SHA256
     mentions in body prose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re


SLUG = "three-eso-vista-w91-near-ir-tno-locks-and-video-census"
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
    "2022 HQ19",
    "2014 WZ601",
    "2014 DM206",
]
EXPECTED_PACKED = {
    "2022 HQ19": "K22H19Q",
    "2014 WZ601": "K14Wy1Z",
    "2014 DM206": "K14DK6M",
}
EXPECTED_PSVS = {
    "2022_HQ19_W91_ades2022.psv": ("2022 HQ19", 2, "W. Sutherland"),
    "2014_WZ601_W91_ades2022.psv": ("2014 WZ601", 2, "W. Sutherland"),
    "2014_DM206_W91_ades2022.psv": ("2014 DM206", 2, "W. Sutherland"),
}
EXPECTED_WEBPS = [
    "vista_w91_hq19_wz601_cutouts_ymove.webp",
    "vista_w91_dm206_cutouts_ymove.webp",
    "vista_w91_de441_looo_and_pawprint_validation.webp",
    "vista_w91_video_1deg2_nir_census_and_tv158.webp",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def bowell_phi(alpha_deg: float, g: float = 0.15) -> float:
    th = math.tan(0.5 * math.radians(alpha_deg))
    phi1 = math.exp(-3.33 * (th ** 0.63))
    phi2 = math.exp(-1.87 * (th ** 1.22))
    return (1.0 - g) * phi1 + g * phi2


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
        CODE_DIR / "video_census.csv",
        CODE_DIR / "diagnostics.json",
        *[PSV_DIR / fn for fn in EXPECTED_PSVS],
    ]
    for path in text_files:
        check(path.is_file(), f"missing file: {path}")
        raw = path.read_bytes()
        check(b"\r" not in raw, f"{path.name}: contains CR bytes")
        check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
        raw.decode("utf-8")

    # 2. All 4 WebP assets exist, have valid headers, and are <= 148,000 B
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
    census = load_csv(CODE_DIR / "video_census.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    check([r["label"] for r in orbits] == EXPECTED_OBJECTS, "orbits.csv objects mismatch")
    check([r["designation"] for r in catalog] == EXPECTED_OBJECTS, "catalog.csv objects mismatch")
    check(len(pixels) == 6, f"pixels.csv expected 6 rows, got {len(pixels)}")
    check(len(census) == 6, f"video_census.csv expected 6 rows, got {len(census)}")
    check(diag["batch_count"] == 3, "diagnostics.json batch_count != 3")
    check(diag["n_w91_detections"] == 6, "diagnostics.json n_w91_detections != 6")
    check(diag["n_psvs"] == 3, "diagnostics.json n_psvs != 3")
    check(diag["mpc_live_submitted"] is False, "diagnostics.json mpc_live_submitted != False")

    # Aggregate opposition & arc gain checks (+5 brand-new opps, +1 intra-opp, +1,965.62 d)
    tot_new_opps = sum(int(r["new_opps_added"]) for r in catalog)
    tot_intra_opps = sum(int(r["intra_opp_extensions"]) for r in catalog)
    tot_gain = sum(float(r["arc_gain_d"]) for r in catalog)
    check(tot_new_opps == 5, f"expected +5 new oppositions, got {tot_new_opps}")
    check(tot_intra_opps == 1, f"expected +1 intra-opp extension, got {tot_intra_opps}")
    check(abs(tot_gain - 1965.62) < 1e-3, f"combined arc gain {tot_gain:.2f} != 1965.62 d")
    check(diag["verified_new_oppositions_added"] == 5, "diagnostics new opps != 5")
    check(abs(diag["combined_arc_gain_days"] - tot_gain) < 1e-3, "diagnostics arc gain mismatch")

    # 4. Verify all 3 W91 ADES 2022 PSVs and exact parity with pixels.csv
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
            check(float(pr["ymove_rec_snr"]) >= 3.2, f"pixels.csv: Y-band motion SNR too low at {key}")
            for kb in ("kids_g_snr", "kids_r_snr", "kids_i_snr"):
                check(abs(float(pr[kb])) < 3.0, f"pixels.csv: non-blank KiDS {kb} at {key}")
    check(total_psv_rows == 6, f"expected 6 total PSV rows, got {total_psv_rows}")

    # 5. Keplerian identities, 2-body LTT sky round-trip, triangle-inequality geometry & Bowell HG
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

        # Exact triangle-inequality check on (r_hel, delta, alpha_deg)
        r_hel = float(orb["r_hel"])
        delta = float(orb["delta"])
        alpha = float(orb["alpha_deg"])
        r_earth_implied = math.sqrt(
            max(0.0, r_hel**2 + delta**2 - 2.0 * r_hel * delta * math.cos(math.radians(alpha)))
        )
        check(0.97 <= r_earth_implied <= 1.03, f"{desig}: triangle-inequality r_earth={r_earth_implied:.4f} AU")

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
        check(ephem_err_mas < 10.0, f"{desig}: lead 2-body+LTT error {ephem_err_mas:.2f} mas >= 10 mas")
        lead_ephem_sq.append(ephem_err_mas ** 2)

        # Parity with catalog.csv and diagnostics.json
        cr = cat_by_desig[desig]
        dj = diag["objects"][desig]
        check(abs(float(cr["a_au"]) - a) < 1e-6, f"{desig}: catalog a mismatch")
        check(abs(float(cr["q_au"]) - q) < 1e-6, f"{desig}: catalog q mismatch")
        check(abs(float(dj["elems_lead_w91_epoch"]["a"]) - a) < 1e-6, f"{desig}: diagnostics a mismatch")
        check(abs(float(dj["elems_lead_w91_epoch"]["rms_1d_as"]) - float(cr["rms_1d_as"])) < 1e-5, f"{desig}: rms mismatch")

        # Bowell HG diameter check
        h_mpc = float(cr["H_mpc"])
        d_lo = diam_km(h_mpc, 0.20)
        d_hi = diam_km(h_mpc, 0.04)
        check(abs(d_lo - float(cr["D_lo_km_pV020"])) < 0.15, f"{desig}: D_lo mismatch ({d_lo:.2f})")
        check(abs(d_hi - float(cr["D_hi_km_pV004"])) < 0.15, f"{desig}: D_hi mismatch ({d_hi:.2f})")

    lead_ephem_rms_mas = math.sqrt(sum(lead_ephem_sq) / len(lead_ephem_sq))
    check(lead_ephem_rms_mas < 10.0, f"Lead 2-body+LTT RMS {lead_ephem_rms_mas:.2f} mas >= 10 mas")

    # 2-body LTT sky round-trip + Bowell HG photometry + triangle inequality across ALL 6 W91 rows
    all6_ephem_sq = []
    for pr in pixels:
        desig = pr["designation"]
        orb = orb_by_desig[desig]
        cr = cat_by_desig[desig]
        dt_tdb = float(pr["mjd_mid_tdb"]) - float(orb["epoch_mjd"])
        m_at_t = (float(orb["M0"]) + float(orb["n"]) * dt_tdb) % 360.0
        ra_x, dec_x = kepler_2body_ltt_radec(
            float(orb["a"]), float(orb["e"]), float(orb["i"]),
            float(orb["node"]), float(orb["peri"]), m_at_t,
            float(pr["obs_bary_x_au"]), float(pr["obs_bary_y_au"]), float(pr["obs_bary_z_au"]),
        )
        ep_mas = sky_sep_mas(ra_x, dec_x, float(pr["ra_pred_deg"]), float(pr["dec_pred_deg"]))
        check(ep_mas < 100.0, f"{desig} {pr['obsTime']}: 2-body+LTT error {ep_mas:.2f} mas >= 100 mas")
        all6_ephem_sq.append(ep_mas ** 2)

        # Photometry-epoch triangle inequality & Bowell HG parity
        rh = float(pr["r_hel_au"])
        dl = float(pr["delta_au"])
        al = float(pr["alpha_deg"])
        re_imp = math.sqrt(max(0.0, rh**2 + dl**2 - 2.0 * rh * dl * math.cos(math.radians(al))))
        check(0.97 <= re_imp <= 1.03, f"{desig} {pr['obsTime']}: triangle-inequality r_earth={re_imp:.4f} AU")
        phi = bowell_phi(al, 0.15)
        h_z_calc = float(pr["mag"]) - 5.0 * math.log10(rh * dl) + 2.5 * math.log10(phi)
        v_pred_calc = float(cr["H_mpc"]) + 5.0 * math.log10(rh * dl) - 2.5 * math.log10(phi)
        check(abs(h_z_calc - float(pr["H_Z_hg"])) < 2e-3, f"{desig}: H_Z Bowell HG mismatch")
        check(abs(v_pred_calc - float(pr["V_pred_hg"])) < 2e-3, f"{desig}: V_pred Bowell HG mismatch")
        check(abs((v_pred_calc - float(pr["mag"])) - float(pr["V_minus_Z"])) < 2e-3, f"{desig}: V-Z mismatch")

    all6_ephem_rms_mas = math.sqrt(sum(all6_ephem_sq) / len(all6_ephem_sq))
    check(all6_ephem_rms_mas < 30.0, f"All-6 2-body+LTT RMS {all6_ephem_rms_mas:.2f} mas >= 30 mas")

    # 6. VIDEO combined 1.0065 deg^2 census Poisson Sigma_95 verification
    vc = diag["video_nir_census"]
    gross_sum = vc["xmm1"]["gross_deg2"] + vc["ecdfs3"]["gross_deg2"]
    net_sum = vc["xmm1"]["net_unmasked_deg2"] + vc["ecdfs3"]["net_unmasked_deg2"]
    check(abs(gross_sum - vc["combined"]["gross_deg2"]) < 5e-4, "VIDEO combined gross area mismatch")
    check(abs(net_sum - vc["combined"]["net_unmasked_deg2"]) < 5e-4, "VIDEO combined net area mismatch")
    ln20 = -math.log(0.05)
    check(abs(ln20 / net_sum - vc["combined"]["sigma95_Yle22p5_deg2"]) < 2e-3, "VIDEO Sigma_95 Y<=22.5 mismatch")
    check(abs(ln20 / (0.5 * net_sum) - vc["combined"]["sigma95_Y50_deg2"]) < 2e-3, "VIDEO Sigma_95 Y50 mismatch")
    for cr_v in census:
        if cr_v["combined_sigma95_trackB_deg2"]:
            a_eff = float(cr_v["combined_A_eff_trackB_deg2"])
            s95_calc = ln20 / a_eff
            check(abs(s95_calc - float(cr_v["combined_sigma95_trackB_deg2"])) < 2e-3, f"video_census Sigma_95 mismatch at Y={cr_v['Y_Vega']}")

    # 7. Finding Markdown structure and frontmatter parity
    md_txt = FINDING_MD.read_text(encoding="utf-8")
    parts = md_txt.split("---", 2)
    check(len(parts) == 3, "finding markdown missing valid YAML frontmatter")
    fm, body = parts[1], parts[2]
    check("batch_count: 3" in fm, "frontmatter missing batch_count: 3")
    check("viewer: solar-orbit" in fm, "frontmatter missing viewer: solar-orbit")
    check('orcid: "0009-0007-9457-0096"' in fm, "frontmatter missing ORCID")
    check('affiliation: "Independent Researcher"' in fm, "frontmatter missing affiliation")
    check('reported_to: "not yet"' in fm, "frontmatter missing reported_to: not yet")
    check("repo: null" in fm, "frontmatter missing reproduce.repo: null")

    m_sd = re.search(r'^short_description:\s*"([^"]+)"\s*$', fm, re.M)
    check(m_sd is not None and len(m_sd.group(1)) <= 120, "short_description missing or > 120 chars")

    o_lead = orb_by_desig["2022 HQ19"]
    for key, col in (
        ("a", "a"), ("e", "e"), ("i", "i"), ("node", "node"),
        ("peri", "peri"), ("M0", "M0"), ("n", "n"), ("epoch", "epoch_jd_tdb"),
    ):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in finding frontmatter")
        check(abs(float(m.group(1)) - float(o_lead[col])) < 1e-9, f"viewer_data.el.{key} mismatch")

    obs_jds = [float(x) for x in re.findall(r"^\s*-\s+(24\d{5}\.\d{6})\s*$", fm, flags=re.MULTILINE)]
    check(len(obs_jds) == 7, f"frontmatter viewer_data.obs_jd expected 7 dates, got {len(obs_jds)}")
    check(abs(obs_jds[0] - float(o_lead["epoch_jd_tdb"])) < 1e-9, "obs_jd[0] != viewer_data.el.epoch")
    for got_jd, exp_jd in zip(obs_jds, diag["lead_object_obs_jd_tdb"]):
        check(abs(got_jd - float(exp_jd)) < 1e-9, f"obs_jd {got_jd} != diagnostics {exp_jd}")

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
    check(450 <= words <= 860, f"body word count {words} outside [450, 860]")

    print(
        f"PASS: {SLUG} | batch_count=3 | 6 ESO W91 rows (3 PSVs, VHS-VISTA Cerro Paranal, 0E/0W) | "
        f"+{tot_new_opps} new opps (+{tot_intra_opps} intra-opp) | arc_gain=+{tot_gain:.2f} d | "
        f"2-body+LTT RMS = {lead_ephem_rms_mas:.2f} mas lead / {all6_ephem_rms_mas:.2f} mas all-6 (< 100 mas) | "
        f"VIDEO 1.0065 deg^2 Sigma_95=3.24/3.46/6.48 deg^-2 | "
        f"4 WebPs <= 148 KB {webp_sizes} | 5 sections ({words} words) | pure LF (CR=0)"
    )


if __name__ == "__main__":
    main()
