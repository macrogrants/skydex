#!/usr/bin/env python3
"""Clean-room pure Python 3 standard-library verification script for
BD-11 557 (Gaia DR4 5160970764598067968): High-Latitude Evolved A-Giant Binary (v2 audit update).

ZERO third-party dependencies (stdlib ONLY: csv, json, math, os, sys).
Run with:
    python3 -I verify.py
or from repository root:
    python3 -I findings/code/bd-11-557/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys

DAY_YR = 365.25
SPEC_F_CONST = 1.036149e-7  # Msun / ((km/s)^3 * d)
AU_KM = 149597870.7
TENTATIVE_PLX_BIAS_MAS = -0.0630694643


def solve_linear_system(A: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting (pure stdlib)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-18:
            raise ValueError(f"Singular matrix at column {col}")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                fac = M[r][col]
                if fac != 0.0:
                    for j in range(col, n + 1):
                        M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def invert_matrix(A: list[list[float]]) -> list[list[float]]:
    n = len(A)
    cols = []
    for j in range(n):
        e = [1.0 if i == j else 0.0 for i in range(n)]
        cols.append(solve_linear_system(A, e))
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def solve_kepler_E(M: float, e: float) -> float:
    """Solve E - e sin(E) = M to machine precision via Newton-Raphson."""
    M_w = (M + math.pi) % (2.0 * math.pi) - math.pi
    E = M_w + e * math.sin(M_w) if e < 0.8 else (math.pi if M_w >= 0 else -math.pi)
    for _ in range(30):
        f = E - e * math.sin(E) - M_w
        df = 1.0 - e * math.cos(E)
        dE = f / df
        E -= dE
        if abs(dE) < 1e-13:
            break
    return E


def thiele_innes_to_campbell(A: float, B: float, F: float, G: float) -> dict[str, float]:
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    disc = max(u * u - v * v, 0.0)
    a0 = math.sqrt(max(u + math.sqrt(disc), 0.0))
    cos_i = max(-1.0, min(1.0, v / max(a0 * a0, 1e-30)))
    inc = math.acos(cos_i)
    sum_ang = math.atan2(B - F, A + G)
    diff_ang = math.atan2(-B - F, A - G)
    omega = (0.5 * (sum_ang + diff_ang)) % (2.0 * math.pi)
    Omega = (0.5 * (sum_ang - diff_ang)) % (2.0 * math.pi)
    return {
        "a0_mas": a0,
        "inc_deg": math.degrees(inc),
        "sin_i": math.sin(inc),
        "omega_deg": math.degrees(omega),
        "Omega_deg": math.degrees(Omega),
    }


def solve_m2(f_val: float, m1: float) -> float:
    """Solve M2^3 / (M1 + M2)^2 = f_val for M2 > 0 via Newton-Raphson."""
    m2 = max(f_val + 0.5 * m1, 1e-4)
    for _ in range(50):
        g = m2 ** 3 - f_val * (m1 + m2) ** 2
        dg = 3.0 * m2 ** 2 - 2.0 * f_val * (m1 + m2)
        step = g / (dg if abs(dg) > 1e-30 else 1e-30)
        m2 = max(m2 - step, 1e-6)
        if abs(step) < 1e-12:
            break
    return m2


def a1_au(K: float, P: float, inc_deg: float) -> float:
    return K * P * 86400.0 / (2.0 * math.pi * AU_KM * math.sin(math.radians(inc_deg)))


def m2_from_KP_inc(K: float, P: float, inc_deg: float, m1: float) -> float:
    f_val = SPEC_F_CONST * (K ** 3) * P / (math.sin(math.radians(inc_deg)) ** 3)
    return solve_m2(f_val, m1)


def fit_5p_astrometry(transits: dict, t_ref: float, jit_5p: float) -> dict[str, float]:
    t = transits["t"]
    y = transits["y"]
    err = transits["err"]
    psi = transits["psi"]
    pf = transits["plx_f"]
    n = len(t)
    A = [[0.0] * 5 for _ in range(5)]
    rhs = [0.0] * 5
    rows = []
    weights = []
    vars_ = []
    for i in range(n):
        dt = (t[i] - t_ref) / DAY_YR
        sp, cp = math.sin(psi[i]), math.cos(psi[i])
        x = [sp, cp, dt * sp, dt * cp, pf[i]]
        var = err[i] * err[i] + jit_5p * jit_5p
        w = 1.0 / var
        rows.append(x)
        weights.append(w)
        vars_.append(var)
        for j in range(5):
            rhs[j] += w * x[j] * y[i]
            for k in range(5):
                A[j][k] += w * x[j] * x[k]
    beta = solve_linear_system(A, rhs)
    chi2 = 0.0
    log_det = 0.0
    for i in range(n):
        pred = sum(rows[i][j] * beta[j] for j in range(5))
        r = y[i] - pred
        chi2 += weights[i] * r * r
        log_det += math.log(2.0 * math.pi * vars_[i])
    ll = -0.5 * (chi2 + log_det)
    bic = -2.0 * ll + 6.0 * math.log(n)
    return {"ll": ll, "bic": bic, "chi2": chi2, "plx_5p": beta[4]}


def fit_9p_astrometry(transits: dict, P: float, e: float, tp: float, t_ref: float, jit_ast: float) -> dict:
    t = transits["t"]
    y = transits["y"]
    err = transits["err"]
    psi = transits["psi"]
    pf = transits["plx_f"]
    n = len(t)
    A = [[0.0] * 9 for _ in range(9)]
    rhs = [0.0] * 9
    rows = []
    weights = []
    vars_ = []
    s1e = math.sqrt(max(1.0 - e * e, 1e-12))
    for i in range(n):
        dt = (t[i] - t_ref) / DAY_YR
        sp, cp = math.sin(psi[i]), math.cos(psi[i])
        M = 2.0 * math.pi * (t[i] - tp) / P
        E = solve_kepler_E(M, e)
        Xo = math.cos(E) - e
        Yo = s1e * math.sin(E)
        x = [sp, cp, dt * sp, dt * cp, pf[i], Xo * cp, Xo * sp, Yo * cp, Yo * sp]
        var = err[i] * err[i] + jit_ast * jit_ast
        w = 1.0 / var
        rows.append(x)
        weights.append(w)
        vars_.append(var)
        for j in range(9):
            rhs[j] += w * x[j] * y[i]
            for k in range(9):
                A[j][k] += w * x[j] * x[k]
    for j in range(9):
        A[j][j] += 1e-11
    beta = solve_linear_system(A, rhs)
    chi2 = 0.0
    log_det = 0.0
    for i in range(n):
        pred = sum(rows[i][j] * beta[j] for j in range(9))
        r = y[i] - pred
        chi2 += weights[i] * r * r
        log_det += math.log(2.0 * math.pi * vars_[i])
    ll = -0.5 * (chi2 + log_det)
    camp = thiele_innes_to_campbell(beta[5], beta[6], beta[7], beta[8])
    return {
        "ll": ll,
        "chi2": chi2,
        "plx_orb": beta[4],
        "A": beta[5], "B": beta[6], "F": beta[7], "G": beta[8],
        "campbell": camp,
    }


def fit_kepler_rv_single_survey(
    t: list[float],
    rv: list[float],
    err: list[float],
    P: float,
    e: float,
    tp: float,
    jit_rv: float = 0.0,
) -> dict:
    """Exact linear WLS for single-survey Keplerian RV at (P, e, tp)."""
    n = len(t)
    A = [[0.0] * 3 for _ in range(3)]
    rhs = [0.0] * 3
    rows = []
    weights = []
    vars_ = []
    sp1 = math.sqrt(1.0 + e)
    sm1 = math.sqrt(max(1.0 - e, 1e-12))
    for i in range(n):
        M = 2.0 * math.pi * (t[i] - tp) / P
        E = solve_kepler_E(M, e)
        nu = 2.0 * math.atan2(sp1 * math.sin(0.5 * E), sm1 * math.cos(0.5 * E))
        x = [1.0, math.cos(nu) + e, math.sin(nu)]
        var = err[i] * err[i] + jit_rv * jit_rv
        w = 1.0 / var
        rows.append(x)
        weights.append(w)
        vars_.append(var)
        for j in range(3):
            rhs[j] += w * x[j] * rv[i]
            for k in range(3):
                A[j][k] += w * x[j] * x[k]
    for j in range(3):
        A[j][j] += 1e-12
    beta = solve_linear_system(A, rhs)
    cov = invert_matrix(A)
    chi2 = 0.0
    log_det = 0.0
    for i in range(n):
        pred = sum(rows[i][j] * beta[j] for j in range(3))
        r = rv[i] - pred
        chi2 += weights[i] * r * r
        log_det += math.log(2.0 * math.pi * vars_[i])
    ll = -0.5 * (chi2 + log_det)
    c1, c2 = beta[1], beta[2]
    K = math.hypot(c1, c2)
    if K > 1e-9:
        g1, g2 = c1 / K, c2 / K
        var_K = g1 * g1 * cov[1][1] + 2.0 * g1 * g2 * cov[1][2] + g2 * g2 * cov[2][2]
        sig_K = math.sqrt(max(var_K, 1e-12))
    else:
        sig_K = math.sqrt(max(0.5 * (cov[1][1] + cov[2][2]), 1e-12))
    omega_rv_deg = math.degrees(math.atan2(-c2, c1) % (2.0 * math.pi))
    f_M = SPEC_F_CONST * (K ** 3) * P * ((1.0 - e * e) ** 1.5)
    return {
        "gamma": beta[0],
        "K": K,
        "sigma_K": sig_K,
        "omega_rv_deg": omega_rv_deg,
        "chi2": chi2,
        "chi2_nu": chi2 / max(n - 3, 1),
        "ll": ll,
        "f_M": f_M,
    }


def maximize_rv_free_jitter(t: list[float], rv: list[float], err: list[float], P: float, tp: float) -> tuple[float, float]:
    """Golden-section search for MLE RV jitter sigma_jit >= 0 (pure stdlib)."""
    lo, hi = 0.0, 30.0
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc = fit_kepler_rv_single_survey(t, rv, err, P, 0.0, tp, jit_rv=c)["ll"]
    fd = fit_kepler_rv_single_survey(t, rv, err, P, 0.0, tp, jit_rv=d)["ll"]
    for _ in range(55):
        if fc > fd:
            hi = d
            d = c
            fd = fc
            c = hi - gr * (hi - lo)
            fc = fit_kepler_rv_single_survey(t, rv, err, P, 0.0, tp, jit_rv=c)["ll"]
        else:
            lo = c
            c = d
            fc = fd
            d = lo + gr * (hi - lo)
            fd = fit_kepler_rv_single_survey(t, rv, err, P, 0.0, tp, jit_rv=d)["ll"]
    j_best = 0.5 * (lo + hi)
    ll_best = fit_kepler_rv_single_survey(t, rv, err, P, 0.0, tp, jit_rv=j_best)["ll"]
    ll_zero = fit_kepler_rv_single_survey(t, rv, err, P, 0.0, tp, jit_rv=0.0)["ll"]
    return (0.0, ll_zero) if ll_zero >= ll_best else (j_best, ll_best)


def fit_joint_circular_coupled(
    t_ast: list[float],
    s_psi: list[float],
    c_psi: list[float],
    plx_f: list[float],
    y_ast: list[float],
    sig_ast: list[float],
    t_rv: list[float],
    y_rv: list[float],
    e_rv: list[float],
    t_ref: float,
    plx_offset: float = 0.0,
    coupled_dark: bool = False,
    beta_light: float | None = None,
    m1_msun: float = 1.0,
) -> dict[str, float]:
    """Pure-stdlib Levenberg-Marquardt joint circular Ast+RV solver with linear projection of (dRA, dDec, pmRA, pmDec)."""
    n_a = len(t_ast)
    n_r = len(t_rv)
    # Build weighted 4-col astrometric baseline design matrix Dw (n_a x 4)
    Dw = []
    for i in range(n_a):
        yr = (t_ast[i] - t_ref) / DAY_YR
        inv_s = 1.0 / sig_ast[i]
        Dw.append([s_psi[i] * inv_s, c_psi[i] * inv_s, s_psi[i] * yr * inv_s, c_psi[i] * yr * inv_s])
    # Precompute (Dw^T Dw)^{-1} Dw^T
    G = [[0.0] * 4 for _ in range(4)]
    for i in range(n_a):
        for j in range(4):
            for k in range(4):
                G[j][k] += Dw[i][j] * Dw[i][k]
    G_inv = invert_matrix(G)
    proj = [[sum(G_inv[j][k] * Dw[i][k] for k in range(4)) for i in range(n_a)] for j in range(4)]

    # Initialize (phi, K, gamma) cleanly from circular RV WLS at P = 196.22 d
    rv_init = fit_kepler_rv_single_survey(t_rv, y_rv, e_rv, 196.22, 0.0, t_ref, jit_rv=0.0)
    phi_init = math.radians(rv_init["omega_rv_deg"])
    constrained = coupled_dark or (beta_light is not None)
    # u = [P, phi, K, gamma, node_rad, inc_deg, plx_mas, (a0_mas if not constrained)]
    u = [196.22, phi_init, rv_init["K"], rv_init["gamma"], math.radians(207.0), 141.0, 0.35]
    if not constrained:
        u.append(0.29)

    def unpack(vec: list[float]) -> tuple[float, float, float, float, float, float, float, float]:
        P, phi, K, gam, node, inc, plx = vec[0], vec[1], vec[2], vec[3], vec[4], vec[5], vec[6]
        if beta_light is not None:
            m2 = m2_from_KP_inc(K, P, inc, m1_msun)
            a0 = a1_au(K, P, inc) * (plx - plx_offset) * (1.0 - beta_light * (1.0 + m1_msun / m2))
        elif coupled_dark:
            a0 = a1_au(K, P, inc) * (plx - plx_offset)
        else:
            a0 = vec[7]
        return P, phi, K, gam, node, inc, plx, a0

    def residuals(vec: list[float]) -> list[float]:
        P, phi, K, gam, node, inc, plx, a0 = unpack(vec)
        sn, cn = math.sin(node), math.cos(node)
        ci = math.cos(math.radians(inc))
        raw_res = [0.0] * n_a
        w2pi = 2.0 * math.pi / P
        for i in range(n_a):
            lam = phi + w2pi * (t_ast[i] - t_ref)
            cl, sl = math.cos(lam), math.sin(lam)
            sig_orb = a0 * (cl * (s_psi[i] * sn + c_psi[i] * cn) + ci * sl * (s_psi[i] * cn - c_psi[i] * sn))
            raw_res[i] = (y_ast[i] - plx_f[i] * plx - sig_orb) / sig_ast[i]
        b = [sum(proj[j][i] * raw_res[i] for i in range(n_a)) for j in range(4)]
        out = [raw_res[i] - sum(Dw[i][j] * b[j] for j in range(4)) for i in range(n_a)]
        for i in range(n_r):
            lam = phi + w2pi * (t_rv[i] - t_ref)
            out.append((y_rv[i] - gam - K * math.cos(lam)) / e_rv[i])
        return out

    npar = len(u)
    steps = [1e-4, 1e-6, 1e-4, 1e-4, 1e-6, 1e-4, 1e-6, 1e-6][:npar]
    lam_lm = 1e-3
    r_cur = residuals(u)
    cost_cur = sum(x * x for x in r_cur)

    for _ in range(60):
        # Finite-difference Jacobian
        J_cols = []
        for j in range(npar):
            h = steps[j]
            u_p = u[:]
            u_p[j] += h
            r_p = residuals(u_p)
            J_cols.append([(r_p[i] - r_cur[i]) / h for i in range(len(r_cur))])
        JTJ = [[0.0] * npar for _ in range(npar)]
        JTr = [0.0] * npar
        for j in range(npar):
            JTr[j] = sum(J_cols[j][i] * r_cur[i] for i in range(len(r_cur)))
            for k in range(npar):
                JTJ[j][k] = sum(J_cols[j][i] * J_cols[k][i] for i in range(len(r_cur)))
        accepted = False
        for _ in range(12):
            A_lm = [row[:] for row in JTJ]
            for j in range(npar):
                A_lm[j][j] += lam_lm * max(JTJ[j][j], 1e-8)
            try:
                du = solve_linear_system(A_lm, [-x for x in JTr])
            except ValueError:
                lam_lm *= 10.0
                continue
            u_try = [u[j] + du[j] for j in range(npar)]
            # Keep physical bounds: K > 1 km/s, 95 < i < 176 deg, positive parallax
            if not (185.0 < u_try[0] < 205.0 and 1.0 < u_try[2] < 60.0 and 95.0 < u_try[5] < 176.0 and 0.15 < u_try[6] < 0.65):
                lam_lm *= 10.0
                continue
            r_try = residuals(u_try)
            cost_try = sum(x * x for x in r_try)
            if cost_try < cost_cur:
                step_norm = math.sqrt(sum(d * d for d in du))
                u, r_cur, cost_cur = u_try, r_try, cost_try
                lam_lm = max(lam_lm * 0.3, 1e-10)
                accepted = True
                if step_norm < 1e-9:
                    break
                break
            lam_lm *= 5.0
        if not accepted or (accepted and step_norm < 1e-9):
            break

    P, phi, K, gam, node, inc, plx, a0 = unpack(u)
    return {
        "P_d": P,
        "K_kms": K,
        "inc_deg": inc,
        "plx_raw_mas": plx,
        "plx_eff_mas": plx - plx_offset,
        "a0_mas": a0,
        "chi2": cost_cur,
    }


def apply_p_perp_gamma_inst(rv: list[float], err: list[float], surveys: list[str]) -> list[float]:
    """Exact per-survey zero-point null-space projection:
    P_perp^{gamma_inst} = I - S (S^T W_RV S)^{-1} S^T W_RV
    """
    w = [1.0 / max(e * e, 0.04) for e in err]
    sum_w: dict[str, float] = {}
    sum_wv: dict[str, float] = {}
    for vi, wi, si in zip(rv, w, surveys):
        sum_w[si] = sum_w.get(si, 0.0) + wi
        sum_wv[si] = sum_wv.get(si, 0.0) + wi * vi
    gamma_hat = {s: sum_wv[s] / sum_w[s] for s in sum_w}
    return [vi - gamma_hat[si] for vi, si in zip(rv, surveys)]


def check_gaia_g_cv(gphot: dict) -> tuple[int, float, float, float]:
    """Simultaneous 2*psi + P_orb/2 fit and leave-group-out CV (>4d gaps) on 89 unique Gaia G epochs."""
    t = gphot["t"]
    mag = gphot["g_mag"]
    psi = gphot["psi"]
    n = len(t)
    mean_m = sum(mag) / n
    y = [(m - mean_m) * 1000.0 for m in mag]
    D0 = []
    D1 = []
    for i in range(n):
        s, c = math.sin(psi[i]), math.cos(psi[i])
        phi = 2.0 * math.pi * (t[i] - 2739.375) / 98.1155
        row0 = [1.0, 2.0 * s * c, c * c - s * s]
        D0.append(row0)
        D1.append(row0 + [math.cos(phi), math.sin(phi)])

    def ols(X: list[list[float]], yy: list[float]) -> list[float]:
        p = len(X[0])
        A = [[sum(X[i][j] * X[i][k] for i in range(len(X))) for k in range(p)] for j in range(p)]
        b = [sum(X[i][j] * yy[i] for i in range(len(X))) for j in range(p)]
        return solve_linear_system(A, b)

    b_full = ols(D1, y)
    amp_p2 = math.hypot(b_full[3], b_full[4])

    # Leave-group-out CV with >4 d gaps
    groups = []
    cur = [0]
    for i in range(1, n):
        if t[i] - t[i - 1] > 4.0:
            groups.append(cur)
            cur = [i]
        else:
            cur.append(i)
    groups.append(cur)

    r0_sq = []
    r1_sq = []
    for grp in groups:
        gset = set(grp)
        X0_tr = [D0[i] for i in range(n) if i not in gset]
        X1_tr = [D1[i] for i in range(n) if i not in gset]
        y_tr = [y[i] for i in range(n) if i not in gset]
        b0 = ols(X0_tr, y_tr)
        b1 = ols(X1_tr, y_tr)
        for i in grp:
            e0 = y[i] - sum(D0[i][j] * b0[j] for j in range(3))
            e1 = y[i] - sum(D1[i][j] * b1[j] for j in range(5))
            r0_sq.append(e0 * e0)
            r1_sq.append(e1 * e1)

    cv0 = math.sqrt(sum(r0_sq) / len(r0_sq))
    cv1 = math.sqrt(sum(r1_sq) / len(r1_sq))
    return len(set(t)), amp_p2, cv0, cv1


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(here, "summary.json")
    csv_path = os.path.join(here, "catalog.csv")

    with open(json_path, "r", encoding="utf-8") as f:
        summary = json.load(f)
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))

    failures: list[str] = []

    def check(cond: bool, msg: str) -> None:
        if cond:
            print(f"[PASS] {msg}")
        else:
            print(f"[FAIL] {msg}")
            failures.append(msg)

    print("=== BD-11 557 (Gaia DR4 5160970764598067968) Clean-Room Stdlib Verification (v2) ===")

    # 1. CSV <-> JSON Parity & Unclaimed Flags
    check(len(csv_rows) == 1, f"Catalog contains exactly 1 flagship entry (n={len(csv_rows)})")
    bd = summary["discovery"]
    row = csv_rows[0]
    oa = bd["orbit_authoritative"]
    ok_parity = (
        bd["source_id"] == "5160970764598067968"
        and row["source_id"] == bd["source_id"]
        and row["common_name"] == "BD-11 557"
        and int(row["prior_claim_count"]) == 0
        and int(row["nss_flag"]) == 0
        and int(row["simbad_nbref"]) == 0
        and abs(float(row["P_d"]) - oa["P_d"]) < 0.001
        and abs(float(row["e"]) - oa["e"]) < 0.0002
        and abs(float(row["a0_mas"]) - oa["a0_mas"]) < 0.0002
        and abs(float(row["dBIC_joint"]) - oa["dBIC_joint"]) < 0.02
        and abs(float(row["plx_orb_mas"]) - oa["plx_orb_mas"]) < 0.0002
    )
    check(ok_parity, "CSV<->JSON exact parity & unclaimed flags (nss=0, nbref=0, prior_claims=0)")

    # 2. Independent 9-Parameter Astrometric Orbital Refit (76 clean AL transits)
    tr = bd["astrometry_transits"]
    wref = bd["wls_linear_reference"]
    check(tr["n"] == 76 and len(tr["t"]) == 76, f"Gaia DR4 AL clean astrometry transit count n={tr['n']}")
    f5 = fit_5p_astrometry(tr, wref["t_ref"], wref["jit_5p_mas"])
    f9 = fit_9p_astrometry(tr, wref["P_d"], wref["e"], wref["tp_bjd_gaia"], wref["t_ref"], wref["jit_ast_mas"])
    dBIC_ast = f5["bic"] - (-2.0 * f9["ll"] + 13.0 * math.log(tr["n"]))
    camp = f9["campbell"]
    check(
        abs(camp["a0_mas"] - wref["a0_mas_wls"]) < 0.001
        and abs(camp["inc_deg"] - wref["inc_deg_wls"]) < 0.1
        and abs(f9["plx_orb"] - wref["plx_orb_mas_wls"]) < 0.001
        and abs(dBIC_ast - wref["dBIC_ast_wls"]) < 0.15,
        f"9-param Thiele-Innes refit (76 tr): a0={camp['a0_mas']:.4f} mas, i={camp['inc_deg']:.2f} deg, "
        f"plx_orb={f9['plx_orb']:.4f} mas, dBIC_ast={dBIC_ast:.2f}",
    )

    # 3. 37-Epoch Gaia DR4 RVS Orbit & Exact 182.625 d Half-Year Alias Elimination
    rvs = bd["gaia_rvs_epochs"]
    check(rvs["n"] == 37 and len(rvs["t"]) == 37, f"Gaia DR4 RVS epoch count n={rvs['n']}")
    rv_fit = fit_kepler_rv_single_survey(
        rvs["t"], rvs["rv"], rvs["err"], wref["P_d"], wref["e"], wref["tp_bjd_gaia"], jit_rv=0.0
    )
    # Apples-to-apples circular pure-RV optimum (P = 196.115 d, e = 0.0) vs 182.625 d alias (e = 0.0)
    rv_circ = fit_kepler_rv_single_survey(
        rvs["t"], rvs["rv"], rvs["err"], 196.115, 0.0, wref["tp_bjd_gaia"], jit_rv=0.0
    )
    rv_alias = fit_kepler_rv_single_survey(
        rvs["t"], rvs["rv"], rvs["err"], 182.625, 0.0, wref["tp_bjd_gaia"], jit_rv=0.0
    )
    d_lnL_zero = rv_circ["ll"] - rv_alias["ll"]
    _, ll_true_free = maximize_rv_free_jitter(rvs["t"], rvs["rv"], rvs["err"], 196.115, wref["tp_bjd_gaia"])
    j_al, ll_al_free = maximize_rv_free_jitter(rvs["t"], rvs["rv"], rvs["err"], 182.625, wref["tp_bjd_gaia"])
    d_lnL_free = ll_true_free - ll_al_free
    dom = abs(((wref["omega_ast_deg_wls"] - rv_fit["omega_rv_deg"] + 180.0) % 360.0) - 180.0)
    check(
        abs(rv_fit["K"] - 22.49) < 0.10 and abs(rv_fit["sigma_K"] - 0.28) < 0.05,
        f"37-epoch Gaia RVS joint-period fit: K={rv_fit['K']:.3f}+/-{rv_fit['sigma_K']:.3f} km/s, gamma={rv_fit['gamma']:.2f} km/s",
    )
    check(
        abs(rv_circ["chi2"] - 26.24) < 0.05 and abs(rv_circ["chi2_nu"] - 0.772) < 0.005,
        f"Gaia RVS circular pure-RV optimum (P=196.115 d): chi2={rv_circ['chi2']:.2f} (chi2_nu={rv_circ['chi2_nu']:.3f}, 34 dof)",
    )
    check(dom < 5.0, f"Independent Ast/RV omega agreement: |delta_omega|={dom:.2f} deg")
    check(
        abs(rv_alias["chi2"] - 2314.92) < 0.10
        and abs(rv_alias["chi2_nu"] - 68.09) < 0.05
        and abs(d_lnL_zero - 1144.34) < 0.06
        and abs(d_lnL_free - 83.74) < 0.06,
        f"182.625 d alias rejected: chi2={rv_alias['chi2']:.1f} (chi2_nu={rv_alias['chi2_nu']:.1f}, 34 dof), "
        f"dlnL_zero={d_lnL_zero:.1f}, dlnL_free={d_lnL_free:.1f} (alias jit={j_al:.2f} km/s)",
    )

    # 4. Coupled Dark-Companion (a0 = a1) Joint Fits & Optical Light Ratio (beta) Non-Exclusion
    print("\n--- Coupled Dark-Companion (a0 = a1) & Optical Light-Ratio (beta) Audit ---")
    al89 = bd["astrometry_transits_all89"]
    check(al89["n"] == 89 and len(al89["t_obs"]) == 89, f"All-AGIS Gaia DR4 transit count n={al89['n']}")

    # Compute empirical single-transit sigma for 89-transit circular fit (matching audit.py)
    t89, s89, c89, pf89, y89 = al89["t_obs"], al89["sin_psi"], al89["cos_psi"], al89["plx_f"], al89["y_wmean"]
    ref89 = al89["ref_bjd_gaia"]
    A9 = [[0.0] * 9 for _ in range(9)]
    rhs9 = [0.0] * 9
    X9_rows = []
    for i in range(89):
        yr = (t89[i] - ref89) / DAY_YR
        phi0 = 2.0 * math.pi * (t89[i] - ref89) / 196.2
        cx, sx = math.cos(phi0), math.sin(phi0)
        xr = [s89[i], c89[i], s89[i] * yr, c89[i] * yr, pf89[i], c89[i] * cx, s89[i] * cx, c89[i] * sx, s89[i] * sx]
        X9_rows.append(xr)
        for j in range(9):
            rhs9[j] += xr[j] * y89[i]
            for k in range(9):
                A9[j][k] += xr[j] * xr[k]
    b9 = solve_linear_system(A9, rhs9)
    rss9 = sum((y89[i] - sum(X9_rows[i][j] * b9[j] for j in range(9))) ** 2 for i in range(89))
    emp_sig89 = math.sqrt(rss9 / (89 - 9))
    sig89_vec = [emp_sig89] * 89

    f89_free = fit_joint_circular_coupled(t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89)
    f89_dk_raw = fit_joint_circular_coupled(
        t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89,
        plx_offset=0.0, coupled_dark=True,
    )
    f89_dk_bias = fit_joint_circular_coupled(
        t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89,
        plx_offset=TENTATIVE_PLX_BIAS_MAS, coupled_dark=True,
    )
    dchi89_raw = f89_dk_raw["chi2"] - f89_free["chi2"]
    dchi89_bias = f89_dk_bias["chi2"] - f89_free["chi2"]
    m2_89_raw_A = [m2_from_KP_inc(f89_dk_raw["K_kms"], f89_dk_raw["P_d"], f89_dk_raw["inc_deg"], m) for m in (0.7, 1.5)]
    m2_89_raw_B = [m2_from_KP_inc(f89_dk_raw["K_kms"], f89_dk_raw["P_d"], f89_dk_raw["inc_deg"], m) for m in (3.5, 5.6)]
    m2_89_bias_A = [m2_from_KP_inc(f89_dk_bias["K_kms"], f89_dk_bias["P_d"], f89_dk_bias["inc_deg"], m) for m in (0.7, 1.5)]
    m2_89_bias_B = [m2_from_KP_inc(f89_dk_bias["K_kms"], f89_dk_bias["P_d"], f89_dk_bias["inc_deg"], m) for m in (3.5, 5.6)]

    check(
        abs(f89_dk_raw["inc_deg"] - 148.1) < 0.25
        and abs(dchi89_raw - 0.74) < 0.08
        and abs(m2_89_raw_A[0] - 2.54) < 0.05
        and abs(m2_89_raw_A[1] - 3.31) < 0.05
        and abs(m2_89_raw_B[0] - 4.73) < 0.08
        and abs(m2_89_raw_B[1] - 5.92) < 0.08,
        f"89-tr coupled dark (raw plx): i={f89_dk_raw['inc_deg']:.1f} deg, dchi2={dchi89_raw:.2f}, "
        f"M2(0.7-1.5)={m2_89_raw_A[0]:.2f}-{m2_89_raw_A[1]:.2f}, M2(3.5-5.6)={m2_89_raw_B[0]:.2f}-{m2_89_raw_B[1]:.2f} Msun",
    )
    check(
        abs(f89_dk_bias["inc_deg"] - 142.9) < 0.25
        and abs(dchi89_bias - 0.11) < 0.05
        and abs(m2_89_bias_A[0] - 1.95) < 0.05
        and abs(m2_89_bias_A[1] - 2.61) < 0.05
        and abs(m2_89_bias_B[0] - 3.84) < 0.08
        and abs(m2_89_bias_B[1] - 4.87) < 0.08,
        f"89-tr coupled dark (bias -0.0631 mas): i={f89_dk_bias['inc_deg']:.1f} deg, dchi2={dchi89_bias:.2f}, "
        f"M2(0.7-1.5)={m2_89_bias_A[0]:.2f}-{m2_89_bias_A[1]:.2f}, M2(3.5-5.6)={m2_89_bias_B[0]:.2f}-{m2_89_bias_B[1]:.2f} Msun",
    )

    # 76-transit WLS coupled dark-companion check
    s76 = [math.sin(p) for p in tr["psi"]]
    c76 = [math.cos(p) for p in tr["psi"]]
    sig76 = [math.hypot(e, wref["jit_ast_mas"]) for e in tr["err"]]
    f76_free = fit_joint_circular_coupled(tr["t"], s76, c76, tr["plx_f"], tr["y"], sig76, rvs["t"], rvs["rv"], rvs["err"], wref["t_ref"])
    f76_dk_raw = fit_joint_circular_coupled(
        tr["t"], s76, c76, tr["plx_f"], tr["y"], sig76, rvs["t"], rvs["rv"], rvs["err"], wref["t_ref"],
        plx_offset=0.0, coupled_dark=True,
    )
    f76_dk_bias = fit_joint_circular_coupled(
        tr["t"], s76, c76, tr["plx_f"], tr["y"], sig76, rvs["t"], rvs["rv"], rvs["err"], wref["t_ref"],
        plx_offset=TENTATIVE_PLX_BIAS_MAS, coupled_dark=True,
    )
    dchi76_raw = f76_dk_raw["chi2"] - f76_free["chi2"]
    dchi76_bias = f76_dk_bias["chi2"] - f76_free["chi2"]
    m2_76_raw_A = [m2_from_KP_inc(f76_dk_raw["K_kms"], f76_dk_raw["P_d"], f76_dk_raw["inc_deg"], m) for m in (0.7, 1.5)]
    m2_76_bias_A = [m2_from_KP_inc(f76_dk_bias["K_kms"], f76_dk_bias["P_d"], f76_dk_bias["inc_deg"], m) for m in (0.7, 1.5)]
    check(
        abs(f76_dk_raw["inc_deg"] - 149.9) < 0.25
        and abs(dchi76_raw - 0.96) < 0.08
        and abs(m2_76_raw_A[0] - 2.83) < 0.05
        and abs(m2_76_raw_A[1] - 3.64) < 0.05
        and abs(f76_dk_bias["inc_deg"] - 144.8) < 0.25
        and abs(dchi76_bias - 0.18) < 0.05
        and abs(m2_76_bias_A[0] - 2.13) < 0.05
        and abs(m2_76_bias_A[1] - 2.83) < 0.05,
        f"76-tr coupled dark: raw i={f76_dk_raw['inc_deg']:.1f} deg (dchi2={dchi76_raw:.2f}, M2={m2_76_raw_A[0]:.2f}-{m2_76_raw_A[1]:.2f}); "
        f"bias i={f76_dk_bias['inc_deg']:.1f} deg (dchi2={dchi76_bias:.2f}, M2={m2_76_bias_A[0]:.2f}-{m2_76_bias_A[1]:.2f})",
    )

    # Non-exclusion of beta = 0.08 and beta = 0.20 (retraction of <8% orbital limit)
    f89_b08_raw = fit_joint_circular_coupled(
        t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89,
        plx_offset=0.0, beta_light=0.08, m1_msun=1.0,
    )
    f89_b08_bias = fit_joint_circular_coupled(
        t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89,
        plx_offset=TENTATIVE_PLX_BIAS_MAS, beta_light=0.08, m1_msun=1.0,
    )
    f89_b20_raw = fit_joint_circular_coupled(
        t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89,
        plx_offset=0.0, beta_light=0.20, m1_msun=1.0,
    )
    f89_b20_bias = fit_joint_circular_coupled(
        t89, s89, c89, pf89, y89, sig89_vec, rvs["t"], rvs["rv"], rvs["err"], ref89,
        plx_offset=TENTATIVE_PLX_BIAS_MAS, beta_light=0.20, m1_msun=1.0,
    )
    dc_b08_raw = f89_b08_raw["chi2"] - f89_free["chi2"]
    dc_b08_bias = f89_b08_bias["chi2"] - f89_free["chi2"]
    dc_b20_raw = f89_b20_raw["chi2"] - f89_free["chi2"]
    dc_b20_bias = f89_b20_bias["chi2"] - f89_free["chi2"]
    check(
        0.45 <= dc_b08_bias <= 0.65 and 1.15 <= dc_b08_raw <= 1.40
        and 1.25 <= dc_b20_bias <= 1.50 and 1.95 <= dc_b20_raw <= 2.20,
        f"Orbital beta non-exclusion verified: dchi2(beta=0.08)={dc_b08_bias:.2f}-{dc_b08_raw:.2f}, "
        f"dchi2(beta=0.20)={dc_b20_bias:.2f}-{dc_b20_raw:.2f} (<8% limit retracted)",
    )

    # Uncoupled diagnostic M2 at i = 140.0 deg from authoritative pure-RV f(M) = 0.2312 (K = 22.49, P = 196.114 d)
    prv = bd["gaia_rvs_epochs"]["pure_rv_audit"]
    f_M_calc = SPEC_F_CONST * (prv["K_kms"] ** 3) * prv["P_d"] * ((1.0 - prv["e"] ** 2) ** 1.5)
    f_M_auth = prv["f_M_msun"]
    sin_i = math.sin(math.radians(oa["inc_deg"]))
    f_eff = f_M_auth / (sin_i ** 3)
    m2_unc = [solve_m2(f_eff, m) for m in (0.7, 1.5, 3.5, 5.6)]
    check(
        abs(f_M_calc - f_M_auth) < 0.0002
        and abs(f_M_auth - 0.2312) < 1e-4
        and abs(m2_unc[0] - 1.72) < 0.01
        and abs(m2_unc[1] - 2.34) < 0.01
        and abs(m2_unc[2] - 3.49) < 0.01
        and abs(m2_unc[3] - 4.45) < 0.01,
        f"Uncoupled diagnostic (i=140.0 deg, f(M)={f_M_auth:.4f}): M2(0.7-1.5)={m2_unc[0]:.2f}-{m2_unc[1]:.2f}, "
        f"M2(3.5-5.6)={m2_unc[2]:.2f}-{m2_unc[3]:.2f} Msun",
    )

    # 5. Deduplicated Gaia G Photometry CV, TESS Flatness, AllWISE SED & P_perp Shift Invariance
    ps = bd["photometry_and_sed"]
    n_uniq_g, amp_p2, cv0, cv1 = check_gaia_g_cv(ps["gaia_epoch_photometry_matched"])
    check(
        n_uniq_g == 89 and abs(amp_p2 - 1.51) < 0.05 and abs(cv0 - 2.516) < 0.01 and abs(cv1 - 2.519) < 0.01 and cv1 >= cv0,
        f"Gaia G 89 unique epochs: sim 2*psi P/2 amp={amp_p2:.2f} mmag, CV RMS {cv0:.3f} -> {cv1:.3f} mmag (no CV gain)",
    )
    check(
        ps["tess_s31_qlp"]["rms_ppm"] == 601 and abs(ps["sed_galex_2mass_allwise"]["W1_minus_W3"] - 0.011) < 1e-4,
        "TESS S31 QLP flatness (601 ppm) & AllWISE W1-W3=+0.011 (zero 12 um dust) verified",
    )

    syn_rv = [12.3, -4.1, 8.7, 21.5, -11.2, 5.4, -8.9, 14.0, 3.2, -16.8, 9.1, -2.5]
    syn_err = [0.8, 1.2, 0.5, 1.5, 0.9, 0.2, 0.2, 0.2, 0.2, 0.6, 0.7, 0.5]
    syn_srv = ["GAIA"] * 5 + ["APOGEE"] * 4 + ["GALAH"] * 3
    r0 = apply_p_perp_gamma_inst(syn_rv, syn_err, syn_srv)
    offsets = {"GAIA": 17.3, "APOGEE": -42.8, "GALAH": 88.1}
    r1 = apply_p_perp_gamma_inst([v + offsets[s] for v, s in zip(syn_rv, syn_srv)], syn_err, syn_srv)
    r2 = apply_p_perp_gamma_inst(r0, syn_err, syn_srv)
    max_shift_err = max(abs(a - b) for a, b in zip(r0, r1))
    max_idem_err = max(abs(a - b) for a, b in zip(r0, r2))
    check(max_shift_err < 1e-13, f"P_perp^(gamma_inst) shift invariance max |dr| = {max_shift_err:.3e} km/s")
    check(max_idem_err < 1e-14, f"P_perp^(gamma_inst) idempotence max |P^2 r - P r| = {max_idem_err:.3e} km/s")

    print("\n============================================================")
    if not failures:
        print("ALL BD-11 557 v2 VERIFICATION CHECKS PASSED (0 FAILURES)!")
        return 0
    print(f"VERIFICATION FAILED WITH {len(failures)} FAILURE(S):")
    for fmsg in failures:
        print("  -", fmsg)
    return 1


if __name__ == "__main__":
    sys.exit(main())
