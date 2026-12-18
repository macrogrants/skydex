#!/usr/bin/env python3
"""
Stdlib-only offline verification script for 2026 KX9 (6-opposition DECam + Rubin TNO precovery).

Run:
    python3 -I -W error findings/code/2026-kx9-decam-6opp-tno/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
CSV_PATH = HERE / "astrometry_18obs.csv"
JSON_PATH = HERE / "orbit_and_audit.json"
PSV_PATH = HERE / "2026_KX9_W84_ades2022.psv"
FINDING_MD = HERE.parent.parent / "2026-kx9-decam-6opp-tno.md"


def diameter_km(h_mag: float, albedo: float) -> float:
    return (1329.0 / math.sqrt(albedo)) * (10.0 ** (-0.2 * h_mag))


def parse_psv(path: pathlib.Path) -> tuple[dict[str, list[str]], list[dict[str, str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "# version=2022", "ADES PSV must start with # version=2022"
    blocks: dict[str, list[str]] = {}
    cur_block: str | None = None
    header_idx: int | None = None
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            cur_block = ln[2:].strip()
            blocks.setdefault(cur_block, [])
        elif ln.startswith("! "):
            assert cur_block is not None, f"Orphan metadata line: {ln}"
            blocks[cur_block].append(ln[2:])
            if cur_block == "comment" and ln.startswith("! line "):
                content = ln[len("! line "):]
                assert len(content) <= 100, f"ADES comment line exceeds 100 chars ({len(content)}): {content}"
        elif "|" in ln:
            header_idx = i
            break
    assert header_idx is not None, "Missing ADES PSV pipe-delimited header"
    cols = [c.strip() for c in lines[header_idx].split("|")]
    records: list[dict[str, str]] = []
    for ln in lines[header_idx + 1:]:
        if not ln.strip():
            continue
        vals = [v.strip() for v in ln.split("|")]
        assert len(vals) == len(cols), f"Column count mismatch in PSV row: {ln}"
        records.append(dict(zip(cols, vals)))
    return blocks, records


def parse_finding_viewer_block(path: pathlib.Path) -> tuple[dict[str, float], list[float], str]:
    txt = path.read_text(encoding="utf-8")
    parts = txt.split("---", 2)
    assert len(parts) == 3, "Finding markdown missing YAML frontmatter"
    fm = parts[1]
    body = parts[2]
    el: dict[str, float] = {}
    obs_jd: list[float] = []
    in_el = False
    in_jd = False
    for ln in fm.splitlines():
        if re.match(r"^\s{2}el:\s*$", ln):
            in_el, in_jd = True, False
            continue
        if re.match(r"^\s{2}obs_jd:\s*$", ln):
            in_el, in_jd = False, True
            continue
        if in_el:
            m = re.match(r"^\s{4}([A-Za-z0-9_]+):\s*([+-]?[0-9.eE+-]+)\s*$", ln)
            if m:
                el[m.group(1)] = float(m.group(2))
            else:
                in_el = False
        if in_jd:
            m = re.match(r"^\s{4}-\s*([0-9.]+)\s*$", ln)
            if m:
                obs_jd.append(float(m.group(1)))
            else:
                in_jd = False
    return el, obs_jd, body


def main() -> int:
    # 1. Load CSV and verify 18 observations (6 W84 + 12 X05) and RMS_1D / RMS_2D / arc
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 18, f"Expected 18 observations, got {len(rows)}"
    w84_rows = [r for r in rows if r["obscode"] == "W84"]
    x05_rows = [r for r in rows if r["obscode"] == "X05"]
    assert len(w84_rows) == 6 and len(x05_rows) == 12, "Expected 6 W84 + 12 X05 observations"

    mjds = [float(r["mjd_utc"]) for r in rows]
    jds = [float(r["jd_utc"]) for r in rows]
    assert mjds == sorted(mjds), "Observations must be sorted chronologically"
    arc_years = (mjds[-1] - mjds[0]) / 365.25
    assert abs(arc_years - 8.9586) < 0.001, f"Arc span mismatch: {arc_years:.5f} yr"

    dra = [float(r["oc_ra_as"]) for r in rows]
    ddec = [float(r["oc_dec_as"]) for r in rows]
    rms_1d = math.sqrt(sum(x * x + y * y for x, y in zip(dra, ddec)) / (2 * len(rows)))
    rms_2d = math.sqrt(sum(x * x + y * y for x, y in zip(dra, ddec)) / len(rows))
    assert abs(rms_1d - 0.0614) < 0.0001, f"RMS_1D mismatch: {rms_1d:.6f}"
    assert abs(rms_2d - 0.0869) < 0.0001, f"RMS_2D mismatch: {rms_2d:.6f}"

    # 2. Load JSON audit and verify orbit, chi2/dof, sensitivity, LOOO, nulls, photometry
    audit = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    orb = audit["orbit_6opp"]
    assert orb["n_obs"] == 18 and orb["dof"] == 30
    chi2_red = orb["chi2"] / orb["dof"]
    assert abs(chi2_red - 1.041) < 0.001, f"chi2/dof mismatch: {chi2_red:.4f}"
    assert abs(orb["rms_1d_as"] - rms_1d) < 0.0001
    assert abs(orb["rms_2d_as"] - rms_2d) < 0.0001

    eb = orb["elements_bary"]
    assert abs(eb["q_au"] - eb["a_au"] * (1.0 - eb["e"])) < 0.0001
    assert abs(eb["Q_au"] - eb["a_au"] * (1.0 + eb["e"])) < 0.0001
    assert abs(eb["a_au"] - 47.978925) < 1e-6
    assert abs(eb["e"] - 0.187133) < 1e-6
    assert abs(eb["i_deg"] - 25.685216) < 1e-6

    # Branch-shift kill test & drop-2019 / drop-2024 sensitivity
    sens = audit["sensitivity"]
    assert sens["branch_shift_kill_test"]["unique_global_minimum"] is True
    assert sens["branch_shift_kill_test"]["max_a_spread_au"] == 0.0
    d19 = sens["drop_2019"]
    assert d19["n_obs"] == 17 and abs(d19["rms_1d_as"] - 0.0540) < 0.0002
    assert abs(d19["delta_a_bary_au"] - (-0.000740)) < 1e-5

    # Cold-start LOOO 2026 holdout
    looo26 = audit["looo_cold_start"]["2026"]
    assert looo26["n_held_out"] == 12
    assert abs(looo26["median_sep_as"] - 0.3262) < 0.002
    assert abs(looo26["median_along_lov_sig"] - 1.00) < 0.05

    # PR #15 non-wrapping sky-shifted null histograms
    nulls = audit["sky_shifted_nulls_pr15"]
    n6 = nulls["6_frames"]
    assert n6["n_proposed"] == 2500 and n6["n_jointly_usable"] == 1385
    h_min = n6["minimum"]["joint_hit_histogram"]
    h_pf = n6["per_frame"]["joint_hit_histogram"]
    assert sum(h_min) == 1385 and sum(h_pf) == 1385
    assert sum(h_min[3:]) == 0 and sum(h_pf[3:]) == 0, "Expected 0 null hits >= 3/6"
    assert sum(nulls["drop_2019"]["minimum"]["joint_hit_histogram"]) == 1387
    assert sum(nulls["drop_2024"]["minimum"]["joint_hit_histogram"]) == 2090

    # Photometry & diameter bounds (p_V = 0.20 to 0.04)
    ph = audit["photometry_and_size"]
    d_hv_lo = diameter_km(ph["H_V_lupton"], 0.20)
    d_hv_hi = diameter_km(ph["H_V_lupton"], 0.04)
    d_hm_lo = diameter_km(ph["H_MPC"], 0.20)
    d_hm_hi = diameter_km(ph["H_MPC"], 0.04)
    assert abs(d_hv_lo - 231.9) < 0.3 and abs(d_hv_hi - 518.4) < 0.5
    assert abs(d_hm_lo - 267.3) < 0.3 and abs(d_hm_hi - 597.7) < 0.5

    # 3. Validate ADES 2022 PSV schema and exact parity with CSV W84 rows
    blocks, psv_rows = parse_psv(PSV_PATH)
    for req in ("observatory", "submitter", "observers", "measurers", "telescope", "software", "comment"):
        assert req in blocks and blocks[req], f"Missing ADES block: {req}"
    obs_names = {x.replace("name ", "").strip() for x in blocks["observers"]}
    meas_names = {x.replace("name ", "").strip() for x in blocks["measurers"]}
    assert meas_names == {"N. V. Sharma"}
    assert "N. V. Sharma" not in obs_names, "Measurer must stay separate from original FITS observers"
    assert len(psv_rows) == 6, f"Expected 6 W84 ADES rows, got {len(psv_rows)}"

    for csv_r, psv_r in zip(w84_rows, psv_rows):
        assert psv_r["provID"] == "2026 KX9"
        assert psv_r["stn"] == "W84"
        assert psv_r["mode"] == "CCD"
        assert psv_r["astCat"] == "Gaia3"
        assert psv_r["photCat"] == "PS1_DR2"
        assert psv_r["obsTime"] == csv_r["utc_mid"] and psv_r["obsTime"].endswith("Z")
        assert abs(float(psv_r["ra"]) - float(csv_r["ra_deg"])) < 1e-7
        assert abs(float(psv_r["dec"]) - float(csv_r["dec_deg"])) < 1e-7
        assert abs(float(psv_r["mag"]) - round(float(csv_r["mag_ab"]), 2)) < 0.011
        assert psv_r["band"] == csv_r["band"]

    # Quarantined epochs must stay excluded from primary CSV & PSV
    primary_exps = {int(r["expnum"]) for r in w84_rows}
    quarantined_exps = {int(q["expnum"]) for q in audit["quarantined_corroboration"]}
    assert primary_exps.isdisjoint(quarantined_exps), "Quarantined exposures leaked into primary astrometry"

    # 4. Verify parity with finding markdown frontmatter (if present)
    if FINDING_MD.is_file():
        md_el, md_jds, body = parse_finding_viewer_block(FINDING_MD)
        v_el = orb["viewer_el"]
        for k, v in v_el.items():
            assert k in md_el and abs(md_el[k] - v) < 1e-6, f"viewer_data.el[{k}] mismatch"
        assert len(md_jds) == 18
        for j_md, j_csv in zip(md_jds, jds):
            assert abs(j_md - j_csv) < 1e-5, f"obs_jd mismatch: {j_md} vs {j_csv}"
        assert len(body.split()) <= 550, f"Body word count unexpectedly high: {len(body.split())}"

    print(
        f"PASS: 2026 KX9 6-opp verification succeeded "
        f"(18 obs = 6 W84 + 12 X05; arc={arc_years:.3f} yr; "
        f"RMS_1D={rms_1d:.4f}\", RMS_2D={rms_2d:.4f}\", chi2/dof={chi2_red:.3f}; "
        f"a={eb['a_au']:.4f} AU, e={eb['e']:.6f}, q={eb['q_au']:.4f} AU, i={eb['i_deg']:.5f} deg; "
        f"D(H_V={ph['H_V_lupton']:.2f})={d_hv_lo:.0f}-{d_hv_hi:.0f} km, "
        f"D(H_MPC={ph['H_MPC']:.2f})={d_hm_lo:.0f}-{d_hm_hi:.0f} km; "
        f"nulls=0/{n6['n_jointly_usable']} >=3/6; ADES 2022 6/6 clean)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
