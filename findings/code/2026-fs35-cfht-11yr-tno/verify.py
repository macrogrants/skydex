#!/usr/bin/env python3
"""
Stdlib-only offline verification script for 2026 FS35 (11-year CFHT/MegaCam + Rubin TNO precovery).

Run:
    python3 -I -W error findings/code/2026-fs35-cfht-11yr-tno/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
CSV_PATH = HERE / "astrometry_28obs.csv"
JSON_PATH = HERE / "orbit_and_audit.json"
PSV_PATH = HERE / "2026_FS35_568_ades2022.psv"
FINDING_MD = HERE.parent.parent / "2026-fs35-cfht-11yr-tno.md"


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
    # 1. Load CSV and verify 28 observations (2 CFHT 568 + 26 Rubin X05), arc, and O - C statistics
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 28, f"Expected 28 observations, got {len(rows)}"
    cfht_rows = [r for r in rows if r["obscode"] == "568"]
    x05_rows = [r for r in rows if r["obscode"] == "X05"]
    assert len(cfht_rows) == 2 and len(x05_rows) == 26, "Expected 2 CFHT 568 + 26 X05 observations"

    mjds = [float(r["mjd_utc"]) for r in rows]
    jds = [float(r["jd_utc"]) for r in rows]
    assert mjds == sorted(mjds), "Observations must be sorted chronologically"
    arc_years = (mjds[-1] - mjds[0]) / 365.25
    assert abs(arc_years - 11.0874) < 0.001, f"Arc span mismatch: {arc_years:.5f} yr"

    dra = [float(r["oc_ra_as"]) for r in rows]
    ddec = [float(r["oc_dec_as"]) for r in rows]
    rms_1d = math.sqrt(sum(x * x + y * y for x, y in zip(dra, ddec)) / (2 * len(rows)))
    rms_2d = math.sqrt(sum(x * x + y * y for x, y in zip(dra, ddec)) / len(rows))
    max_2d = max(math.hypot(x, y) for x, y in zip(dra, ddec))
    dof = 2 * len(rows) - 6
    chi2_red = sum((x / 0.10) ** 2 + (y / 0.10) ** 2 for x, y in zip(dra, ddec)) / dof

    assert abs(rms_1d - 0.08232) < 0.0001, f"RMS_1D mismatch: {rms_1d:.6f}"
    assert abs(rms_2d - 0.11642) < 0.0001, f"RMS_2D mismatch: {rms_2d:.6f}"
    assert abs(chi2_red - 0.7591) < 0.001, f"chi2/dof mismatch: {chi2_red:.5f}"
    assert abs(dra[0] - 0.0584) < 0.0002 and abs(ddec[0] - (-0.0354)) < 0.0002
    assert abs(dra[1] - (-0.0586)) < 0.0002 and abs(ddec[1] - 0.0350) < 0.0002

    # 2. Verify orbit_and_audit.json consistency
    audit = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    orb = audit["orbit_2opp"]
    assert orb["n_obs"] == 28 and orb["dof"] == 50
    assert abs(orb["rms_1d_as"] - rms_1d) < 0.0001
    assert abs(orb["rms_2d_as"] - rms_2d) < 0.0001
    assert abs(orb["max_resid_2d_as"] - max_2d) < 0.0002
    assert abs(orb["chi2_dof_010as"] - chi2_red) < 0.001

    eb = orb["elements_bary"]
    assert abs(eb["q_au"] - eb["a_au"] * (1.0 - eb["e"])) < 0.0001
    assert abs(eb["Q_au"] - eb["a_au"] * (1.0 + eb["e"])) < 0.0001
    assert abs(eb["a_au"] - 81.433418) < 1e-5
    assert abs(eb["e"] - 0.572456) < 1e-5
    assert abs(eb["q_au"] - 34.816350) < 1e-4
    assert abs(eb["Q_au"] - 128.050486) < 1e-3
    assert abs(eb["i_deg"] - 15.494158) < 1e-5

    # Multi-Delta cold-start uniqueness
    cs = orb["multi_delta_cold_starts"]
    assert len(cs) == 4
    a_vals = [v["a_au"] for v in cs.values()]
    assert max(a_vals) - min(a_vals) < 0.001, f"Cold-start spread too large: {a_vals}"

    # Branch-shift 1-opp blind hit and cold-start LOOO
    b1 = audit["branch_shift_1opp"]
    assert abs(b1["blind_20150610_g_sep_as"] - 0.733) < 0.005
    assert abs(b1["lov_1opp_2015"]["oc_sigma_maj"] - 0.0194) < 0.001
    looo = audit["cold_start_looo"]
    assert abs(looo["hold_r_20150612_sep_as"] - 0.1378) < 0.001
    assert abs(looo["hold_g_20150610_sep_as"] - 0.1377) < 0.001

    # Non-wrapping sky-shifted controls and empirical pair MC
    ctrl = audit["controls_and_fap"]
    pr15 = ctrl["pr15_sky_shifts_n3000"]
    assert pr15["n_proposed"] == 3000 and pr15["n_jointly_usable"] == 1271
    h_min = pr15["minimum"]["joint_hit_histogram"]
    h_pf = pr15["per_frame"]["joint_hit_histogram"]
    assert sum(h_min) == 1271 and sum(h_pf) == 1271
    assert h_min[2] == 0 and h_pf[2] == 0, "Expected 0/1,271 2/2 non-wrapping sky controls"
    mc1 = ctrl["empirical_pair_mc_1sig"]
    assert mc1["null_hits_10000"]["0.25"] == 1 and abs(mc1["p_emp_025as"] - 0.0001) < 1e-9

    # Photometry, 11-yr H_V parity, and diameter bounds
    hd = audit["photometry_and_size"]["H_and_diameter"]
    delta_hv = abs(hd["H_V_2015_ps1"] - hd["H_V_2026"])
    assert abs(delta_hv - 0.004) < 0.001, f"11-yr H_V parity mismatch: {delta_hv}"
    d_hv_lo = diameter_km(hd["H_V_2026"], 0.20)
    d_hv_hi = diameter_km(hd["H_V_2026"], 0.04)
    d_hm_lo = diameter_km(hd["H_MPC"], 0.20)
    d_hm_hi = diameter_km(hd["H_MPC"], 0.04)
    assert abs(d_hv_lo - 161.6) < 0.5 and abs(d_hv_hi - 361.4) < 0.5
    assert abs(d_hm_lo - 217.3) < 0.5 and abs(d_hm_hi - 485.8) < 0.5

    # 3. Validate ADES 2022 PSV schema and exact parity with CSV 568 rows
    blocks, psv_rows = parse_psv(PSV_PATH)
    for req in ("observatory", "submitter", "observers", "measurers", "telescope", "software", "comment"):
        assert req in blocks and blocks[req], f"Missing ADES block: {req}"
    assert "mpcCode 568" in blocks["observatory"], "CFHT observatory code must be 568"
    obs_names = {x.replace("name ", "").strip() for x in blocks["observers"]}
    meas_names = {x.replace("name ", "").strip() for x in blocks["measurers"]}
    assert meas_names == {"N. V. Sharma"}
    assert "N. V. Sharma" not in obs_names, "Measurer must remain separate from original FITS observers"
    assert len(psv_rows) == 2, f"Expected 2 CFHT 568 ADES rows, got {len(psv_rows)}"

    for csv_r, psv_r in zip(cfht_rows, psv_rows):
        assert psv_r["provID"] == "2026 FS35"
        assert psv_r["stn"] == "568"
        assert psv_r["mode"] == "CCD"
        assert psv_r["astCat"] == "Gaia3"
        assert psv_r["photCat"] == "PS1_DR2"
        assert psv_r["obsTime"] == csv_r["utc_mid"] and psv_r["obsTime"].endswith("Z")
        assert abs(float(psv_r["ra"]) - float(csv_r["ra_deg"])) < 1e-7
        assert abs(float(psv_r["dec"]) - float(csv_r["dec_deg"])) < 1e-7
        assert abs(float(psv_r["mag"]) - round(float(csv_r["mag_ab"]), 2)) < 0.011
        assert psv_r["band"] == csv_r["band"]

    # 4. Verify parity with finding markdown frontmatter and concise word count
    if FINDING_MD.is_file():
        md_el, md_jds, body = parse_finding_viewer_block(FINDING_MD)
        v_el = orb["viewer_el"]
        for k, v in v_el.items():
            assert k in md_el and abs(md_el[k] - v) < 1e-6, f"viewer_data.el[{k}] mismatch"
        assert len(md_jds) == 28
        for j_md, j_csv in zip(md_jds, jds):
            assert abs(j_md - j_csv) < 1e-5, f"obs_jd mismatch: {j_md} vs {j_csv}"
        wc = len(body.split())
        assert 250 <= wc <= 550, f"Body word count out of concise range: {wc}"

    print(
        f"PASS: 2026 FS35 11-yr verification succeeded "
        f"(28 obs = 2 CFHT 568 + 26 X05; arc={arc_years:.3f} yr; "
        f"RMS_1D={rms_1d:.4f}\", RMS_2D={rms_2d:.4f}\", chi2/dof={chi2_red:.3f}; "
        f"a={eb['a_au']:.3f} AU, e={eb['e']:.5f}, q={eb['q_au']:.3f} AU, Q={eb['Q_au']:.2f} AU, "
        f"i={eb['i_deg']:.5f} deg; H_V={hd['H_V_2026']:.3f} vs {hd['H_V_2015_ps1']:.3f} "
        f"(dH_V={delta_hv:.3f}), D={d_hv_lo:.0f}-{d_hv_hi:.0f} km; "
        f"nulls=0/{pr15['n_jointly_usable']}, pair_MC=1/10000; ADES 2022 2/2 clean)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
