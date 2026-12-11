#!/usr/bin/env python3
"""
Self-contained Python 3 standard-library verifier for D47208+H229555 (tno-d47208-h229555).

Verifies:
  1. 16/16 MPC-80 <-> ADES 2022 PSV <-> nbody_residuals.csv parity (trkSub, stn, obsTime,
     RA/Dec, mag, band, astCat mapping U->Gaia1, 1->PS1_DR1, W->Gaia3; no invalid 'ITF' in notes).
  2. Standard MPC (O - C) residual table (`nbody_residuals.csv`) exact RMS_1D (0.1067"),
     RMS_2D (0.1510"), RMS_RA (0.1285"), RMS_Dec (0.0793"), and max error (0.3266") vs summary.json.
  3. Barycentric and heliocentric Keplerian element consistency (q = a(1-e), Q = a(1+e), n, P).
  4. Exact IAU H-G (G = 0.15) photometry (pooled median H = 6.246 +/- 0.528, per-band H_r/H_i/H_g,
     D = 167.4-374.3 km for p_V = 0.20-0.04) and 2026-2028 H-G recovery ephemeris V_est.
  5. Exact parity between summary.json, nbody_residuals.csv, and `viewer_data.el` / `obs_jd`
     in `findings/tno-d47208-h229555.md`.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
FINDING_MD = REPO_ROOT / "findings" / "tno-d47208-h229555.md"
MPC80_PATH = HERE / "D47208_H229555_mpc80.txt"
ADES_PATH = HERE / "D47208_H229555_ades.psv"
RES_CSV_PATH = HERE / "nbody_residuals.csv"
SUMMARY_PATH = HERE / "summary.json"

MU_SUN = 2.959122082855911e-4
MU_SSB = MU_SUN * (
    1.0
    + 1.0 / 6023600.0
    + 1.0 / 408523.71
    + 1.0 / 328900.56
    + 1.0 / 3098708.0
    + 1.0 / 1047.3486
    + 1.0 / 3497.898
    + 1.0 / 22902.98
    + 1.0 / 19412.24
)
CAT_MAP = {"U": "Gaia1", "1": "PS1_DR1", "W": "Gaia3"}


def mjd_from_ymd_frac(yr: int, mo: int, day_f: float) -> float:
    day_i = int(day_f)
    frac = day_f - day_i
    d0 = dt.date(1858, 11, 17)
    d = dt.date(yr, mo, day_i)
    return float((d - d0).days) + frac


def mjd_from_isot_z(isot_z: str) -> float:
    s = isot_z.strip().rstrip("Z")
    t = dt.datetime.fromisoformat(s)
    epoch = dt.datetime(1858, 11, 17, 0, 0, 0)
    delta = t - epoch
    return delta.days + (delta.seconds + delta.microseconds / 1e6) / 86400.0


def hg_phi(alpha_deg: float, G: float = 0.15) -> float:
    t = math.tan(0.5 * math.radians(alpha_deg))
    phi1 = math.exp(-3.33 * (t ** 0.63))
    phi2 = math.exp(-1.87 * (t ** 1.22))
    return (1.0 - G) * phi1 + G * phi2


def parse_mpc80(path: pathlib.Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        assert len(line) == 80, f"MPC-80 line length != 80 ({len(line)}): {line!r}"
        trk = line[5:12].strip()
        yr = int(line[15:19])
        mo = int(line[20:22])
        day_f = float(line[23:32])
        mjd = mjd_from_ymd_frac(yr, mo, day_f)
        rh, rm, rs = int(line[32:34]), int(line[35:37]), float(line[38:44])
        ra = (rh + rm / 60.0 + rs / 3600.0) * 15.0
        dsign = -1.0 if line[44] == "-" else 1.0
        dd, dm, ds = int(line[45:47]), int(line[48:50]), float(line[51:56])
        dec = dsign * (dd + dm / 60.0 + ds / 3600.0)
        mag = float(line[65:70].strip())
        band = line[70:71].strip()
        cat_code = line[71:72]
        stn = line[77:80].strip()
        rows.append(
            {
                "trkSub": trk,
                "stn": stn,
                "mjd": mjd,
                "jd": mjd + 2400000.5,
                "ra": ra,
                "dec": dec,
                "mag": mag,
                "band": band,
                "astCat": CAT_MAP[cat_code],
            }
        )
    return rows


def parse_ades(path: pathlib.Path) -> tuple[list[str], list[dict]]:
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert lines[0].strip() == "# version=2022", "ADES PSV must start with '# version=2022'"
    data_lines = [l for l in lines if not l.lstrip().startswith("#")]
    cols = [c.strip() for c in data_lines[0].split("|")]
    assert "astCat" in cols, "ADES PSV missing required 'astCat' column"
    assert "notes" not in cols, "ADES PSV must not place 'ITF' in 'notes' column"
    rows = []
    for dl in data_lines[1:]:
        vals = [v.strip() for v in dl.split("|")]
        assert len(vals) == len(cols), f"ADES column mismatch: {dl}"
        rows.append(dict(zip(cols, vals)))
    return cols, rows


def parse_frontmatter_viewer(md_path: pathlib.Path) -> tuple[dict[str, float], list[float]]:
    txt = md_path.read_text(encoding="utf-8")
    parts = txt.split("---", 2)
    assert len(parts) >= 3, "Missing YAML frontmatter in finding markdown"
    fm = parts[1]

    el_block = re.search(r"(?ms)^  el:\n((?:    [A-Za-z0-9_]+: [^\n]+\n)+)", fm)
    assert el_block, "Could not locate viewer_data.el block in finding frontmatter"
    el: dict[str, float] = {}
    for line in el_block.group(1).splitlines():
        k, v = line.strip().split(":", 1)
        el[k.strip()] = float(v.strip())

    jd_block = re.search(r"(?ms)^  obs_jd:\n((?:    - [0-9.]+\n)+)", fm)
    assert jd_block, "Could not locate viewer_data.obs_jd block in finding frontmatter"
    obs_jd = [float(line.strip().lstrip("- ").strip()) for line in jd_block.group(1).splitlines()]
    return el, obs_jd


def main() -> int:
    mpc_rows = parse_mpc80(MPC80_PATH)
    _, ades_rows = parse_ades(ADES_PATH)
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    with RES_CSV_PATH.open(encoding="utf-8", newline="") as f:
        res_rows = list(csv.DictReader(f))

    # 1. Parity across MPC-80, ADES 2022 PSV, and residuals CSV
    assert len(mpc_rows) == 16, f"Expected 16 MPC-80 rows, got {len(mpc_rows)}"
    assert len(ades_rows) == 16, f"Expected 16 ADES rows, got {len(ades_rows)}"
    assert len(res_rows) == 16, f"Expected 16 residual rows, got {len(res_rows)}"

    max_ra_diff_as = 0.0
    max_dec_diff_as = 0.0
    max_dt_s = 0.0
    for i, (m, a, r) in enumerate(zip(mpc_rows, ades_rows, res_rows), 1):
        assert m["trkSub"] == a["trkSub"] == r["trkSub"], f"Row {i} trkSub mismatch"
        assert m["stn"] == a["stn"] == r["stn"], f"Row {i} stn mismatch"
        assert m["astCat"] == a["astCat"] == r["astCat"], f"Row {i} astCat mismatch"
        assert m["band"] == a["band"] == r["band"], f"Row {i} band mismatch"
        assert abs(m["mag"] - float(a["mag"])) < 1e-6, f"Row {i} mag mismatch"
        assert abs(m["mag"] - float(r["mag"])) < 1e-6, f"Row {i} CSV mag mismatch"
        assert len(a["ra"].split(".")[1]) == 7, f"Row {i} ADES RA does not have 7 decimals"
        assert len(a["dec"].split(".")[1]) == 7, f"Row {i} ADES Dec does not have 7 decimals"
        # ADES <-> CSV exact coordinate match
        assert abs(float(a["ra"]) - float(r["ra_deg"])) < 1e-7, f"Row {i} ADES/CSV RA mismatch"
        assert abs(float(a["dec"]) - float(r["dec_deg"])) < 1e-7, f"Row {i} ADES/CSV Dec mismatch"
        # MPC-80 <-> ADES match (exact to 1 mas for ITF rows; 0.01" MPC-80 sexagesimal quantization for Gaia3 rows)
        tol_as = 0.001 if m["astCat"] != "Gaia3" else 0.010
        ra_diff_as = abs(m["ra"] - float(a["ra"])) * math.cos(math.radians(m["dec"])) * 3600.0
        dec_diff_as = abs(m["dec"] - float(a["dec"])) * 3600.0
        dt_s = abs(m["mjd"] - mjd_from_isot_z(a["obsTime"])) * 86400.0
        max_ra_diff_as = max(max_ra_diff_as, ra_diff_as)
        max_dec_diff_as = max(max_dec_diff_as, dec_diff_as)
        max_dt_s = max(max_dt_s, dt_s)
        assert ra_diff_as < tol_as and dec_diff_as < tol_as, f"Row {i} RA/Dec parity exceeded {tol_as}\""
        assert dt_s < 0.05, f"Row {i} obsTime parity exceeded 50 ms ({dt_s:.4f} s)"
        assert abs(m["jd"] - float(r["jd_utc"])) < 1e-5, f"Row {i} JD parity mismatch"

    print(
        f"[PASS] 16/16 MPC-80 <-> ADES 2022 PSV <-> CSV parity "
        f"(max |dRA|={max_ra_diff_as*1e3:.2f} mas, max |dDec|={max_dec_diff_as*1e3:.2f} mas, "
        f"max |dt|={max_dt_s*1e3:.2f} ms; astCat Gaia1/PS1_DR1/Gaia3 verified)"
    )

    # 2. Recompute standard (O - C) RMS_1D, RMS_2D, and max error
    omc_ra = [float(r["omc_ra_arcsec"]) for r in res_rows]
    omc_dec = [float(r["omc_dec_arcsec"]) for r in res_rows]
    tot = [math.hypot(x, y) for x, y in zip(omc_ra, omc_dec)]
    for i, (r, t_calc) in enumerate(zip(res_rows, tot), 1):
        assert abs(float(r["total_err_arcsec"]) - t_calc) < 1e-3, f"Row {i} total_err_arcsec mismatch"

    rms_ra = math.sqrt(sum(x * x for x in omc_ra) / len(omc_ra))
    rms_dec = math.sqrt(sum(y * y for y in omc_dec) / len(omc_dec))
    rms_1d = math.sqrt(sum(x * x + y * y for x, y in zip(omc_ra, omc_dec)) / (2.0 * len(omc_ra)))
    rms_2d = math.sqrt(sum(t * t for t in tot) / len(tot))
    max_err = max(tot)

    fq = summary["fit_quality"]
    assert abs(rms_1d - fq["nbody_rms_1d_arcsec"]) < 0.0005, "RMS_1D mismatch vs summary.json"
    assert abs(rms_2d - fq["nbody_rms_2d_arcsec"]) < 0.0005, "RMS_2D mismatch vs summary.json"
    assert abs(rms_ra - fq["nbody_rms_ra_arcsec"]) < 0.0005, "RMS_RA mismatch vs summary.json"
    assert abs(rms_dec - fq["nbody_rms_dec_arcsec"]) < 0.0005, "RMS_Dec mismatch vs summary.json"
    assert abs(max_err - fq["nbody_max_err_arcsec"]) < 0.0005, "Max error mismatch vs summary.json"
    print(
        f"[PASS] (O - C) N-body astrometry: RMS_1D = {rms_1d:.4f}\", RMS_2D = {rms_2d:.4f}\" "
        f"(RA {rms_ra:.4f}\", Dec {rms_dec:.4f}\", max {max_err:.4f}\")"
    )

    # 3. Keplerian consistency (barycentric & heliocentric)
    for label, ob, mu in [
        ("Barycentric", summary["orbit_barycentric_j2000_ecliptic"], MU_SSB),
        ("Heliocentric", summary["orbit_heliocentric_j2000_ecliptic"], MU_SUN),
    ]:
        a, e = ob["a_au"], ob["e"]
        q_calc = a * (1.0 - e)
        Q_calc = a * (1.0 + e)
        n_calc = math.degrees(math.sqrt(mu / (a ** 3)))
        P_calc = 360.0 / n_calc / 365.25
        assert abs(q_calc - ob["q_au"]) < 5e-4, f"{label} q mismatch"
        assert abs(Q_calc - ob["Q_au"]) < 5e-4, f"{label} Q mismatch"
        assert abs(n_calc - ob["n_deg_per_day"]) < 1e-6, f"{label} n mismatch"
        assert abs(P_calc - ob["period_yr"]) < 0.05, f"{label} P mismatch"
        print(
            f"[PASS] {label} Kepler elements: a={a:.5f} AU, e={e:.6f}, "
            f"q={q_calc:.5f} AU, Q={Q_calc:.5f} AU, n={n_calc:.10f} deg/d, P={P_calc:.2f} yr"
        )

    # 4. Exact IAU H-G (G = 0.15) photometry, colors, diameter, & 2026-2028 ephemeris
    H_recomp = []
    by_band: dict[str, list[float]] = {}
    for i, r in enumerate(res_rows, 1):
        mag = float(r["mag"])
        r_au = float(r["r_au"])
        delta_au = float(r["delta_au"])
        alpha_deg = float(r["phase_deg"])
        H_i = mag - 5.0 * math.log10(r_au * delta_au) + 2.5 * math.log10(hg_phi(alpha_deg, 0.15))
        assert abs(H_i - float(r["H_mag_hg"])) < 0.003, f"Row {i} H_mag_hg mismatch"
        H_recomp.append(H_i)
        by_band.setdefault(r["band"], []).append(H_i)
    H_mean = sum(H_recomp) / len(H_recomp)
    H_std = math.sqrt(sum((h - H_mean) ** 2 for h in H_recomp) / len(H_recomp))
    H_med = statistics.median(H_recomp)
    D_min = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * H_med))
    D_max = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * H_med))
    phot = fq["photometry_hg_G0p15"]
    assert abs(H_med - phot["H_median"]) < 0.005, "H_median mismatch"
    assert abs(H_mean - phot["H_mean"]) < 0.005, "H_mean mismatch"
    assert abs(H_std - phot["H_std"]) < 0.005, "H_std mismatch"
    assert abs(D_min - phot["est_diameter_km_pV_0p20_to_0p04"][0]) < 0.2, "D_min mismatch"
    assert abs(D_max - phot["est_diameter_km_pV_0p20_to_0p04"][1]) < 0.2, "D_max mismatch"
    for b, vals in by_band.items():
        bm = statistics.median(vals)
        assert abs(bm - phot["per_band_median_std"][b]["H_median"]) < 0.005, f"Band {b} H_median mismatch"

    for ep in summary["recovery_ephemeris_2026_2028_geocentric_500"]:
        V_ep = H_med + 5.0 * math.log10(ep["r_au"] * ep["delta_au"]) - 2.5 * math.log10(hg_phi(ep["phase_deg"], 0.15))
        assert abs(V_ep - ep["V_est_hg"]) < 0.02, f"Ephemeris {ep['date_utc']} V_est mismatch"
    ep0 = summary["recovery_ephemeris_2026_2028_geocentric_500"][0]
    print(
        f"[PASS] H-G photometry (G=0.15): median H = {H_med:.3f} +/- {H_std:.3f} "
        f"(H_r={statistics.median(by_band['r']):.2f}, H_i={statistics.median(by_band['i']):.2f}, "
        f"H_g={statistics.median(by_band['g']):.2f}), D = {D_min:.1f}-{D_max:.1f} km, "
        f"{ep0['date_utc']} V_est = {ep0['V_est_hg']:.2f}"
    )

    # 5. Exact parity with findings/tno-d47208-h229555.md viewer_data.el and obs_jd
    md_el, md_obs_jd = parse_frontmatter_viewer(FINDING_MD)
    bary = summary["orbit_barycentric_j2000_ecliptic"]
    key_map = {
        "a": bary["a_au"],
        "e": bary["e"],
        "i": bary["inc_deg"],
        "node": bary["node_deg"],
        "peri": bary["peri_deg"],
        "M0": bary["M_deg"],
        "n": bary["n_deg_per_day"],
        "epoch": bary["epoch_tdb_jd"],
    }
    for k, expected in key_map.items():
        assert k in md_el, f"viewer_data.el missing key {k}"
        assert abs(md_el[k] - expected) < 1e-8, f"viewer_data.el.{k} mismatch: {md_el[k]} vs {expected}"
    assert len(md_obs_jd) == 16, f"viewer_data.obs_jd has {len(md_obs_jd)} entries (expected 16)"
    for i, (jd_md, m) in enumerate(zip(md_obs_jd, mpc_rows), 1):
        assert abs(jd_md - m["jd"]) < 1e-5, f"viewer_data.obs_jd[{i}] mismatch: {jd_md} vs {m['jd']}"
    print("[PASS] findings/tno-d47208-h229555.md viewer_data.el + 16/16 obs_jd exact parity verified")

    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
