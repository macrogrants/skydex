#!/usr/bin/env python3
"""Self-contained zero-dependency verifier for Gaia DR4 3340527779312131584.

Uses Python standard library only (`python3 -I`). Independently verifies:
  1. Epoch counts and 10.45-yr BJD_TDB baseline across Gaia DR4 G + ZTF g/r.
  2. Joint parametric HW Vir WLS fit (band zero-points, reflection hump,
     ellipsoidal term, primary eclipse, and 19-sigma secondary eclipse at phi=0.50).
  3. Independent ZTF vs Gaia DR4 G Lomb-Scargle frequency lock and 10/10 LOYO check.
  4. Double-period (2P_orb) odd-even primary eclipse symmetry test.
  5. Eggleton (1983) Roche-lobe minimum secondary density & Robson+2019 LISA SNR.
  6. Exact point-for-point parity with viewer_data.plot in the finding markdown.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "gaia-dr4-3340527779312131584.md"

G_SI = 6.67430e-11
C_SI = 2.99792458e8
MSUN_KG = 1.98847e30
RSUN_M = 6.957e8
PC_M = 3.0856775814913673e16
YR_S = 365.25 * 86400.0


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def invert_matrix(A: list[list[float]]) -> list[list[float]]:
    n = len(A)
    M = [A[i][:] + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(2 * n):
            M[col][j] /= d
        for r in range(n):
            if r != col:
                fac = M[r][col]
                for j in range(2 * n):
                    M[r][j] -= fac * M[col][j]
    return [row[n:] for row in M]


def wls(X: list[list[float]], y: list[float], err: list[float]):
    m = len(X[0])
    A = [[0.0] * m for _ in range(m)]
    b = [0.0] * m
    for xi, yi, ei in zip(X, y, err):
        w = 1.0 / (ei * ei)
        for j in range(m):
            b[j] += w * xi[j] * yi
            for k in range(m):
                A[j][k] += w * xi[j] * xi[k]
    beta = solve_linear(A, b)
    cov = invert_matrix(A)
    chi2 = sum(
        ((yi - sum(xi[j] * beta[j] for j in range(m))) / ei) ** 2
        for xi, yi, ei in zip(X, y, err)
    )
    dof = len(y) - m
    scale = math.sqrt(max(chi2 / dof, 1.0))
    se = [math.sqrt(cov[j][j]) * scale for j in range(m)]
    return beta, se, chi2, dof


def ls_power_peak(pts: list[tuple[float, float, float]], fmin: float, fmax: float, nsteps: int, t0: float):
    twopi = 2.0 * math.pi
    best_pw = -1.0
    best_f = fmin
    df = (fmax - fmin) / (nsteps - 1)
    # Precompute weighted mean chi2_0
    sw = sum(1.0 / (e * e) for _, _, e in pts)
    ybar = sum(y / (e * e) for _, y, e in pts) / sw
    chi2_0 = sum(((y - ybar) / e) ** 2 for _, y, e in pts)
    for i in range(nsteps):
        f = fmin + i * df
        s00 = s01 = s02 = s11 = s12 = s22 = 0.0
        b0 = b1 = b2 = 0.0
        for t, y, e in pts:
            w = 1.0 / (e * e)
            ang = twopi * f * (t - t0)
            c = math.cos(ang)
            s = math.sin(ang)
            s00 += w
            s01 += w * c
            s02 += w * s
            s11 += w * c * c
            s12 += w * c * s
            s22 += w * s * s
            b0 += w * y
            b1 += w * c * y
            b2 += w * s * y
        c0, a, b = solve_linear([[s00, s01, s02], [s01, s11, s12], [s02, s12, s22]], [b0, b1, b2])
        chi2_1 = 0.0
        for t, y, e in pts:
            ang = twopi * f * (t - t0)
            ym = c0 + a * math.cos(ang) + b * math.sin(ang)
            r = (y - ym) / e
            chi2_1 += r * r
        pw = 1.0 - chi2_1 / chi2_0
        if pw > best_pw:
            best_pw = pw
            best_f = f
    return best_f, best_pw


def bjd_to_calendar_year(bjd: float) -> int:
    # JD 2440587.5 = 1970-01-01 00:00 UTC
    d = dt.date(1970, 1, 1) + dt.timedelta(days=int(math.floor(bjd - 2440587.5)))
    return d.year


def eggleton_rho_min(m1: float, m2: float, p_day: float) -> tuple[float, float, float, float]:
    p_s = p_day * 86400.0
    a_m = (G_SI * (m1 + m2) * MSUN_KG * (p_s / (2.0 * math.pi)) ** 2) ** (1.0 / 3.0)
    q = m2 / m1
    rl2_m = a_m * (0.49 * q ** (2.0 / 3.0)) / (0.6 * q ** (2.0 / 3.0) + math.log(1.0 + q ** (1.0 / 3.0)))
    vol_cm3 = (4.0 / 3.0) * math.pi * (rl2_m * 100.0) ** 3
    rho_min = (m2 * MSUN_KG * 1000.0) / vol_cm3
    k1_kms = (2.0 * math.pi * a_m / p_s) * (m2 / (m1 + m2)) / 1000.0
    return a_m / RSUN_M, rl2_m / RSUN_M, rho_min, k1_kms


def lisa_4yr_snr(m1: float, m2: float, p_day: float, dist_pc: float) -> tuple[float, float]:
    mc = ((m1 * m2) ** 0.6) / ((m1 + m2) ** 0.2) * MSUN_KG
    f_gw = 2.0 / (p_day * 86400.0)
    A = (2.0 * ((G_SI * mc) ** (5.0 / 3.0)) / (C_SI ** 4 * dist_pc * PC_M)) * ((math.pi * f_gw) ** (2.0 / 3.0))
    L = 2.5e9
    f_star = 19.09e-3
    P_oms = (1.5e-11) ** 2 * (1.0 + (2.0e-3 / f_gw) ** 4)
    P_acc = (3.0e-15) ** 2 * (1.0 + (0.4e-3 / f_gw) ** 2) * (1.0 + (f_gw / 8.0e-3) ** 4)
    S_inst = (
        (10.0 / (3.0 * L ** 2))
        * (P_oms + 2.0 * (1.0 + math.cos(f_gw / f_star) ** 2) * P_acc / (2.0 * math.pi * f_gw) ** 4)
        * (1.0 + 0.6 * (f_gw / f_star) ** 2)
    )
    alpha, beta_c, kappa, gamma, f_k = 0.138, -221.0, 521.0, 1680.0, 0.00113
    S_c = (
        9.0e-45
        * (f_gw ** (-7.0 / 3.0))
        * math.exp(-(f_gw ** alpha) + beta_c * f_gw * math.sin(kappa * f_gw))
        * (1.0 + math.tanh(gamma * (f_k - f_gw)))
    )
    S_n = S_inst + S_c
    T_s = 4.0 * YR_S
    return math.sqrt((8.0 / 5.0) * A * A * T_s / S_n), math.sqrt((2.0 / 5.0) * A * A * T_s / S_n)


def parse_plot_series_from_md(md_path: pathlib.Path) -> list[list[tuple[float, float]]]:
    txt = md_path.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    in_series = False
    series_list: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] | None = None
    pt_re = re.compile(r"^\s*-\s*\[\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)\s*\]\s*$")
    for line in fm.splitlines():
        if re.match(r"^\s*series:\s*$", line):
            in_series = True
            continue
        if in_series:
            if re.match(r"^[a-z_]+:", line):
                break
            if re.match(r"^\s*-\s*label:", line):
                cur = []
                series_list.append(cur)
                continue
            m = pt_re.match(line)
            if m and cur is not None:
                cur.append((float(m.group(1)), float(m.group(2))))
    return series_list


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    with open(HERE / "photometry_bjd_tdb.csv", encoding="utf-8") as f:
        raw = list(csv.DictReader(f))
    rows = [
        {
            "survey": r["survey"],
            "band": r["band"],
            "t": float(r["bjd_tdb"]),
            "mag": float(r["mag"]),
            "err": max(float(r["mag_err"]), 0.005) if r["survey"] == "ZTF" else float(r["mag_err"]),
            "out": int(r["outlier_flag"]),
        }
        for r in raw
    ]

    # 1. Epoch counts & baseline
    bands = ["Gaia_G", "ZTF_zg", "ZTF_zr"]
    joint = [r for r in rows if r["out"] == 0 and r["band"] in bands]
    counts = {b: sum(1 for r in joint if r["band"] == b) for b in bands}
    assert counts == {"Gaia_G": 64, "ZTF_zg": 67, "ZTF_zr": 88}, f"Unexpected counts: {counts}"
    baseline_d = max(r["t"] for r in joint) - min(r["t"] for r in joint)
    assert abs(baseline_d - 3815.50) < 0.05, f"Baseline mismatch: {baseline_d}"
    print(f"[1] Epoch counts & baseline OK: G=64, zg=67, zr=88 (N=219), span={baseline_d:.2f} d ({baseline_d/365.25:.2f} yr)")

    # 2. Joint HW Vir parametric WLS fit
    P_orb = summary["ephemeris"]["p_orb_d"]
    T0 = summary["ephemeris"]["t0_pri_bjd_tdb"]
    fwhm_p = summary["hw_vir_fit"]["fwhm_pri_cyc"]
    fwhm_s = summary["hw_vir_fit"]["fwhm_sec_cyc"]
    sig_p = fwhm_p / (2.0 * math.sqrt(2.0 * math.log(2.0)))
    sig_s = fwhm_s / (2.0 * math.sqrt(2.0 * math.log(2.0)))
    X, y, e = [], [], []
    for r in joint:
        ph = ((r["t"] - T0) / P_orb) % 1.0
        dp = min(ph, 1.0 - ph)
        ds = abs(ph - 0.5)
        row = [1.0 if r["band"] == b else 0.0 for b in bands]
        row += [
            math.cos(2.0 * math.pi * ph),
            math.cos(4.0 * math.pi * ph),
            math.exp(-0.5 * (dp / sig_p) ** 2),
            math.exp(-0.5 * (ds / sig_s) ** 2),
        ]
        X.append(row)
        y.append(r["mag"])
        e.append(r["err"])
    beta, se, chi2, dof = wls(X, y, e)
    zp = {b: beta[i] for i, b in enumerate(bands)}
    a_ref, a_ell, d_pri, d_sec = beta[3], beta[4], beta[5], beta[6]
    assert abs(a_ref - 0.0489) < 0.001
    assert abs(d_pri - 0.1671) < 0.002
    assert abs(d_sec - 0.0763) < 0.002
    assert d_sec / se[6] > 18.0
    print(
        f"[2] HW Vir WLS fit OK: chi2={chi2:.1f}/{dof} dof | a_ref={a_ref:.4f}+/-{se[3]:.4f}, "
        f"a_ell={a_ell:.4f}+/-{se[4]:.4f}, d_pri={d_pri:.4f} ({d_pri/se[5]:.1f}s), d_sec={d_sec:.4f} ({d_sec/se[6]:.1f}s)"
    )

    # 3. Independent ZTF vs Gaia DR4 G frequency lock & 10/10 LOYO
    f_orb = 1.0 / P_orb
    ztf_pts = [(r["t"], r["mag"] - zp[r["band"]], r["err"]) for r in joint if r["survey"] == "ZTF"]
    gaia_pts = [(r["t"], r["mag"] - zp[r["band"]], r["err"]) for r in joint if r["survey"] == "Gaia_DR4"]
    all_pts = ztf_pts + gaia_pts
    f_ztf, pw_ztf = ls_power_peak(ztf_pts, f_orb - 0.0004, f_orb + 0.0004, 161, T0)
    f_gaia, pw_gaia = ls_power_peak(gaia_pts, f_orb - 0.0004, f_orb + 0.0004, 161, T0)
    df_lock = abs(f_ztf - f_gaia)
    assert df_lock < 5e-5, f"Frequency lock failed: {df_lock}"
    years = sorted({bjd_to_calendar_year(r["t"]) for r in joint})
    assert len(years) == 10, f"Expected 10 calendar years, got {years}"
    loyo_max_df = 0.0
    for drop_yr in years:
        sub = [(r["t"], r["mag"] - zp[r["band"]], r["err"]) for r in joint if bjd_to_calendar_year(r["t"]) != drop_yr]
        f_sub, pw_sub = ls_power_peak(sub, f_orb - 0.0004, f_orb + 0.0004, 81, T0)
        assert pw_sub > 0.50, f"LOYO {drop_yr} weak power {pw_sub}"
        loyo_max_df = max(loyo_max_df, abs(f_sub - f_orb))
    assert loyo_max_df < 5e-5
    print(
        f"[3] Frequency lock & 10/10 LOYO OK: f_ZTF={f_ztf:.6f} (pw={pw_ztf:.3f}), "
        f"f_Gaia={f_gaia:.6f} (pw={pw_gaia:.3f}), |df|={df_lock:.2e} d^-1, LOYO max|df|={loyo_max_df:.2e} d^-1"
    )

    # 4. 2P odd-even primary eclipse symmetry check
    odd_res, even_res = [], []
    for r in joint:
        ph1 = ((r["t"] - T0) / P_orb) % 1.0
        dp = min(ph1, 1.0 - ph1)
        ds = abs(ph1 - 0.5)
        ym = (
            zp[r["band"]]
            + a_ref * math.cos(2.0 * math.pi * ph1)
            + a_ell * math.cos(4.0 * math.pi * ph1)
            + d_pri * math.exp(-0.5 * (dp / sig_p) ** 2)
            + d_sec * math.exp(-0.5 * (ds / sig_s) ** 2)
        )
        res = r["mag"] - ym
        ph2 = ((r["t"] - T0) / (2.0 * P_orb)) % 1.0
        if min(ph2, 1.0 - ph2) < 0.04:
            odd_res.append(res)
        elif abs(ph2 - 0.5) < 0.04:
            even_res.append(res)
    mean_odd = sum(odd_res) / len(odd_res)
    mean_even = sum(even_res) / len(even_res)
    assert abs(mean_odd - mean_even) < 0.015
    print(
        f"[4] 2P odd-even eclipse check OK: odd N={len(odd_res)} mean_res={mean_odd:+.4f} mag, "
        f"even N={len(even_res)} mean_res={mean_even:+.4f} mag"
    )

    # 5. Eggleton Roche density & LISA 4-yr SNR
    a_r, rl2_r, rho_min, k1_kms = eggleton_rho_min(0.47, 0.10, P_orb)
    assert rho_min >= 90.0
    snr_bd, snr_bd_edge = lisa_4yr_snr(0.47, 0.12, P_orb, 2095.2)
    snr_wd, snr_wd_edge = lisa_4yr_snr(0.47, 0.60, P_orb, 2095.2)
    assert abs(snr_bd - 0.18) < 0.02 and abs(snr_wd - 0.72) < 0.02
    print(
        f"[5] Roche & LISA OK: M2=0.10 Msun -> a={a_r:.3f} Rsun, RL2={rl2_r:.3f} Rsun, "
        f"rho2>={rho_min:.1f} g/cm3, K1={k1_kms:.1f} km/s | LISA SNR_4yr={snr_bd:.2f} (BD) / {snr_wd:.2f} (WD)"
    )

    # 6. Plot parity with findings/gaia-dr4-3340527779312131584.md
    with open(HERE / "model_curve.csv", encoding="utf-8") as f:
        model_csv = [(float(r["phase"]), float(r["delta_mag"])) for r in csv.DictReader(f)]
    md_series = parse_plot_series_from_md(FINDING_MD)
    assert len(md_series) == 4, f"Expected 4 plot series, got {len(md_series)}"
    expected = [model_csv]
    for b in ("ZTF_zg", "ZTF_zr", "Gaia_G"):
        pts = sorted((round(((r["t"] - T0) / P_orb) % 1.0, 4), round(r["mag"] - zp[b], 4)) for r in joint if r["band"] == b)
        expected.append(pts)
    for idx, (got, exp) in enumerate(zip(md_series, expected)):
        assert len(got) == len(exp), f"Series {idx} length mismatch: {len(got)} vs {len(exp)}"
        max_dx = max(abs(a[0] - b[0]) for a, b in zip(got, exp))
        max_dy = max(abs(a[1] - b[1]) for a, b in zip(got, exp))
        assert max_dx < 1e-4 and max_dy < 2e-4, f"Series {idx} drift: dx={max_dx}, dy={max_dy}"
    print(f"[6] Plot parity OK: all 4 series ({sum(len(s) for s in md_series)} points) match attached CSVs exactly.")
    print("ALL CHECKS PASSED FOR Gaia DR4 3340527779312131584.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
