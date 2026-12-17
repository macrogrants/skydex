#!/usr/bin/env python3
"""Stdlib-only independent consistency verifier for the RL00k6W 3-opposition linkage."""

import csv
import json
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
AU_SOLAR_BARY_MU = 0.00029630927487993194  # GM_SSB in AU^3 / day^2
DAYS_PER_JULIAN_YEAR = 365.25
BOWELL_G = 0.15
DIAM_CONST_KM = 1329.0


def phase_hg_mag_corr(r_au: float, delta_au: float, g_slope: float = BOWELL_G) -> float:
    """Return H - m + 5 log10(r * delta) using the IAU H-G phase curve."""
    cos_a = max(-1.0, min(1.0, (r_au * r_au + delta_au * delta_au - 1.0) / (2.0 * r_au * delta_au)))
    alpha = math.acos(cos_a)
    t_half = math.tan(0.5 * alpha)
    phi1 = math.exp(-3.33 * (t_half ** 0.63))
    phi2 = math.exp(-1.87 * (t_half ** 1.22))
    return 2.5 * math.log10((1.0 - g_slope) * phi1 + g_slope * phi2)


def load_csv(path: pathlib.Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def parse_ades_psv(path: pathlib.Path) -> tuple[list[str], list[dict[str, str]]]:
    headers: list[str] = []
    cols: list[str] = []
    rows: list[dict[str, str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#") or line.startswith("!"):
            headers.append(line)
            continue
        if not cols:
            cols = [c.strip() for c in raw.split("|")]
            continue
        vals = [v.strip() for v in raw.split("|")]
        if len(vals) != len(cols):
            raise ValueError(f"ADES column mismatch: expected {len(cols)}, got {len(vals)}")
        rows.append(dict(zip(cols, vals)))
    return headers, rows


def main() -> int:
    csv_path = HERE / "astrometry_13obs.csv"
    psv_path = HERE / "rl00k6w_w84_ades2022.psv"
    json_path = HERE / "orbit_and_audit.json"

    assert b"\r" not in csv_path.read_bytes(), "CSV must use LF line endings (no CRLF)"
    assert b"\r" not in psv_path.read_bytes(), "ADES PSV must use LF line endings (no CRLF)"

    obs = load_csv(csv_path)
    audit = json.loads(json_path.read_text(encoding="utf-8"))
    ades_headers, ades_rows = parse_ades_psv(psv_path)

    # 1. Row counts and chronological ordering
    w84_rows = [r for r in obs if r["obscode"] == "W84"]
    x05_rows = [r for r in obs if r["obscode"] == "X05"]
    assert len(obs) == audit["n_obs"], f"Row count mismatch: {len(obs)} vs {audit['n_obs']}"
    assert len(w84_rows) == audit["n_w84"], f"W84 count mismatch: {len(w84_rows)}"
    assert len(x05_rows) == audit["n_x05"], f"X05 count mismatch: {len(x05_rows)}"

    mjds = [float(r["mjd_utc"]) for r in obs]
    assert all(mjds[i] < mjds[i + 1] for i in range(len(mjds) - 1)), "MJD timestamps not strictly increasing"
    arc_days = mjds[-1] - mjds[0]
    arc_years = arc_days / DAYS_PER_JULIAN_YEAR
    assert abs(arc_days - audit["arc_days"]) < 1e-4, "Arc days mismatch"
    assert abs(arc_years - audit["arc_years"]) < 1e-4, "Arc years mismatch"

    # 2. Astrometric residuals from CSV vs orbit_and_audit.json
    orb = audit["orbit_3opp_nbody_barycentric"]
    rx = [float(r["oc_ra_as"]) for r in obs]
    ry = [float(r["oc_dec_as"]) for r in obs]
    r2d = [math.hypot(x, y) for x, y in zip(rx, ry)]
    rms_ra = math.sqrt(sum(x * x for x in rx) / len(rx))
    rms_dec = math.sqrt(sum(y * y for y in ry) / len(ry))
    rms_2d = math.sqrt(sum(d * d for d in r2d) / len(r2d))
    max_resid = max(r2d)
    max_w84_axis = max(max(abs(float(r["oc_ra_as"])), abs(float(r["oc_dec_as"]))) for r in w84_rows)

    assert abs(rms_ra - orb["rms_ra_as"]) < 1e-4, f"RA RMS mismatch: {rms_ra:.6f} vs {orb['rms_ra_as']}"
    assert abs(rms_dec - orb["rms_dec_as"]) < 1e-4, f"Dec RMS mismatch: {rms_dec:.6f} vs {orb['rms_dec_as']}"
    assert abs(rms_2d - orb["rms_2d_as"]) < 1e-4, f"2D RMS mismatch: {rms_2d:.6f} vs {orb['rms_2d_as']}"
    assert abs(max_resid - orb["max_resid_as"]) < 1e-4, f"Max resid mismatch: {max_resid:.6f} vs {orb['max_resid_as']}"

    # 3. 2020-01-27 intra-night motion check
    w20a, w20b = w84_rows[1], w84_rows[2]
    dt_hr = (float(w20b["mjd_utc"]) - float(w20a["mjd_utc"])) * 24.0
    cosd20 = math.cos(math.radians(float(w20a["dec_deg"])))
    dra_as = (float(w20b["ra_deg"]) - float(w20a["ra_deg"])) * cosd20 * 3600.0
    ddec_as = (float(w20b["dec_deg"]) - float(w20a["dec_deg"])) * 3600.0
    motion_as = math.hypot(dra_as, ddec_as)
    rate_as_hr = motion_as / dt_hr
    assert dt_hr > 1.0 and motion_as > 4.0, "2020 intra-night motion check failed"

    # 4. Keplerian element consistency
    a_au = orb["a_au"]
    ecc = orb["e"]
    q_calc = a_au * (1.0 - ecc)
    Q_calc = a_au * (1.0 + ecc)
    p_yr_calc = a_au ** 1.5
    n_calc = math.degrees(math.sqrt(AU_SOLAR_BARY_MU / (a_au ** 3)))
    assert abs(q_calc - orb["q_au"]) < 1e-4, "Perihelion q mismatch"
    assert abs(Q_calc - orb["Q_au"]) < 1e-4, "Aphelion Q mismatch"
    assert abs(p_yr_calc - orb["period_yr"]) < 1e-3, "Orbital period mismatch"
    assert abs(n_calc - orb["n_deg_per_day"]) < 1e-7, "Mean motion mismatch"

    # 5. Photometry & diameter consistency from X05 rows
    phot = audit["photometry_and_size"]
    by_band: dict[str, list[tuple[float, float]]] = {}
    for r in x05_rows:
        b = r["band"]
        m_val = float(r["mag_ab"])
        r_au = float(r["r_au"])
        del_au = float(r["delta_au"])
        h_val = m_val - 5.0 * math.log10(r_au * del_au) + phase_hg_mag_corr(r_au, del_au)
        by_band.setdefault(b, []).append((m_val, h_val))

    med_r = statistics.median(v[0] for v in by_band["r"])
    med_i = statistics.median(v[0] for v in by_band["i"])
    med_z = statistics.median(v[0] for v in by_band["z"])
    h_r = statistics.median(v[1] for v in by_band["r"])
    h_i = statistics.median(v[1] for v in by_band["i"])
    h_z = statistics.median(v[1] for v in by_band["z"])
    h_v = h_r + phot["V_minus_r_assumed"]
    p_hi, p_lo = phot["albedo_range_pV"]
    d_min = DIAM_CONST_KM / math.sqrt(p_hi) * (10.0 ** (-0.2 * h_v))
    d_max = DIAM_CONST_KM / math.sqrt(p_lo) * (10.0 ** (-0.2 * h_v))
    assert abs(med_r - phot["x05_median_r"]) < 0.005
    assert abs(med_i - phot["x05_median_i"]) < 0.005
    assert abs(med_z - phot["x05_median_z"]) < 0.005
    assert abs(h_r - phot["H_r"]) < 0.005, f"H_r mismatch: {h_r:.4f} vs {phot['H_r']}"
    assert abs(h_i - phot["H_i"]) < 0.005, f"H_i mismatch: {h_i:.4f} vs {phot['H_i']}"
    assert abs(h_z - phot["H_z"]) < 0.005, f"H_z mismatch: {h_z:.4f} vs {phot['H_z']}"
    assert abs(h_v - phot["H_V_est"]) < 0.005, f"H_V mismatch: {h_v:.4f} vs {phot['H_V_est']}"
    assert abs(d_min - phot["diameter_km_range"][0]) < 0.1, f"D_min mismatch: {d_min:.2f} vs {phot['diameter_km_range'][0]}"
    assert abs(d_max - phot["diameter_km_range"][1]) < 0.1, f"D_max mismatch: {d_max:.2f} vs {phot['diameter_km_range'][1]}"

    # 6. ADES 2022 PSV cross-check vs CSV
    assert ades_headers and ades_headers[0] == "# version=2022", "Invalid ADES header"
    assert not any("@" in h for h in ades_headers), "Personal email found in ADES header"
    assert all(len(h) <= 100 for h in ades_headers), f"ADES header line exceeds 100 chars: max={max(len(h) for h in ades_headers)}"
    assert len(ades_rows) == len(w84_rows), "ADES row count mismatch"
    for ar, cr in zip(ades_rows, w84_rows):
        assert ar["stn"] == cr["obscode"] == "W84"
        assert ar["obsTime"] == cr["utc_mid"]
        assert abs(float(ar["ra"]) - float(cr["ra_deg"])) < 1e-6
        assert abs(float(ar["dec"]) - float(cr["dec_deg"])) < 1e-6
        assert abs(float(ar["mag"]) - float(cr["mag_ab"])) < 1e-2

    print("RL00k6W 3-OPPOSITION VERIFICATION PASSED")
    print(f"  Observations : {len(obs)} ({len(w84_rows)} W84 + {len(x05_rows)} X05), arc = {arc_days:.2f} d ({arc_years:.3f} yr)")
    print(f"  Orbit (3-opp): a = {a_au:.4f} AU, e = {ecc:.5f}, q = {q_calc:.4f} AU, Q = {Q_calc:.2f} AU, i = {orb['inc_deg']:.4f} deg, P = {p_yr_calc:.1f} yr")
    print(f"  Residuals    : RMS_2D = {rms_2d:.4f}\" (RA {rms_ra:.4f}\", Dec {rms_dec:.4f}\", max {max_resid:.4f}\", max W84 axis {max_w84_axis:.4f}\")")
    print(f"  2020 motion  : {motion_as:.2f}\" over {dt_hr:.2f} hr ({rate_as_hr:.2f}\"/hr; dRA={dra_as:+.2f}\", dDec={ddec_as:+.2f}\")")
    print(f"  Photometry   : H_r = {h_r:.2f}, H_i = {h_i:.2f}, H_z = {h_z:.2f}, H_V ~ {h_v:.2f} -> D = {d_min:.1f}-{d_max:.1f} km (p_V = {p_hi:.2f}-{p_lo:.2f})")
    print(f"  ADES PSV     : {len(ades_rows)} W84 rows verified against CSV (max header {max(len(h) for h in ades_headers)} ch, zero emails)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
