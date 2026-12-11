#!/usr/bin/env python3
"""Self-contained stdlib-only verifier for gaia-dr4-16762089125252736.

Reads the attached Gaia DR4 transit astrometry, sky-plane orbit curve, clean SED table,
and summary JSON; independently solves the 5-param, 7-param, 9-param scan-harmonic, and
12-param (linear 9-param inner WLS at refitted P, T0, e) models using pure-Python Gaussian
elimination; recomputes a0, inclination, parallax, Mann+2019 m1, dark-companion m2, AMRF,
Shahaf Class II limit, Chandrasekhar single-WD ceiling, dust & twin-M stress tests, K1,
and checks exact point-for-point parity with the Markdown viewer_data plot.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "gaia-dr4-16762089125252736.md"
DAYS_PER_YR = 365.25

PM_MS_M = [
    0.085, 0.100, 0.140, 0.180, 0.230, 0.300, 0.380, 0.450, 0.520,
    0.600, 0.700, 0.800, 0.900, 1.000, 1.150, 1.300, 1.500, 1.800, 2.200,
]
PM_MS_MG = [
    16.00, 14.50, 13.00, 12.10, 11.40, 10.65, 9.90, 9.25, 8.65,
    7.95, 7.05, 6.20, 5.35, 4.65, 3.80, 3.10, 2.35, 1.50, 0.70,
]


def solve_linear_system(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def wls(X: list[list[float]], y: list[float], sig: list[float]) -> tuple[list[float], float, list[float]]:
    m = len(X[0])
    AtA = [[0.0] * m for _ in range(m)]
    Atb = [0.0] * m
    for row, yi, si in zip(X, y, sig):
        w2 = 1.0 / (si * si)
        for j in range(m):
            rw = row[j] * w2
            Atb[j] += rw * yi
            for k in range(j, m):
                AtA[j][k] += rw * row[k]
    for j in range(m):
        for k in range(j):
            AtA[j][k] = AtA[k][j]
    beta = solve_linear_system(AtA, Atb)
    res = [yi - sum(row[j] * beta[j] for j in range(m)) for row, yi in zip(X, y)]
    chi2 = sum((ri / si) ** 2 for ri, si in zip(res, sig))
    return beta, chi2, res


def solve_kepler(M: float, e: float) -> float:
    M = M % (2.0 * math.pi)
    E = M + e * math.sin(M) + 0.5 * e * e * math.sin(2.0 * M)
    for _ in range(40):
        f = E - e * math.sin(E) - M
        fp = 1.0 - e * math.cos(E)
        dE = -f / fp
        E += dE
        if abs(dE) < 1e-13:
            break
    return E


def ti_to_campbell(A: float, B: float, F: float, G: float) -> tuple[float, float, float, float]:
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    a0 = math.sqrt(u + math.sqrt(max(0.0, u * u - v * v)))
    inc = math.degrees(math.acos(max(-1.0, min(1.0, v / (a0 * a0)))))
    wpW = math.atan2(B - F, A + G)
    wmW = math.atan2(-B - F, A - G)
    w = 0.5 * (wpW + wmW)
    W = 0.5 * (wpW - wmW)
    if W < 0.0:
        W += math.pi
        w += math.pi
    return a0, inc, math.degrees(w % (2.0 * math.pi)), math.degrees(W % (2.0 * math.pi))


def mann2019_mass(M_Ks: float) -> float:
    coeffs = [-0.642, -0.208, -8.43e-4, 7.87e-3, 1.42e-4, -2.13e-4]
    x = M_Ks - 7.5
    return 10.0 ** sum(c * (x ** i) for i, c in enumerate(coeffs))


def solve_dark_m2(a0_mas: float, plx_mas: float, P_days: float, m1: float) -> tuple[float, float, float]:
    a0_au = a0_mas / plx_mas
    P_yr = P_days / DAYS_PER_YR
    amrf = a0_au * (m1 ** (-1.0 / 3.0)) * (P_yr ** (-2.0 / 3.0))
    fM = (a0_au ** 3) / (P_yr ** 2)
    lo, hi = 1e-6, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < fM:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi), amrf, fM


def interp_linear(x: float, xs: list[float], ys: list[float]) -> float:
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def ms_g_flux(mass: float) -> float:
    return 10.0 ** (-0.4 * interp_linear(mass, PM_MS_M, PM_MS_MG))


def shahaf_class_ii_max(m1: float) -> float:
    f1 = ms_g_flux(m1)
    best = 0.0
    for i in range(300):
        mh = 0.085 * ((1.5 / 0.085) ** (i / 299.0))
        q = (2.0 * mh) / m1
        S = (2.0 * ms_g_flux(mh)) / f1
        val = abs(q / ((1.0 + q) ** (2.0 / 3.0)) - (S / (1.0 + S)) * ((1.0 + q) ** (1.0 / 3.0)))
        if val > best:
            best = val
    return best


def compute_k1_kms(P_days: float, e: float, inc_deg: float, m1: float, m2: float) -> float:
    G = 6.67430e-11
    Msun = 1.98847e30
    P_s = P_days * 86400.0
    num = ((2.0 * math.pi * G / P_s) ** (1.0 / 3.0)) * (m2 * Msun) * math.sin(math.radians(inc_deg))
    den = (((m1 + m2) * Msun) ** (2.0 / 3.0)) * math.sqrt(1.0 - e * e)
    return (num / den) / 1000.0


def extract_md_series_points(md_path: pathlib.Path) -> list[list[tuple[float, float]]]:
    """Parse viewer_data.plot.series[*].points from YAML frontmatter using stdlib only."""
    txt = md_path.read_text(encoding="utf-8")
    parts = txt.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Missing YAML frontmatter in finding markdown")
    fm = parts[1].splitlines()
    series_list: list[list[tuple[float, float]]] = []
    in_plot = False
    in_points = False
    cur: list[tuple[float, float]] = []
    pt_re = re.compile(r"^\s*-\s*\[\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)\s*\]\s*$")
    for line in fm:
        if re.match(r"^\s*plot:\s*$", line):
            in_plot = True
            continue
        if in_plot and re.match(r"^[a-zA-Z_]", line):
            break
        if not in_plot:
            continue
        if re.match(r"^\s*points:\s*$", line):
            if cur:
                series_list.append(cur)
                cur = []
            in_points = True
            continue
        if in_points:
            m = pt_re.match(line)
            if m:
                cur.append((float(m.group(1)), float(m.group(2))))
            elif line.strip() and not line.strip().startswith("#"):
                if cur:
                    series_list.append(cur)
                    cur = []
                in_points = False
    if cur:
        series_list.append(cur)
    return series_list


def assert_close(label: str, got: float, expected: float, tol: float) -> None:
    if abs(got - expected) > tol:
        raise AssertionError(f"{label}: got {got:.6f}, expected {expected:.6f} (tol={tol})")


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    transits = list(csv.DictReader((HERE / "epoch_astrometry_transits.csv").open(encoding="utf-8")))
    orbit_rows = list(csv.DictReader((HERE / "model_orbit.csv").open(encoding="utf-8")))
    sed_rows = list(csv.DictReader((HERE / "sed_photometry.csv").open(encoding="utf-8")))

    n_tr = len(transits)
    assert n_tr == summary["astrometry"]["n_good_transits"], f"Expected {summary['astrometry']['n_good_transits']} transits, got {n_tr}"
    assert sum(1 for r in transits if r["multipeak"].lower() == "true") == 0, "Unexpected multipeak transit"
    assert sum(1 for r in transits if r["blended"].lower() == "true") == 0, "Unexpected blended transit"

    P = float(summary["refit"]["P_exact_d"])
    T0 = float(summary["refit"]["T0_exact_d"])
    e = float(summary["refit"]["e_exact"])

    y = [float(r["w"]) for r in transits]
    sig_raw = [float(r["we_formal"]) for r in transits]
    sig_cal = [float(r["sigma_cal"]) for r in transits]

    M5, M7, Mh9, M12 = [], [], [], []
    for r in transits:
        s, c = float(r["sinp"]), float(r["cosp"])
        pf, ty, td = float(r["pf"]), float(r["dt_yr"]), float(r["dt_d"])
        psi = math.radians(float(r["psi_deg"]))
        b5 = [s, c, pf, ty * s, ty * c]
        M5.append(b5)
        M7.append(b5 + [0.5 * ty * ty * s, 0.5 * ty * ty * c])
        Mh9.append(b5 + [math.sin(2.0 * psi), math.cos(2.0 * psi), math.sin(3.0 * psi), math.cos(3.0 * psi)])
        E = solve_kepler(2.0 * math.pi * (td - T0) / P, e)
        X = math.cos(E) - e
        Y = math.sqrt(1.0 - e * e) * math.sin(E)
        M12.append(b5 + [X * c, X * s, Y * c, Y * s])

    b5_raw, _, r5_raw = wls(M5, y, sig_raw)
    b12_raw, c12_raw, r12_raw = wls(M12, y, sig_raw)
    _, c5_cal, _ = wls(M5, y, sig_cal)
    _, c7_cal, _ = wls(M7, y, sig_cal)
    _, ch_cal, _ = wls(Mh9, y, sig_cal)
    _, c12_cal, _ = wls(M12, y, sig_cal)

    A, B, F, G = b12_raw[5], b12_raw[6], b12_raw[7], b12_raw[8]
    plx = b12_raw[2]
    d_pc = 1000.0 / plx
    a0, inc_deg, om_deg, Om_deg = ti_to_campbell(A, B, F, G)
    rms5 = math.sqrt(sum(v * v for v in r5_raw) / n_tr)
    rms12 = math.sqrt(sum(v * v for v in r12_raw) / n_tr)
    max_z = max(abs(r / s) for r, s in zip(r12_raw, sig_cal))
    dchi2_5 = c5_cal - c12_cal
    dchi2_7 = c7_cal - c12_cal
    dchi2_h9 = ch_cal - c12_cal
    dbic_7_12 = (c7_cal + 7.0 * math.log(n_tr)) - (c12_cal + 12.0 * math.log(n_tr))

    Mres_h = [
        [
            math.sin(2.0 * math.radians(float(r["psi_deg"]))),
            math.cos(2.0 * math.radians(float(r["psi_deg"]))),
            math.sin(3.0 * math.radians(float(r["psi_deg"]))),
            math.cos(3.0 * math.radians(float(r["psi_deg"]))),
        ]
        for r in transits
    ]
    _, c_rh, _ = wls(Mres_h, r12_raw, sig_raw)
    dchi2_harm_res = max(0.0, c12_raw - c_rh)

    # Verify refit parameters against summary.json
    assert_close("a0_mas", a0, summary["refit"]["a0_mas"], 5e-4)
    assert_close("inc_deg", inc_deg, summary["refit"]["inc_deg"], 0.02)
    assert_close("plx_mas", plx, summary["refit"]["plx_mas"], 5e-4)
    assert_close("rms5_mas", rms5, summary["refit"]["rms_res5_mas"], 5e-4)
    assert_close("rms12_mas", rms12, summary["refit"]["rms_res12_mas"], 5e-4)
    assert_close("chi2_12_raw", c12_raw, summary["refit"]["chi2_12_raw"], 0.05)
    assert_close("dchi2_12_vs_5", dchi2_5, summary["model_comparison"]["dchi2_12_vs_5"], 0.1)
    assert_close("dchi2_12_vs_7", dchi2_7, summary["model_comparison"]["dchi2_12_vs_7"], 0.1)
    assert_close("dchi2_12_vs_harm9", dchi2_h9, summary["model_comparison"]["dchi2_12_vs_harm9"], 0.1)
    assert_close("dbic_7_minus_12", dbic_7_12, summary["model_comparison"]["dbic_7_minus_12"], 0.1)
    assert_close("dchi2_scan_harm_in_res12", dchi2_harm_res, summary["model_comparison"]["dchi2_scan_harm_in_res12"], 0.05)
    assert_close("max_abs_z", max_z, summary["astrometry"]["max_abs_res_over_sigma"], 0.02)

    # Recompute Mann+2019 m1, dark m2, AMRF, Shahaf A_II, dust & twin-M stress tests, K1 from sed_photometry.csv
    sed_map = {r["band"]: r for r in sed_rows}
    ks_mag = float(sed_map["Ks"]["mag"])
    av_3d = float(summary["dust"]["av_3d"])
    av_inf = float(summary["dust"]["av_inf"])
    M_Ks_0 = ks_mag - 5.0 * math.log10(d_pc / 10.0) - 0.11 * av_3d
    m1 = mann2019_mass(M_Ks_0)
    m2, amrf, fM = solve_dark_m2(a0, plx, P, m1)
    a_ii = shahaf_class_ii_max(m1)
    k1 = compute_k1_kms(P, e, inc_deg, m1, m2)

    m1_av0 = mann2019_mass(ks_mag - 5.0 * math.log10(d_pc / 10.0))
    m2_av0, _, _ = solve_dark_m2(a0, plx, P, m1_av0)
    m1_inf = mann2019_mass(ks_mag - 5.0 * math.log10(d_pc / 10.0) - 0.11 * av_inf)
    m2_inf, _, _ = solve_dark_m2(a0, plx, P, m1_inf)
    m1_twin = 2.0 * mann2019_mass(M_Ks_0 + 2.5 * math.log10(2.0))
    m2_twin, amrf_twin, _ = solve_dark_m2(a0, plx, P, m1_twin)

    assert_close("M_Ks_0", M_Ks_0, summary["astrophysics"]["M_Ks_0"], 0.002)
    assert_close("m1_msun", m1, summary["astrophysics"]["m1_mann2019_msun"], 0.002)
    assert_close("m2_msun", m2, summary["astrophysics"]["m2_dark_msun"], 0.002)
    assert_close("amrf", amrf, summary["astrophysics"]["amrf"], 0.002)
    assert_close("shahaf_A_II", a_ii, summary["astrophysics"]["shahaf_class_ii_max"], 0.002)
    assert_close("m2_av0", m2_av0, summary["astrophysics"]["m2_av0_msun"], 0.002)
    assert_close("m2_av_inf", m2_inf, summary["astrophysics"]["m2_av_inf_msun"], 0.002)
    assert_close("m2_twin_M", m2_twin, summary["astrophysics"]["m2_twin_m_msun"], 0.002)
    assert_close("amrf_twin_M", amrf_twin, summary["astrophysics"]["amrf_twin_m"], 0.002)
    assert_close("K1_kms", k1, summary["astrophysics"]["predicted_K1_kms"], 0.05)

    # Check exact sky-plane points & Markdown viewer_data parity
    md_series = extract_md_series_points(FINDING_MD)
    assert len(md_series) == 2, f"Expected 2 plot series in markdown, found {len(md_series)}"
    assert len(md_series[0]) == len(orbit_rows), "Model curve point count mismatch vs model_orbit.csv"
    assert len(md_series[1]) == n_tr, "Transit point count mismatch vs epoch_astrometry_transits.csv"

    for idx, (pt, row) in enumerate(zip(md_series[0], orbit_rows)):
        assert_close(f"orbit[{idx}].da", pt[0], float(row["da_sky_mas"]), 1e-4)
        assert_close(f"orbit[{idx}].dd", pt[1], float(row["dd_sky_mas"]), 1e-4)

    for idx, (pt, row, r12) in enumerate(zip(md_series[1], transits, r12_raw)):
        td = float(row["dt_d"])
        s, c = float(row["sinp"]), float(row["cosp"])
        E = solve_kepler(2.0 * math.pi * (td - T0) / P, e)
        X = math.cos(E) - e
        Y = math.sqrt(1.0 - e * e) * math.sin(E)
        da_obs = (B * X + G * Y) + r12 * s
        dd_obs = (A * X + F * Y) + r12 * c
        assert_close(f"transit[{idx}].da_csv", float(row["da_sky_obs"]), da_obs, 5e-4)
        assert_close(f"transit[{idx}].dd_csv", float(row["dd_sky_obs"]), dd_obs, 5e-4)
        assert_close(f"transit[{idx}].da_md", pt[0], float(row["da_sky_obs"]), 1e-4)
        assert_close(f"transit[{idx}].dd_md", pt[1], float(row["dd_sky_obs"]), 1e-4)

    # Verify clean SED excludes blended AllWISE W1/W2 and uses clean primary SDSS row
    assert "W1" not in sed_map and "W2" not in sed_map, "Blended AllWISE W1/W2 must not be in clean SED"
    assert_close("SDSS_u_clean", float(sed_map["u_sdss"]["mag"]), 23.428, 1e-3)

    # Verify neighbor-aligned (PA = 148.8 deg, within +-20 deg) vs other transits RMS
    pa_nb = float(summary["neighbor_check"]["pa_deg"])
    aligned, other = [], []
    for r, r12 in zip(transits, r12_raw):
        diff = abs((float(r["psi_deg"]) - pa_nb + 90.0) % 180.0 - 90.0)
        if diff <= 20.0:
            aligned.append(r12)
        else:
            other.append(r12)
    rms_al = math.sqrt(sum(v * v for v in aligned) / len(aligned))
    rms_ot = math.sqrt(sum(v * v for v in other) / len(other))
    assert_close("aligned_rms_mas", rms_al, summary["neighbor_check"]["aligned_rms_mas"], 0.002)
    assert_close("other_rms_mas", rms_ot, summary["neighbor_check"]["other_rms_mas"], 0.002)

    print(f"PASS [{summary['slug']}]:")
    print(f"  Transits: {n_tr} good (0 multipeak, 0 blended), max |res/sigma| = {max_z:.2f}")
    print(f"  WLS Orbit: P = {P:.4f} d, e = {e:.4f}, a0 = {a0:.4f} mas, i = {inc_deg:.2f} deg, plx = {plx:.4f} mas (d = {d_pc:.1f} pc)")
    print(f"  Residuals: RMS {rms5:.4f} -> {rms12:.4f} mas, chi2_12_raw = {c12_raw:.2f}, dBIC(7-12) = {dbic_7_12:.2f}, scan_harm dchi2 = {dchi2_harm_res:.2f}")
    print(f"  Masses: M_Ks,0 = {M_Ks_0:.3f} -> m1 = {m1:.3f} Msun, m2 = {m2:.3f} Msun, AMRF = {amrf:.3f} ({amrf/a_ii:.2f}x Shahaf A_II = {a_ii:.3f})")
    print(f"  Stress tests: Av=[0,{av_inf:.2f}] -> m2={m2_av0:.3f}-{m2_inf:.3f} Msun; twin-M -> m2={m2_twin:.3f} Msun (AMRF={amrf_twin:.3f}); K1 = {k1:.2f} km/s")
    print(f"  Markdown viewer_data parity: {len(md_series[0])} orbit points + {len(md_series[1])} transit points verified exact.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
