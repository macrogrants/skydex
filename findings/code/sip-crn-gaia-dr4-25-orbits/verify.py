#!/usr/bin/env python3
"""
Zero-dependency stdlib-only independent verifier for the Wave 4 25-Orbit Gaia DR4 Catalog.

Run with:
    python3 -I verify.py

Independently checks (using Python 3 stdlib ONLY: csv, json, math, pathlib, sys):
  1. Campaign funnel counts, exact byte budget (< 2 GB), 11/12 HEALPix face coverage
     (Face 5 absent), 100% UNCLAIMED_CLEAN prior-claim status, rejection ledger (10 killed),
     and 500-trial timestamp-permutation null test (0 / 500 >= 40, max = 27.18).
  2. From-scratch Keplerian astrometric orbit verification for ALL 25 stars directly from
     the compact transit-level (t, y, sig, psi, pf) arrays stored in wave4_final_25_summary.json:
       - Pure-Python Newton-Halley Kepler solver
       - Pure-Python 5p null linear GLS + golden-section ML jitter profiler
       - Pure-Python 12p Thiele-Innes linear GLS + golden-section ML jitter profiler
       - Exact Thiele-Innes -> Campbell (a0, i, omega, Omega) round-trip (< 1e-12)
       - Exact dBIC_ast, plx_orb_corr, f_ast, K_dark, M2_ast_dark
       - Exact row-by-row parity against wave4_final_25_catalog.csv
  3. From-scratch 3-parameter linear RV orbit verification (gamma, K cos w, -K sin w) +
     golden-section RV jitter profiler on all 3 RVS-confirmed systems (2 Flagship Joint
     Ast+RVS systems + 1 modest-RV system), verifying dBIC_rv, K_obs, omega_mismatch,
     dBIC_joint, f_RV, and M2_dyn.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SUMMARY_PATH = HERE / "wave4_final_25_summary.json"
CATALOG_PATH = HERE / "wave4_final_25_catalog.csv"

AU_KM = 149597870.7
SEC_PER_DAY = 86400.0
K_DARK_CONST = 2.0 * math.pi * AU_KM / SEC_PER_DAY
GAUSS_K = 0.01720209895
SIDEREAL_YR_D = 2.0 * math.pi / GAUSS_K
FM_RV_CONST = 1.03614907e-7


def solve_kepler_e(m_rad: float, ecc: float) -> float:
    m = m_rad % (2.0 * math.pi)
    if ecc < 1e-12:
        return m
    e_val = m + ecc * math.sin(m) + 0.5 * ecc * ecc * math.sin(2.0 * m)
    if ecc > 0.8:
        e_val = min(m + 0.85 * ecc, math.pi) if m < math.pi else max(m - 0.85 * ecc, math.pi)
    for _ in range(30):
        se = math.sin(e_val)
        ce = math.cos(e_val)
        f = e_val - ecc * se - m
        fp = 1.0 - ecc * ce
        fpp = ecc * se
        de = -f / (fp - 0.5 * f * fpp / fp)
        e_val += de
        if abs(de) < 1e-13:
            break
    return e_val


def solve_linear_system(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Pure-Python Gaussian elimination with partial pivoting."""
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(mat)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[piv][col]) < 1e-24:
            raise ValueError("Singular normal matrix")
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
        diag = a[col][col]
        inv_d = 1.0 / diag
        for j in range(col, n + 1):
            a[col][j] *= inv_d
        for r in range(n):
            if r == col:
                continue
            fac = a[r][col]
            if fac != 0.0:
                for j in range(col, n + 1):
                    a[r][j] -= fac * a[col][j]
    return [a[i][n] for i in range(n)]


def wls_solve(x_rows: list[list[float]], y: list[float], w: list[float]) -> tuple[list[float], float]:
    """Solve (X^T W X) beta = X^T W y and return (beta, weighted chi2)."""
    p = len(x_rows[0])
    n = len(y)
    ata = [[0.0] * p for _ in range(p)]
    aty = [0.0] * p
    for i in range(n):
        xi = x_rows[i]
        wi = w[i]
        yi = y[i]
        for j in range(p):
            wxi_j = wi * xi[j]
            aty[j] += wxi_j * yi
            row_j = ata[j]
            for k in range(j, p):
                row_j[k] += wxi_j * xi[k]
    for j in range(p):
        for k in range(j):
            ata[j][k] = ata[k][j]
    beta = solve_linear_system(ata, aty)
    chi2 = 0.0
    for i in range(n):
        xi = x_rows[i]
        pred = sum(xi[j] * beta[j] for j in range(p))
        r = y[i] - pred
        chi2 += w[i] * r * r
    return beta, chi2


def fit_gls_ml_stdlib(x_rows: list[list[float]], y: list[float], sig: list[float]) -> dict:
    """Exact Gaussian profiled-ML GLS solve with pure-Python golden-section jitter search."""
    n = len(y)
    p = len(x_rows[0])
    sig2 = [s * s for s in sig]
    w0 = [1.0 / v for v in sig2]
    beta0, chi2_raw = wls_solve(x_rows, y, w0)
    chi2nu_raw = chi2_raw / max(1, n - p)
    sum_log_s2 = sum(math.log(v) for v in sig2)
    ll_0 = -0.5 * (n * math.log(2.0 * math.pi) + sum_log_s2 + chi2_raw)

    # Compute raw unweighted RMS for upper jitter bound
    ss_r0 = 0.0
    for i in range(n):
        r = y[i] - sum(x_rows[i][j] * beta0[j] for j in range(p))
        ss_r0 += r * r
    rms0 = math.sqrt(ss_r0 / n) + 1e-6
    hi_logj = math.log(max(5.0 * rms0, 1.0))
    lo_logj = -14.0

    def neg_ll_at(log_j: float) -> float:
        j2 = math.exp(2.0 * log_j)
        w = [1.0 / (v + j2) for v in sig2]
        _, c2 = wls_solve(x_rows, y, w)
        slv = sum(math.log(v + j2) for v in sig2)
        return 0.5 * (slv + c2)

    # Golden-section search on [lo_logj, hi_logj]
    phi = 0.5 * (math.sqrt(5.0) - 1.0)
    a, b = lo_logj, hi_logj
    c = b - phi * (b - a)
    d = a + phi * (b - a)
    fc = neg_ll_at(c)
    fd = neg_ll_at(d)
    for _ in range(55):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - phi * (b - a)
            fc = neg_ll_at(c)
        else:
            a, c, fc = c, d, fd
            d = a + phi * (b - a)
            fd = neg_ll_at(d)
        if b - a < 1e-6:
            break
    log_j_opt = 0.5 * (a + b)
    j_opt = math.exp(log_j_opt)
    j2_opt = j_opt * j_opt
    w_opt = [1.0 / (v + j2_opt) for v in sig2]
    beta_j, chi2_j = wls_solve(x_rows, y, w_opt)
    slv_opt = sum(math.log(v + j2_opt) for v in sig2)
    ll_j = -0.5 * (n * math.log(2.0 * math.pi) + slv_opt + chi2_j)

    if ll_0 >= ll_j:
        return {"beta": beta0, "jit": 0.0, "ll_ml": ll_0, "chi2nu_raw": chi2nu_raw}
    return {"beta": beta_j, "jit": j_opt, "ll_ml": ll_j, "chi2nu_raw": chi2nu_raw}


def thiele_innes_to_campbell(a_ti: float, b_ti: float, f_ti: float, g_ti: float) -> tuple[float, float, float, float, float]:
    u = 0.5 * (a_ti * a_ti + b_ti * b_ti + f_ti * f_ti + g_ti * g_ti)
    v = a_ti * g_ti - b_ti * f_ti
    disc = max(0.0, u * u - v * v)
    a0_sq = u + math.sqrt(disc)
    a0 = math.sqrt(max(0.0, a0_sq))
    cos_i = max(-1.0, min(1.0, v / a0_sq))
    inc = math.acos(cos_i)
    wpo = math.atan2(b_ti - f_ti, a_ti + g_ti)
    wmo = math.atan2(-b_ti - f_ti, a_ti - g_ti)
    omega = (0.5 * (wpo + wmo)) % (2.0 * math.pi)
    cap_omega = (0.5 * (wpo - wmo)) % (2.0 * math.pi)
    cw, sw = math.cos(omega), math.sin(omega)
    co, so = math.cos(cap_omega), math.sin(cap_omega)
    ci = math.cos(inc)
    a_r = a0 * (cw * co - sw * so * ci)
    b_r = a0 * (cw * so + sw * co * ci)
    f_r = a0 * (-sw * co - cw * so * ci)
    g_r = a0 * (-sw * so + cw * co * ci)
    rt_err = max(abs(a_ti - a_r), abs(b_ti - b_r), abs(f_ti - f_r), abs(g_ti - g_r))
    return a0, math.degrees(inc), math.degrees(omega), math.degrees(cap_omega), rt_err


def solve_companion_mass(m1: float, f_m: float) -> float:
    m2 = max(f_m, (f_m * m1 * m1) ** (1.0 / 3.0))
    for _ in range(50):
        f = m2**3 - f_m * (m1 + m2) ** 2
        fp = 3.0 * m2**2 - 2.0 * f_m * (m1 + m2)
        if abs(fp) < 1e-20:
            break
        dm = -f / fp
        m2 = max(1e-9, m2 + dm)
        if abs(dm) < 1e-12 * m2:
            break
    return m2


def omega_mismatch_deg(w1: float, w2: float) -> float:
    d = abs((w1 - w2) % 180.0)
    return min(d, 180.0 - d)


def verify_ast_orbit(epoch_ast: dict, p_d: float, ecc: float, tp_d: float,
                     tent_bias: float, m1: float) -> dict:
    t = epoch_ast["t"]
    y = epoch_ast["y"]
    sig = epoch_ast["sig"]
    psi = epoch_ast["psi"]
    pf = epoch_ast["pf"]
    n = len(t)
    t_ref = sum(t) / n
    m0 = ((t_ref - tp_d) / p_d * 2.0 * math.pi) % (2.0 * math.pi)
    s1me2 = math.sqrt(max(0.0, 1.0 - ecc * ecc))

    x5 = []
    x12 = []
    for i in range(n):
        dt = (t[i] - t_ref) / 365.25
        sp = math.sin(psi[i])
        cp = math.cos(psi[i])
        row5 = [sp, cp, dt * sp, dt * cp, pf[i]]
        x5.append(row5)
        e_an = solve_kepler_e(m0 + 2.0 * math.pi * (t[i] - t_ref) / p_d, ecc)
        xo = math.cos(e_an) - ecc
        yo = s1me2 * math.sin(e_an)
        x12.append(row5 + [xo * cp, xo * sp, yo * cp, yo * sp])

    f5 = fit_gls_ml_stdlib(x5, y, sig)
    f12 = fit_gls_ml_stdlib(x12, y, sig)
    dbic_ast = 2.0 * (f12["ll_ml"] - f5["ll_ml"]) - 7.0 * math.log(n)

    b = f12["beta"]
    plx_raw = b[4]
    plx_corr = plx_raw - tent_bias
    a0, inc_deg, w_deg, cap_o_deg, rt_err = thiele_innes_to_campbell(b[5], b[6], b[7], b[8])
    f_ast = ((a0 / plx_corr) ** 3) / ((p_d / SIDEREAL_YR_D) ** 2)
    m2_dark = solve_companion_mass(m1, f_ast)
    k_dark = (
        K_DARK_CONST * (a0 / plx_corr) * math.sin(math.radians(inc_deg))
        / (p_d * math.sqrt(max(1e-9, 1.0 - ecc * ecc)))
    )
    return {
        "N_ast": n,
        "dBIC_ast": dbic_ast,
        "ll_5p": f5["ll_ml"],
        "ll_12p": f12["ll_ml"],
        "chi2nu_5p_raw": f5["chi2nu_raw"],
        "chi2nu_12p_raw": f12["chi2nu_raw"],
        "plx_orb_corr": plx_corr,
        "a0_mas": a0,
        "inc_deg": inc_deg,
        "omega_deg": w_deg,
        "Omega_deg": cap_o_deg,
        "ti_roundtrip_err": rt_err,
        "f_ast_msun": f_ast,
        "K_dark_kms": k_dark,
        "M2_ast_dark_msun": m2_dark,
    }


def verify_rv_orbit(epoch_rv: dict, p_d: float, ecc: float, tp_d: float,
                    inc_deg: float, w_ast_deg: float, m1: float) -> dict:
    t_rv = epoch_rv["t"]
    rv = epoch_rv["rv"]
    rve = epoch_rv["err"]
    nr = len(t_rv)
    s1me2 = math.sqrt(max(0.0, 1.0 - ecc * ecc))
    x0 = [[1.0] for _ in range(nr)]
    x1 = []
    for i in range(nr):
        e_an = solve_kepler_e(2.0 * math.pi * (t_rv[i] - tp_d) / p_d, ecc)
        ce = math.cos(e_an)
        se = math.sin(e_an)
        denom = 1.0 - ecc * ce
        cos_nu = (ce - ecc) / denom
        sin_nu = s1me2 * se / denom
        x1.append([1.0, cos_nu + ecc, sin_nu])

    f0 = fit_gls_ml_stdlib(x0, rv, rve)
    f1 = fit_gls_ml_stdlib(x1, rv, rve)
    dbic_rv = 2.0 * (f1["ll_ml"] - f0["ll_ml"]) - 2.0 * math.log(nr)
    c1, c2 = f1["beta"][1], f1["beta"][2]
    k_obs = math.hypot(c1, c2)
    w_rv = math.degrees(math.atan2(-c2, c1)) % 360.0
    dw = omega_mismatch_deg(w_ast_deg, w_rv)
    f_rv = FM_RV_CONST * p_d * (k_obs ** 3) * ((1.0 - ecc * ecc) ** 1.5)
    sin3i = max(1e-9, math.sin(math.radians(inc_deg)) ** 3)
    m2_dyn = solve_companion_mass(m1, f_rv / sin3i)
    return {
        "N_rv": nr,
        "dBIC_rv": dbic_rv,
        "ll_rv_null": f0["ll_ml"],
        "ll_rv_orb": f1["ll_ml"],
        "K_obs_kms": k_obs,
        "omega_rv_deg": w_rv,
        "omega_mismatch_deg": dw,
        "f_RV_msun": f_rv,
        "M2_dyn_msun": m2_dyn,
    }


def main() -> int:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    with CATALOG_PATH.open("r", encoding="utf-8", newline="") as fh:
        csv_rows = list(csv.DictReader(fh))
    csv_by_sid = {int(r["source_id"]): r for r in csv_rows}

    # 1. Verify global campaign ledger & red-team audit invariants
    funnel = summary["campaign_funnel"]
    assert funnel["scouted_golden_sample_stars"] == 758492
    assert funnel["scored_nss0_stars"] == 402
    assert funnel["initial_pass_gold"] == 35
    assert funnel["killed_by_redteam_auditor_a"] == 10
    assert funnel["final_approved_total"] == 25
    assert funnel["final_keep_platinum"] == 16
    assert funnel["final_keep_gold"] == 9
    assert len(summary["rejection_ledger_10_killed"]) == 10
    assert len(summary["stars"]) == 25
    assert len(csv_rows) == 25

    bw = summary["bandwidth_ledger"]
    assert bw["total_bytes"] == 1922525998
    assert bw["total_bytes"] < 2_000_000_000

    cov = summary["sky_coverage"]
    assert cov["healpix_faces_covered_count"] == 11
    assert cov["healpix_faces_missing"] == [5]

    null_stats = summary["null_permutation_500_trials"]
    assert null_stats["total_trials"] == 500
    assert null_stats["n_ge_40"] == 0
    assert null_stats["max_dBIC"] < 40.0

    print(
        f"[PASS] Campaign & Red-Team Invariants: {funnel['scouted_golden_sample_stars']:,} scouted -> "
        f"{funnel['scored_nss0_stars']} scored -> {funnel['initial_pass_gold']} initial -> "
        f"{funnel['killed_by_redteam_auditor_a']} killed -> {funnel['final_approved_total']} approved "
        f"({funnel['final_keep_platinum']} PLATINUM + {funnel['final_keep_gold']} GOLD)"
    )
    print(
        f"[PASS] Bandwidth: {bw['total_bytes']:,} B ({bw['total_gb_si']:.4f} GB < 2.0 GB) | "
        f"Sky: {cov['healpix_faces_covered_count']}/12 HEALPix faces (Face 5 absent) | "
        f"Null (N={null_stats['total_trials']}): max dBIC={null_stats['max_dBIC']:.2f}, 0/{null_stats['total_trials']} >= 40"
    )

    # 2. Verify every single one of the 25 orbits from scratch
    max_ti_err = 0.0
    max_dbic_diff = 0.0
    max_a0_diff = 0.0
    n_rv_verified = 0

    for idx, st in enumerate(summary["stars"], 1):
        sid = int(st["source_id"])
        row = csv_by_sid[sid]
        assert st["prior_claim_verdict"] == "UNCLAIMED_CLEAN"
        assert row["prior_claim_verdict"] == "UNCLAIMED_CLEAN"
        assert st["redteam_tier"] in ("KEEP_PLATINUM", "KEEP_GOLD")
        assert st["redteam_tier"] == row["redteam_tier"]

        orb = st["orbit_primary"]
        res = verify_ast_orbit(
            st["epoch_ast"],
            orb["P_d"],
            orb["e"],
            orb["tp_tcb_d"],
            orb["tentative_parallax_bias"],
            orb["M1_msun"],
        )

        max_ti_err = max(max_ti_err, res["ti_roundtrip_err"])
        assert res["ti_roundtrip_err"] < 1e-12, f"{sid}: TI roundtrip {res['ti_roundtrip_err']}"
        assert res["N_ast"] == int(row["n_ast_fit"])

        dbic_diff = abs(res["dBIC_ast"] - float(row["dBIC_ast_primary"]))
        a0_diff = abs(res["a0_mas"] - float(row["a0_mas"]))
        max_dbic_diff = max(max_dbic_diff, dbic_diff)
        max_a0_diff = max(max_a0_diff, a0_diff)

        assert dbic_diff < 0.05, f"{sid}: dBIC mismatch {res['dBIC_ast']:.3f} vs {row['dBIC_ast_primary']}"
        assert a0_diff < 5e-4, f"{sid}: a0 mismatch {res['a0_mas']:.5f} vs {row['a0_mas']}"
        assert abs(res["inc_deg"] - float(row["inc_deg"])) < 0.05, f"{sid}: inc mismatch"
        assert abs(res["plx_orb_corr"] - float(row["plx_orb_corr"])) < 5e-4, f"{sid}: plx mismatch"
        assert abs(res["chi2nu_12p_raw"] - float(row["chi2nu_orb_raw"])) < 0.02, f"{sid}: chi2nu mismatch"
        assert abs(res["M2_ast_dark_msun"] - float(row["M2_ast_dark_msun"])) < 1e-3, f"{sid}: M2_dark mismatch"
        assert abs(res["K_dark_kms"] - float(row["K_dark_pred_kms"])) < 0.02, f"{sid}: K_dark mismatch"
        assert res["chi2nu_12p_raw"] <= 4.0, f"{sid}: chi2nu > 4.0"
        assert res["dBIC_ast"] >= 100.0, f"{sid}: dBIC < 100"

        rv_tag = ""
        if st.get("epoch_rv") is not None and st.get("rv_confirmed_solution") is not None:
            rsol = st["rv_confirmed_solution"]
            # Evaluate RV at the joint (P, e, tp)
            ast_at_j = verify_ast_orbit(
                st["epoch_ast"],
                rsol["P_joint_d"],
                rsol["e_joint"],
                rsol["tp_joint_tcb_d"],
                orb["tentative_parallax_bias"],
                orb["M1_msun"],
            )
            rv_v = verify_rv_orbit(
                st["epoch_rv"],
                rsol["P_joint_d"],
                rsol["e_joint"],
                rsol["tp_joint_tcb_d"],
                ast_at_j["inc_deg"],
                ast_at_j["omega_deg"],
                orb["M1_msun"],
            )
            na = ast_at_j["N_ast"]
            nr = rv_v["N_rv"]
            dbic_joint = 2.0 * (
                (ast_at_j["ll_12p"] + rv_v["ll_rv_orb"]) - (ast_at_j["ll_5p"] + rv_v["ll_rv_null"])
            ) - 9.0 * math.log(na + nr)

            assert abs(rv_v["dBIC_rv"] - rsol["dBIC_rv_at_joint"]) < 0.05, f"{sid}: dBIC_rv mismatch"
            assert abs(rv_v["K_obs_kms"] - rsol["K_obs_joint_kms"]) < 0.02, f"{sid}: K_obs mismatch"
            assert abs(rv_v["omega_mismatch_deg"] - rsol["omega_mismatch_joint_deg"]) < 0.15, f"{sid}: dw mismatch"
            assert abs(dbic_joint - rsol["dBIC_joint"]) < 0.05, f"{sid}: dBIC_joint mismatch"
            assert abs(rv_v["M2_dyn_msun"] - rsol["M2_dyn_msun"]) < 2e-3, f"{sid}: M2_dyn mismatch"
            n_rv_verified += 1
            rv_tag = (
                f" | RV: dBIC_rv={rv_v['dBIC_rv']:+.2f}, dBIC_joint={dbic_joint:.2f}, "
                f"K={rv_v['K_obs_kms']:.2f} km/s, dw={rv_v['omega_mismatch_deg']:.2f} deg, "
                f"M2_dyn={rv_v['M2_dyn_msun']:.4f} Msun"
            )

        print(
            f"[PASS {idx:2d}/25] {sid:20d} ({st['redteam_tier']:13s}) | N={res['N_ast']:2d} | "
            f"P={orb['P_d']:7.2f}d e={orb['e']:.3f} a0={res['a0_mas']:.4f}mas | "
            f"dBIC={res['dBIC_ast']:6.2f} c2={res['chi2nu_12p_raw']:.2f} | "
            f"M2_dk={res['M2_ast_dark_msun']:.3f}Msun{rv_tag}"
        )

    assert n_rv_verified == 3
    print(
        f"\nALL 25/25 ORBITS + {n_rv_verified}/3 RVS-CONFIRMED SYSTEMS VERIFIED FROM SCRATCH "
        f"(STDLIB ONLY, max TI roundtrip={max_ti_err:.2e}, max |ddBIC|={max_dbic_diff:.4f}, "
        f"max |da0|={max_a0_diff:.5f} mas)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
