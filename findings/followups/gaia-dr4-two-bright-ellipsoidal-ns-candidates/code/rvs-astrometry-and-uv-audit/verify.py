#!/usr/bin/env python3
"""
Pure Python 3 standard-library verification script for the follow-up audit of
TIC 435074133 (Gaia DR4 2015106850361339648) & TIC 100518083 (Gaia DR4 6474877573424271232).

Run with:
    python3 -I findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/verify.py

Recomputes from compact bundled raw Gaia DR4 epoch astrometry, raw Gaia DR4 RVS
transit spectra, archival multi-band photometry (GALEX GR6/7, SkyMapper DR4, 2MASS,
AllWISE, APASS), and multi-sector TESS harmonic tables with zero third-party packages.
"""
from __future__ import annotations

import csv
import json
import math
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAIA_DR4_REF_TGAIA = 2739.375  # J2017.5 in Gaia TCB days (JD 2457936.875 - 2455197.5)
C_KMS = 299792.458
AU_KM = 149597870.7
CAII_VAC_NM = (850.035, 854.444, 866.452)
CAII_WEIGHTS = (0.45, 1.00, 0.85)


# ---------------------------------------------------------------------------
# Pure-stdlib linear algebra & exact special functions
# ---------------------------------------------------------------------------
def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting for small dense systems."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        if abs(d) < 1e-18:
            raise ValueError("Singular normal matrix")
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col:
                f = M[r][col]
                if f != 0.0:
                    for j in range(col, n + 1):
                        M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def ols_fit(X: list[list[float]], y: list[float]) -> tuple[list[float], float, list[float]]:
    """Ordinary least squares via normal equations; returns (beta, rss, resid)."""
    p = len(X[0])
    n = len(y)
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for i in range(n):
        xi = X[i]
        yi = y[i]
        for j in range(p):
            xij = xi[j]
            Xty[j] += xij * yi
            row = XtX[j]
            for k in range(j, p):
                row[k] += xij * xi[k]
    for j in range(p):
        for k in range(j):
            XtX[j][k] = XtX[k][j]
    beta = solve_linear(XtX, Xty)
    resid = [y[i] - sum(X[i][j] * beta[j] for j in range(p)) for i in range(n)]
    rss = sum(r * r for r in resid)
    return beta, rss, resid


def gram_schmidt_cols(A: list[list[float]]) -> list[list[float]]:
    """Modified Gram-Schmidt orthonormal basis Q for columns of A (n x k)."""
    n = len(A)
    k = len(A[0])
    Q_cols: list[list[float]] = []
    for j in range(k):
        v = [A[i][j] for i in range(n)]
        for q in Q_cols:
            dot = sum(v[i] * q[i] for i in range(n))
            for i in range(n):
                v[i] -= dot * q[i]
        norm = math.sqrt(sum(x * x for x in v))
        Q_cols.append([x / norm for x in v])
    return Q_cols


def project_out(Q_cols: list[list[float]], v: list[float]) -> list[float]:
    """Project vector v orthogonal to orthonormal column basis Q_cols."""
    out = v[:]
    n = len(v)
    for q in Q_cols:
        dot = sum(out[i] * q[i] for i in range(n))
        for i in range(n):
            out[i] -= dot * q[i]
    return out


def f_sf_df1_4(f_stat: float, df2: int) -> float:
    """Exact survival function P(F_{4, df2} >= f_stat) using I_x(df2/2, 2) = x^b (1 + b(1-x))."""
    if f_stat <= 0.0:
        return 1.0
    x = df2 / (df2 + 4.0 * f_stat)
    b = 0.5 * df2
    return (x ** b) * (1.0 + b * (1.0 - x))


def norm_isf(p: float) -> float:
    """Exact inverse normal survival function via Newton-Raphson on erfc."""
    if p >= 0.5:
        return -norm_isf(1.0 - p) if p < 1.0 else -1e9
    p = max(p, 1e-300)
    t = math.sqrt(-2.0 * math.log(p))
    z = t - (2.515517 + 0.802853 * t + 0.010328 * t * t) / (
        1.0 + 1.432788 * t + 0.189269 * t * t + 0.001308 * t * t * t
    )
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    inv_sqrt2pi = 1.0 / math.sqrt(2.0 * math.pi)
    for _ in range(8):
        sf = 0.5 * math.erfc(z * inv_sqrt2)
        pdf = inv_sqrt2pi * math.exp(-0.5 * z * z)
        if pdf <= 0.0:
            break
        z += (sf - p) / pdf
    return z


def solve_kepler_scalar(M: float, e: float) -> float:
    E = M
    for _ in range(12):
        E -= (E - e * math.sin(E) - M) / (1.0 - e * math.cos(E))
    return E


def kepler_rv_scalar(t_gaia: float, orb: dict) -> float:
    P = orb["period"]
    e = orb["eccentricity"]
    w = math.radians(orb["arg_periastron_deg"])
    K = orb["semi_amplitude_primary"]
    gamma = orb["center_of_mass_velocity"]
    tp = GAIA_DR4_REF_TGAIA + orb["t_periastron"]
    M = (2.0 * math.pi * (t_gaia - tp) / P) % (2.0 * math.pi)
    E = solve_kepler_scalar(M, e)
    nu = 2.0 * math.atan2(math.sqrt(1.0 + e) * math.sin(0.5 * E), math.sqrt(1.0 - e) * math.cos(0.5 * E))
    return gamma + K * (math.cos(nu + w) + e * math.cos(w))


def solve_m2_bisect(fM: float, M1: float, sini: float) -> float:
    rhs = fM / max(sini ** 3, 1e-12)
    lo, hi = 1e-4, 200.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) - rhs * ((M1 + mid) ** 2) < 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def percentile_sorted(vals: list[float], q: float) -> float:
    n = len(vals)
    pos = (q / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return vals[lo] * (1.0 - frac) + vals[hi] * frac


def interp_uniform(x_query: float, x0: float, dx: float, y: list[float]) -> float | None:
    pos = (x_query - x0) / dx
    if pos < 0.0 or pos > len(y) - 1:
        return None
    i = int(math.floor(pos))
    if i >= len(y) - 1:
        v = y[-1]
        return None if v <= 0.0 else v
    v0, v1 = y[i], y[i + 1]
    if v0 <= 0.0 or v1 <= 0.0:
        return None
    f = pos - i
    return v0 * (1.0 - f) + v1 * f


def interp_uniform_signed(x_query: float, x0: float, dx: float, y: list[float | None]) -> float | None:
    pos = (x_query - x0) / dx
    if pos < 0.0 or pos > len(y) - 1:
        return None
    i = int(math.floor(pos))
    if i >= len(y) - 1:
        return y[-1]
    v0, v1 = y[i], y[i + 1]
    if v0 is None or v1 is None:
        return None
    f = pos - i
    return v0 * (1.0 - f) + v1 * f


# ---------------------------------------------------------------------------
# 1. Astrometry, Scan-Angle F-Tests, Coupled beta_G Profile & Bayesian 3D Mass
# ---------------------------------------------------------------------------
def load_astrom_csv(path: Path) -> tuple[list[float], list[float], list[float], list[float], list[float]]:
    t_l, al_l, err_l, psi_l, pf_l = [], [], [], [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            t_l.append(float(row["t_gaia_d"]))
            al_l.append(float(row["al_mas"]))
            err_l.append(float(row["al_err_mas"]))
            psi_l.append(float(row["scan_pa_deg"]))
            pf_l.append(float(row["plx_factor"]))
    return t_l, al_l, err_l, psi_l, pf_l


def run_astrometry_audit(cat: dict, csv_path: Path, M1_val: float, M1_err: float, run_null_trials: bool) -> dict:
    t_tr, al_tr, err_tr, psi_deg, pf_tr = load_astrom_csv(csv_path)
    n = len(t_tr)
    orb = cat["nss_two_body_orbit"]
    gs = cat["gaia_source"]
    P = orb["period"]
    e = orb["eccentricity"]
    w_rv = math.radians(orb["arg_periastron_deg"])
    K1 = orb["semi_amplitude_primary"]
    K1_err = orb["semi_amplitude_primary_error"]
    e_err = orb["eccentricity_error"]
    fM = orb["mass_function"]
    tp = GAIA_DR4_REF_TGAIA + orb["t_periastron"]
    plx_raw = gs["parallax"]
    plx_corr = plx_raw - gs["tentative_parallax_bias"]

    psi_rad = [math.radians(p) for p in psi_deg]
    s_psi = [math.sin(p) for p in psi_rad]
    c_psi = [math.cos(p) for p in psi_rad]
    dt_yr = [(t - GAIA_DR4_REF_TGAIA) / 365.25 for t in t_tr]
    X5 = [[s_psi[i], c_psi[i], dt_yr[i] * s_psi[i], dt_yr[i] * c_psi[i], pf_tr[i]] for i in range(n)]

    # 5-parameter single-star benchmark (1/err_tr weights)
    X5_w5 = [[v / err_tr[i] for v in X5[i]] for i in range(n)]
    y_w5 = [al_tr[i] / err_tr[i] for i in range(n)]
    b5, _, _ = ols_fit(X5_w5, y_w5)

    # Exact F-tests (W = 1 / sqrt(err^2 + 0.02^2))
    W = [1.0 / math.sqrt(err_tr[i] ** 2 + 0.02 ** 2) for i in range(n)]
    X5w = [[v * W[i] for v in X5[i]] for i in range(n)]
    Q5 = gram_schmidt_cols(X5w)
    yw = [al_tr[i] * W[i] for i in range(n)]
    y_perp = project_out(Q5, yw)
    rss5 = sum(v * v for v in y_perp)

    def make_B4p(P_test: float, Q_basis: list[list[float]], w_vec: list[float]) -> list[list[float]]:
        cols = [[], [], [], []]
        sq1me2 = math.sqrt(1.0 - e * e)
        for i in range(n):
            M = (2.0 * math.pi * (t_tr[i] - tp) / P_test) % (2.0 * math.pi)
            E = solve_kepler_scalar(M, e)
            Xo = math.cos(E) - e
            Yo = sq1me2 * math.sin(E)
            wi = w_vec[i]
            cols[0].append(Xo * c_psi[i] * wi)
            cols[1].append(Xo * s_psi[i] * wi)
            cols[2].append(Yo * c_psi[i] * wi)
            cols[3].append(Yo * s_psi[i] * wi)
        pcols = [project_out(Q_basis, col) for col in cols]
        return [[pcols[j][i] for j in range(4)] for i in range(n)]

    B4p = make_B4p(P, Q5, W)
    b4, rss9, _ = ols_fit(B4p, y_perp)
    F_9v5 = ((rss5 - rss9) / 4.0) / (rss9 / (n - 9))
    p_9v5 = f_sf_df1_4(F_9v5, n - 9)
    sig_9v5 = norm_isf(p_9v5)

    # Free Campbell omega_ast check against omega_rv
    A, B, Fv, G = b4
    w_plus_O = math.atan2(B - Fv, A + G)
    w_minus_O = math.atan2(-B - Fv, A - G)
    w_ast_deg = math.degrees(0.5 * (w_plus_O + w_minus_O)) % 180.0
    w_rv_mod = orb["arg_periastron_deg"] % 180.0
    d_omega = abs(w_ast_deg - w_rv_mod)
    d_omega = min(d_omega, 180.0 - d_omega)
    u_ti = 0.5 * (A * A + B * B + Fv * Fv + G * G)
    v_ti = A * G - B * Fv
    a0_free = math.sqrt(max(u_ti + math.sqrt(max(u_ti * u_ti - v_ti * v_ti, 0.0)), 0.0))

    # Scan-angle harmonics (2*psi, 3*psi) & EXACT joint 13-parameter F_13v9sa
    sa_cols = [
        [math.cos(2.0 * psi_rad[i]) * W[i] for i in range(n)],
        [math.sin(2.0 * psi_rad[i]) * W[i] for i in range(n)],
        [math.cos(3.0 * psi_rad[i]) * W[i] for i in range(n)],
        [math.sin(3.0 * psi_rad[i]) * W[i] for i in range(n)],
    ]
    Xsap_cols = [project_out(Q5, col) for col in sa_cols]
    Xsap = [[Xsap_cols[j][i] for j in range(4)] for i in range(n)]
    _, rss9sa, _ = ols_fit(Xsap, y_perp)
    F_sa = ((rss5 - rss9sa) / 4.0) / (rss9sa / (n - 9))

    Xjoint = [Xsap[i] + B4p[i] for i in range(n)]
    _, rss13, _ = ols_fit(Xjoint, y_perp)
    F_13v9sa = ((rss9sa - rss13) / 4.0) / (rss13 / (n - 13))
    p_13v9sa = f_sf_df1_4(F_13v9sa, n - 13)
    sig_13v9sa = norm_isf(p_13v9sa)

    # 2000 random-period null trials (optional for detected orbit)
    n_beat_2000 = None
    max_F_rand = None
    if run_null_trials:
        rng = random.Random(2026)
        n_beat_2000 = 0
        max_F_rand = 0.0
        f_min, f_max = 1.0 / 60.0, 1.0 / 1.2
        trials = 0
        while trials < 2000:
            Pr = 1.0 / rng.uniform(f_min, f_max)
            if abs(Pr - P) / P <= 0.01:
                continue
            trials += 1
            Br = make_B4p(Pr, Q5, W)
            _, rss_r, _ = ols_fit(Br, y_perp)
            Fr = ((rss5 - rss_r) / 4.0) / (rss_r / (n - 9))
            if Fr > max_F_rand:
                max_F_rand = Fr
            if Fr >= F_9v5:
                n_beat_2000 += 1

    # Calibrate empirical transit error floor s_jit so chi2_9 / (n - 9) = 1.0
    sq1me2 = math.sqrt(1.0 - e * e)
    X9_raw = []
    for i in range(n):
        M = (2.0 * math.pi * (t_tr[i] - tp) / P) % (2.0 * math.pi)
        E = solve_kepler_scalar(M, e)
        Xo = math.cos(E) - e
        Yo = sq1me2 * math.sin(E)
        X9_raw.append(X5[i] + [Xo * c_psi[i], Xo * s_psi[i], Yo * c_psi[i], Yo * s_psi[i]])

    def chi2_red_diff(sj: float) -> float:
        inv_s = [1.0 / math.sqrt(err_tr[i] ** 2 + sj * sj) for i in range(n)]
        Xw = [[v * inv_s[i] for v in X9_raw[i]] for i in range(n)]
        yw0 = [al_tr[i] * inv_s[i] for i in range(n)]
        _, rss, _ = ols_fit(Xw, yw0)
        return rss / (n - 9) - 1.0

    if chi2_red_diff(0.0) > 0.0:
        lo, hi = 0.0, 0.5
        for _ in range(45):
            mid = 0.5 * (lo + hi)
            if chi2_red_diff(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        s_jit = 0.5 * (lo + hi)
    else:
        s_jit = 0.0

    Wcal = [1.0 / math.sqrt(err_tr[i] ** 2 + s_jit * s_jit) for i in range(n)]
    Q5c = gram_schmidt_cols([[v * Wcal[i] for v in X5[i]] for i in range(n)])
    ywc = [al_tr[i] * Wcal[i] for i in range(n)]
    ypc = project_out(Q5c, ywc)
    chi2_null = sum(v * v for v in ypc)
    B4pc = make_B4p(P, Q5c, Wcal)

    # Calibrated-error free Thiele-Innes |Delta omega| check
    b4c, _, _ = ols_fit(B4pc, ypc)
    Ac, Bc, Fvc, Gc = b4c
    wc_plus_O = math.atan2(Bc - Fvc, Ac + Gc)
    wc_minus_O = math.atan2(-Bc - Fvc, Ac - Gc)
    wc_ast_deg = math.degrees(0.5 * (wc_plus_O + wc_minus_O)) % 180.0
    d_omega_cal = abs(wc_ast_deg - w_rv_mod)
    d_omega_cal = min(d_omega_cal, 180.0 - d_omega_cal)

    # Leave-one-transit-out (LOTO) dchi2 range on calibrated errors
    loto_dchi2 = []
    for drop in range(n):
        idx = [i for i in range(n) if i != drop]
        X5_d = [[v * Wcal[i] for v in X5[i]] for i in idx]
        X9_d = [[v * Wcal[i] for v in X9_raw[i]] for i in idx]
        y_d = [al_tr[i] * Wcal[i] for i in idx]
        _, r5_d, _ = ols_fit(X5_d, y_d)
        _, r9_d, _ = ols_fit(X9_d, y_d)
        loto_dchi2.append(r5_d - r9_d)

    # Precompute 4x4 Gram matrix G4 = B4pc^T B4pc and 4-vector h4 = B4pc^T ypc for fast exact grid!
    G4 = [[0.0] * 4 for _ in range(4)]
    h4 = [0.0] * 4
    for i in range(n):
        row = B4pc[i]
        yi = ypc[i]
        for j in range(4):
            h4[j] += row[j] * yi
            for k in range(4):
                G4[j][k] += row[j] * row[k]

    a1_sini_au = K1 * (P * 86400.0) * math.sqrt(1.0 - e * e) / (2.0 * math.pi * AU_KM)
    # Strictly primary-dominated SB1 domain beta_G in [0.00, 0.50] (zero 0.60 clipping!)
    beta_grid = [0.01 * k for k in range(51)]
    cosi_grid = [-0.99 + 1.98 * k / 98.0 for k in range(99)]
    om_grid = [2.0 * math.pi * k / 72.0 for k in range(72)]
    cw, sw = math.cos(w_rv), math.sin(w_rv)

    coupled = {}
    for plx_lbl, plx_val in (("corr", plx_corr), ("raw", plx_raw)):
        a1_sini_mas = a1_sini_au * plx_val
        prof = [1e18] * len(beta_grid)
        logL_dark_ci = []
        logL_free_ci = []
        for ci in cosi_grid:
            si = math.sqrt(max(1.0 - ci * ci, 1e-8))
            M2_i = solve_m2_bisect(fM, M1_val, si)
            B_i = M2_i / (M1_val + M2_i)
            a1_i = a1_sini_mas / si
            a0_vec = [a1_i * (1.0 - b / B_i) for b in beta_grid]
            ll_dark_om = []
            ll_free_om = []
            for Om in om_grid:
                cO, sO = math.cos(Om), math.sin(Om)
                u = (
                    cw * cO - sw * sO * ci,
                    cw * sO + sw * cO * ci,
                    -sw * cO - cw * sO * ci,
                    -sw * sO + cw * cO * ci,
                )
                vy = u[0] * h4[0] + u[1] * h4[1] + u[2] * h4[2] + u[3] * h4[3]
                vv = 0.0
                for j in range(4):
                    uj = u[j]
                    g_row = G4[j]
                    vv += uj * (g_row[0] * u[0] + g_row[1] * u[1] + g_row[2] * u[2] + g_row[3] * u[3])
                c2_b = [chi2_null - 2.0 * a0 * vy + (a0 * a0) * vv for a0 in a0_vec]
                for kb, c2v in enumerate(c2_b):
                    if c2v < prof[kb]:
                        prof[kb] = c2v
                ll_dark_om.append(-0.5 * c2_b[0])
                ll_b = [-0.5 * c2v for c2v in c2_b]
                mb = max(ll_b)
                ll_free_om.append(mb + math.log(sum(math.exp(x - mb) for x in ll_b) / len(ll_b)))
            md = max(ll_dark_om)
            logL_dark_ci.append(md + math.log(sum(math.exp(x - md) for x in ll_dark_om) / len(ll_dark_om)))
            mf = max(ll_free_om)
            logL_free_ci.append(mf + math.log(sum(math.exp(x - mf) for x in ll_free_om) / len(ll_free_om)))

        c2_min = min(prof)
        best_idx = prof.index(c2_min)
        ok95 = [beta_grid[k] for k, v in enumerate(prof) if v <= c2_min + 3.8415]
        ok95_40 = [beta_grid[k] for k, v in enumerate(prof) if v <= c2_min + 4.0]
        entry = {
            "a1_sini_mas": a1_sini_mas,
            "beta_best": beta_grid[best_idx],
            "beta_95_lo": min(ok95),
            "beta_95_hi": max(ok95),
            "beta_95_lo_d4": min(ok95_40),
            "beta_95_hi_d4": max(ok95_40),
            "dchi2_dark_b0": prof[0] - c2_min,
            "dchi2_twin_b50": prof[-1] - c2_min,
        }

        if run_null_trials:
            # Exact Coupled Bayesian 3D (i, M2) posterior with isotropic p(cos i) = const
            for mode_lbl, logL in (("dark", logL_dark_ci), ("free_beta", logL_free_ci)):
                mx = max(logL)
                ws = [math.exp(x - mx) for x in logL]
                tot = sum(ws)
                cdf = []
                acc = 0.0
                for wv in ws:
                    acc += wv / tot
                    cdf.append(acc)
                rng_b = random.Random(42)
                incs = []
                m2s = []
                n_draw = 20000
                for _ in range(n_draw):
                    u_r = rng_b.random()
                    # binary search in cdf
                    lo_c, hi_c = 0, len(cdf) - 1
                    while lo_c < hi_c:
                        mid_c = (lo_c + hi_c) // 2
                        if cdf[mid_c] < u_r:
                            lo_c = mid_c + 1
                        else:
                            hi_c = mid_c
                    ci_s = cosi_grid[lo_c]
                    si_s = math.sqrt(max(1.0 - ci_s * ci_s, 1e-8))
                    incs.append(math.degrees(math.acos(abs(ci_s))))
                    m1_s = min(max(rng_b.gauss(M1_val, M1_err), 0.5), 3.0)
                    k1_s = rng_b.gauss(K1, K1_err)
                    e_s = min(max(rng_b.gauss(e, e_err), 0.0), 0.5)
                    fm_s = 1.036149e-7 * (k1_s ** 3) * P * ((1.0 - e_s * e_s) ** 1.5)
                    rhs = fm_s / (si_s ** 3)
                    m2 = 1.2
                    for _ in range(10):
                        fv = m2 ** 3 - rhs * ((m1_s + m2) ** 2)
                        dfv = 3.0 * m2 * m2 - 2.0 * rhs * (m1_s + m2)
                        m2 = max(m2 - fv / dfv, 0.05)
                    m2s.append(m2)
                incs.sort()
                m2s.sort()
                p_ns = 100.0 * sum(1 for x in m2s if x > 1.38) / n_draw
                entry[f"bayes_{mode_lbl}"] = {
                    "inc_med": percentile_sorted(incs, 50),
                    "inc_68": (percentile_sorted(incs, 16), percentile_sorted(incs, 84)),
                    "inc_95": (percentile_sorted(incs, 2.5), percentile_sorted(incs, 97.5)),
                    "m2_med": percentile_sorted(m2s, 50),
                    "m2_68": (percentile_sorted(m2s, 16), percentile_sorted(m2s, 84)),
                    "m2_95": (percentile_sorted(m2s, 2.5), percentile_sorted(m2s, 97.5)),
                    "m2_3sig_floor": percentile_sorted(m2s, 0.135),
                    "p_gt_138_pct": p_ns,
                }
        coupled[plx_lbl] = entry

    return {
        "n_tr": n,
        "plx_rec": b5[4],
        "plx_cat": plx_raw,
        "pmra_rec": b5[2],
        "pmra_cat": gs["pmra"],
        "pmdec_rec": b5[3],
        "pmdec_cat": gs["pmdec"],
        "F_9v5": F_9v5,
        "p_9v5": p_9v5,
        "sig_9v5": sig_9v5,
        "F_sa": F_sa,
        "F_13v9sa": F_13v9sa,
        "p_13v9sa": p_13v9sa,
        "sig_13v9sa": sig_13v9sa,
        "a0_free_mas": a0_free,
        "delta_omega_deg": d_omega,
        "delta_omega_cal_deg": d_omega_cal,
        "s_jit_mas": s_jit,
        "loto_dchi2_min": min(loto_dchi2),
        "loto_dchi2_max": max(loto_dchi2),
        "n_beat_2000": n_beat_2000,
        "max_F_rand": max_F_rand,
        "coupled": coupled,
    }


# ---------------------------------------------------------------------------
# 2. Raw Gaia DR4 EPOCH_SPECTRUM_RVS Audit (Linear + Median Continuum)
# ---------------------------------------------------------------------------
def run_rvs_audit(cat: dict, rvs_path: Path) -> dict:
    raw = json.loads(rvs_path.read_text())
    orb = cat["nss_two_body_orbit"]
    gamma = orb["center_of_mass_velocity"]
    K1 = orb["semi_amplitude_primary"]
    w0 = raw["wave_start_nm"]
    dw = raw["wave_step_nm"]
    nw = raw["n_wave"]
    w_grid = [w0 + i * dw for i in range(nw)]

    # Precompute Ca II Gaussian matched-filter templates (NIST vacuum wavelengths)
    line_tmpls = []
    for lc in CAII_VAC_NM:
        tm = [math.exp(-0.5 * ((w - lc) / 0.09) ** 2) for w in w_grid]
        s = sum(tm)
        line_tmpls.append([v / s for v in tm])
    ca_tmpl = [
        CAII_WEIGHTS[0] * line_tmpls[0][i]
        + CAII_WEIGHTS[1] * line_tmpls[1][i]
        + CAII_WEIGHTS[2] * line_tmpls[2][i]
        for i in range(nw)
    ]
    sc = sum(ca_tmpl)
    ca_tmpl = [v / sc for v in ca_tmpl]

    off_shifts = [(-6.0 + 4.5 * k / 11.0) for k in range(12)] + [(1.5 + 4.5 * k / 11.0) for k in range(12)]
    off_tmpls = []
    for sh in off_shifts:
        tm = [
            sum(amp * math.exp(-0.5 * ((w - (lc + sh)) / 0.09) ** 2) for lc, amp in zip(CAII_VAC_NM, CAII_WEIGHTS))
            for w in w_grid
        ]
        st = sum(tm)
        off_tmpls.append([v / st for v in tm])

    # Clean continuum windows away from Ca II triplet
    clean_idx = [
        i for i, w in enumerate(w_grid)
        if (847.2 <= w <= 848.8) or (851.5 <= w <= 853.0) or (856.0 <= w <= 858.5)
        or (861.5 <= w <= 864.5) or (868.0 <= w <= 869.0)
    ]

    spectra_lin = []
    spectra_med = []
    omitted_checks = []
    for tr in raw["transits"]:
        f_raw = [x / 10000.0 for x in tr["f1e4"]]
        rv1 = kepler_rv_scalar(tr["t_gaia_d"], orb)
        drv1 = rv1 - gamma

        # Clean-window linear continuum fit
        c_pts = [(w_grid[i] - 858.0, f_raw[i]) for i in clean_idx if f_raw[i] > 0.0]
        xm = sum(x for x, _ in c_pts) / len(c_pts)
        ym = sum(y for _, y in c_pts) / len(c_pts)
        sxx = sum((x - xm) ** 2 for x, _ in c_pts)
        sxy = sum((x - xm) * (y - ym) for x, y in c_pts)
        slope = sxy / sxx
        intercept = ym - slope * xm
        f_lin = [f_raw[i] / (intercept + slope * (w_grid[i] - 858.0)) if f_raw[i] > 0.0 else 0.0 for i in range(nw)]

        # Median upper-50% continuum fit (comparison benchmark)
        valid_f = sorted(x for x in f_raw if x > 0.0)
        p50 = percentile_sorted(valid_f, 50)
        cont_med = statistics.median([x for x in valid_f if x > p50])
        f_med = [x / cont_med if x > 0.0 else 0.0 for x in f_raw]

        spectra_lin.append((tr["tid"], tr["in_rvs_single"], rv1, drv1, f_lin))
        spectra_med.append((tr["tid"], tr["in_rvs_single"], rv1, drv1, f_med))

        if not tr["in_rvs_single"]:
            # Inspect direct raw 854.444 nm double troughs and inter-trough continuum ridge peak in [-30, +30] km/s
            lam_p = 854.444 * (1.0 + rv1 / C_KMS)
            lam_s = 854.444 * (1.0 + (gamma - drv1 / 0.90) / C_KMS)
            mid_vals = [
                f_lin[j] for j in range(nw)
                if f_lin[j] > 0.0 and abs((w_grid[j] / 854.444 - 1.0) * C_KMS - gamma) <= 30.0
            ]
            omitted_checks.append({
                "tid": tr["tid"],
                "drv1": drv1,
                "v2_pred": -drv1 / 0.90,
                "f_prim_854": interp_uniform(lam_p, w0, dw, f_lin),
                "f_mid_854": max(mid_vals),
                "f_sec_854": interp_uniform(lam_s, w0, dw, f_lin),
            })

    def analyze_mode(spectra: list, balanced: bool) -> dict:
        # Shift each spectrum into primary rest frame
        prim_pos, prim_neg, prim_all = [], [], []
        for _, _, rv1, drv1, fl in spectra:
            fac = 1.0 + rv1 / C_KMS
            row = [interp_uniform(w * fac, w0, dw, fl) for w in w_grid]
            prim_all.append(row)
            if drv1 > 0.4 * K1:
                prim_pos.append(row)
            elif drv1 < -0.4 * K1:
                prim_neg.append(row)

        def col_median(rows: list[list[float | None]]) -> list[float]:
            out = []
            for j in range(nw):
                vs = [r[j] for r in rows if r[j] is not None]
                out.append(statistics.median(vs) if vs else 1.0)
            return out

        if balanced:
            mp = col_median(prim_pos)
            mn = col_median(prim_neg)
            prim_med = [0.5 * (mp[j] + mn[j]) for j in range(nw)]
        else:
            prim_med = col_median(prim_all)

        prim_depth = sum((1.0 - prim_med[j]) * ca_tmpl[j] for j in range(nw))
        quad = []
        for tid, in_s, rv1, drv1, fl in spectra:
            if abs(drv1) < 0.4 * K1:
                continue
            inv_fac = 1.0 / (1.0 + rv1 / C_KMS)
            res = []
            for j, w in enumerate(w_grid):
                if fl[j] <= 0.0:
                    res.append(None)
                else:
                    pm = interp_uniform(w * inv_fac, w0, dw, prim_med)
                    res.append(fl[j] - (pm if pm is not None else 1.0))
            quad.append((rv1, drv1, fl, res))

        def eval_q(items: list, q: float) -> tuple[float, float, float, list[float]]:
            shifted = []
            for _, drv1, _, res in items:
                fac = 1.0 + (gamma - drv1 / q) / C_KMS
                shifted.append([interp_uniform_signed(w * fac, w0, dw, res) for w in w_grid])
            med = []
            for j in range(nw):
                vs = [r[j] for r in shifted if r[j] is not None]
                med.append(statistics.median(vs) if vs else 0.0)
            depth = sum((-med[j]) * ca_tmpl[j] for j in range(nw))
            per_line = [sum((-med[j]) * tm[j] for j in range(nw)) for tm in line_tmpls]
            off_v = [sum((-med[j]) * ot[j] for j in range(nw)) for ot in off_tmpls]
            sig = statistics.stdev(off_v)
            return depth, sig, depth / sig, per_line

        d90, s90, snr90, pl90 = eval_q(quad, 0.90)
        _, _, snrp, _ = eval_q([x for x in quad if x[1] > 0.0], 0.90)
        _, _, snrn, _ = eval_q([x for x in quad if x[1] < 0.0], 0.90)

        # Also check best absorption across q in [0.4, 2.5] step 0.1
        best_abs = (-1e9, 0.0, 0.0, 0.0)
        for iq in range(4, 26):
            qv = iq / 10.0
            dq, sq, snrq, _ = eval_q(quad, qv)
            if snrq > best_abs[0]:
                best_abs = (snrq, qv, dq, sq)

        # Raw median flux at q=0.90 secondary Ca II velocity
        raw_sec_flux = []
        for _, drv1, fl, _ in quad:
            fac = 1.0 + (gamma - drv1 / 0.90) / C_KMS
            val = 0.0
            wt = 0.0
            for j, w in enumerate(w_grid):
                if ca_tmpl[j] > 1e-4:
                    fv = interp_uniform(w * fac, w0, dw, fl)
                    if fv is not None:
                        val += fv * ca_tmpl[j]
                        wt += ca_tmpl[j]
            if wt > 0.5:
                raw_sec_flux.append(val / wt)

        return {
            "n_spec": len(spectra),
            "n_quad": len(quad),
            "prim_depth": prim_depth,
            "q090_depth": d90,
            "q090_sig": s90,
            "q090_snr": snr90,
            "q090_per_line": pl90,
            "q090_pos_snr": snrp,
            "q090_neg_snr": snrn,
            "q090_f2_f1": d90 / prim_depth,
            "ul_3sig_f2_f1": 3.0 * s90 / prim_depth,
            "best_abs_snr": best_abs[0],
            "best_abs_q": best_abs[1],
            "raw_sec_flux_q090": statistics.median(raw_sec_flux),
        }

    return {
        "linear_balanced": analyze_mode(spectra_lin, balanced=True),
        "median_continuum": analyze_mode(spectra_med, balanced=False),
        "omitted_transits": omitted_checks,
    }


# ---------------------------------------------------------------------------
# 3. Empirical Dereddened Colors & GALEX FUV WD Cooling Limit (TIC 100518083)
# ---------------------------------------------------------------------------
def run_photometry_wd_audit(cat: dict) -> dict:
    phot = cat["photometry"]
    ebv = phot["ebv_sandf"]
    A_G = 2.66 * ebv
    A_BP = 3.29 * ebv
    A_RP = 1.99 * ebv
    A_J = 0.88 * ebv
    A_Ks = 0.36 * ebv
    A_W1 = 0.19 * ebv
    A_FUV = 7.90 * ebv

    bp_rp_0 = (phot["gaia_BP"] - phot["gaia_RP"]) - (A_BP - A_RP)
    g_ks_0 = (phot["gaia_G"] - phot["twomass_Ks"]) - (A_G - A_Ks)
    g_w1_0 = (phot["gaia_G"] - phot["allwise_W1"]) - (A_G - A_W1)
    j_ks_0 = (phot["twomass_J"] - phot["twomass_Ks"]) - (A_J - A_Ks)

    # GALEX FUV blackbody cooling constraint for 1.18 Msun WD (R_WD = 0.0056 Rsun, d = 340 pc)
    h_p = 6.62607015e-27
    c_cgs = 2.99792458e10
    k_B = 1.380649e-16
    R_cm = 0.0056 * 6.957e10
    d_cm = 340.0 * 3.08567758e18
    nu = c_cgs / 1538.6e-8

    wd_fuv = {}
    for T in (12000, 14000, 15000, 16000, 18000, 20000):
        B_nu = (2.0 * h_p * (nu ** 3) / (c_cgs ** 2)) / (math.exp(h_p * nu / (k_B * T)) - 1.0)
        F_nu = math.pi * B_nu * ((R_cm / d_cm) ** 2)
        wd_fuv[T] = -2.5 * math.log10(F_nu) - 48.60 + A_FUV

    return {
        "ebv_sandf": ebv,
        "A_FUV": A_FUV,
        "bp_rp_0": bp_rp_0,
        "g_ks_0": g_ks_0,
        "g_w1_0": g_w1_0,
        "j_ks_0": j_ks_0,
        "galex_fuv_obs": phot["galex"]["FUVmag"],
        "galex_fuv_err": phot["galex"]["e_FUVmag"],
        "galex_nuv_obs": phot["galex"]["NUVmag"],
        "galex_fafl": phot["galex"]["Fafl"],
        "galex_nafl": phot["galex"]["Nafl"],
        "wd_fuv_by_teff": wd_fuv,
    }


def main() -> int:
    catalog = json.loads((HERE / "catalog_phot_tess.json").read_text())

    # ---- Target 1: TIC 435074133 ----
    c1 = catalog["2015106850361339648"]
    a1 = run_astrometry_audit(c1, HERE / "astrom_435074133.csv", M1_val=1.73, M1_err=0.08, run_null_trials=False)
    r1 = run_rvs_audit(c1, HERE / "rvs_435074133.json")

    print("=== TIC 435074133 (Gaia DR4 2015106850361339648) — REFUTED LUMINOUS SB2 ===")
    rl1 = r1["linear_balanced"]
    rm1 = r1["median_continuum"]
    print(f"  Gaia DR4 flags: rv_n_obs_secondary={c1['nss_two_body_orbit']['rv_n_obs_secondary']}, "
          f"fraction_double_lined={c1['all_source_rvs']['fraction_double_lined']:.4f}, "
          f"all_source_rvs vbroad_std={c1['all_source_rvs']['vbroad_std_dev']:.1f} km/s (n={c1['all_source_rvs']['vbroad_nb_transits']}), "
          f"epoch_rvs_single vbroad=[{c1['all_source_rvs']['epoch_vbroad_min']}, {c1['all_source_rvs']['epoch_vbroad_max']}] km/s "
          f"(std={c1['all_source_rvs']['epoch_vbroad_std']:.1f}, n={c1['all_source_rvs']['epoch_vbroad_n']})")
    print(f"  RVS linear-cont balanced (N={rl1['n_spec']}, quad={rl1['n_quad']}): "
          f"q=0.90 SNR={rl1['q090_snr']:+.2f}s (depth={rl1['q090_depth']:+.4f}, "
          f"per-line={[round(x, 4) for x in rl1['q090_per_line']]}, "
          f"+quad={rl1['q090_pos_snr']:+.2f}s, -quad={rl1['q090_neg_snr']:+.2f}s, f2/f1={rl1['q090_f2_f1']*100:.1f}%)")
    print(f"  RVS median-cont benchmark: q=0.90 SNR={rm1['q090_snr']:+.2f}s (depth={rm1['q090_depth']:+.4f}, f2/f1={rm1['q090_f2_f1']*100:.1f}%)")
    print(f"  All {len(r1['omitted_transits'])} Gaia-omitted transits (Ca II 854.4 nm prim / ridge[-30,+30] / sec):")
    for om in r1["omitted_transits"]:
        print(f"    tid={om['tid']} drv1={om['drv1']:+.1f} km/s -> prim={om['f_prim_854']:.2f}, ridge={om['f_mid_854']:.2f}, sec={om['f_sec_854']:.2f}")
    print(f"  Astrometry (n={a1['n_tr']}): F_9v5={a1['F_9v5']:.2f} (p={a1['p_9v5']:.3f}), "
          f"F_sa={a1['F_sa']:.2f} (astro_scanangle_sig35={c1['spurious_signal']['astro_scanangle_sig35']:.2f})")
    print(f"  Coupled beta_G on [0, 0.50]: corr >= {a1['coupled']['corr']['beta_95_lo']:.2f} (dchi2=3.84 & 4.0: >= {a1['coupled']['corr']['beta_95_lo_d4']:.2f}, dchi2_dark={a1['coupled']['corr']['dchi2_dark_b0']:.1f}), "
          f"raw >= {a1['coupled']['raw']['beta_95_lo']:.2f} (dchi2=3.84) / >= {a1['coupled']['raw']['beta_95_lo_d4']:.2f} (dchi2=4.0, dchi2_dark={a1['coupled']['raw']['dchi2_dark_b0']:.1f})")
    t1_a2 = [t["a2_ppt"] for t in c1["tess_sectors"]]
    t1_a42 = [t["a4_over_a2"] for t in c1["tess_sectors"]]
    print(f"  TESS 7 sectors: A2=[{min(t1_a2):.2f}, {max(t1_a2):.2f}] ppt, a4/a2=[{min(t1_a42):.3f} -> {max(t1_a42):.3f}]")

    # ---- Target 2: TIC 100518083 ----
    c2 = catalog["6474877573424271232"]
    a2 = run_astrometry_audit(c2, HERE / "astrom_100518083.csv", M1_val=1.10, M1_err=0.08, run_null_trials=True)
    r2 = run_rvs_audit(c2, HERE / "rvs_100518083.json")
    p2 = run_photometry_wd_audit(c2)

    print("\n=== TIC 100518083 (Gaia DR4 6474877573424271232) — CONFIRMED DARK ULTRA-MASSIVE WD ===")
    print(f"  5p benchmark (n={a2['n_tr']}): plx={a2['plx_rec']:.4f} vs cat {a2['plx_cat']:.4f} mas (|diff|={abs(a2['plx_rec']-a2['plx_cat']):.4f} mas)")
    print(f"  Astrometry orbit: F_9v5={a2['F_9v5']:.2f} (p={a2['p_9v5']:.2e}, {a2['sig_9v5']:.2f}s), "
          f"null_2000={a2['n_beat_2000']}/2000 (max_rand={a2['max_F_rand']:.2f}), "
          f"|Delta_omega|={a2['delta_omega_deg']:.1f} deg ({a2['delta_omega_cal_deg']:.1f} deg at s_jit={a2['s_jit_mas']:.4f} mas), "
          f"LOTO dchi2=[{a2['loto_dchi2_min']:.1f}, {a2['loto_dchi2_max']:.1f}]")
    print(f"  Joint scan-angle F_13v9sa={a2['F_13v9sa']:.2f} (p={a2['p_13v9sa']:.2e}, {a2['sig_13v9sa']:.2f}s)")
    cc2, cr2 = a2["coupled"]["corr"], a2["coupled"]["raw"]
    print(f"  Coupled beta_G on [0, 0.50]: corr={cc2['beta_best']:.3f} (95% [{cc2['beta_95_lo']:.2f}, {cc2['beta_95_hi']:.2f}], dchi2_twin={cc2['dchi2_twin_b50']:.1f}), "
          f"raw 95% [{cr2['beta_95_lo']:.2f}, {cr2['beta_95_hi']:.2f}]")
    bd_c = cc2["bayes_dark"]
    bd_r = cr2["bayes_dark"]
    bf_c = cc2["bayes_free_beta"]
    print(f"  Coupled Bayes 3D (dark, plx_corr): i={bd_c['inc_med']:.1f} [{bd_c['inc_68'][0]:.1f}, {bd_c['inc_68'][1]:.1f}] deg, "
          f"M2={bd_c['m2_med']:.2f} [{bd_c['m2_68'][0]:.2f}, {bd_c['m2_68'][1]:.2f}] Msun "
          f"(95% [{bd_c['m2_95'][0]:.2f}, {bd_c['m2_95'][1]:.2f}], P>1.38={bd_c['p_gt_138_pct']:.1f}%)")
    print(f"  Coupled Bayes 3D (dark, plx_raw ): M2={bd_r['m2_med']:.2f} [{bd_r['m2_68'][0]:.2f}, {bd_r['m2_68'][1]:.2f}] Msun (P>1.38={bd_r['p_gt_138_pct']:.1f}%)")
    print(f"  Coupled Bayes 3D (free beta_G   ): i={bf_c['inc_med']:.1f} deg, M2={bf_c['m2_med']:.2f} [{bf_c['m2_68'][0]:.2f}, {bf_c['m2_68'][1]:.2f}] Msun (P>1.38={bf_c['p_gt_138_pct']:.1f}%)")
    rl2 = r2["linear_balanced"]
    rm2 = r2["median_continuum"]
    print(f"  RVS (N={rl2['n_spec']}, quad={rl2['n_quad']}): best ABS={rl2['best_abs_snr']:+.2f}s, "
          f"3-sigma UL={rl2['ul_3sig_f2_f1']*100:.1f}% lin / {rm2['ul_3sig_f2_f1']*100:.1f}% med | "
          f"q=0.90 ripple: {rl2['q090_snr']:+.2f}s lin / {rm2['q090_snr']:+.2f}s med "
          f"(raw median flux={rl2['raw_sec_flux_q090']:.3f} lin / {rm2['raw_sec_flux_q090']:.3f} med < 1.0, zero emission)")
    print(f"  Dereddened colors (E(B-V)={p2['ebv_sandf']:.4f}): (BP-RP)_0={p2['bp_rp_0']:.3f}, "
          f"(G-Ks)_0={p2['g_ks_0']:.3f}, (G-W1)_0={p2['g_w1_0']:.3f}, (J-Ks)_0={p2['j_ks_0']:.3f}")
    print(f"  GALEX GR6/7 FUV={p2['galex_fuv_obs']:.2f}+/-{p2['galex_fuv_err']:.2f} (NUV={p2['galex_nuv_obs']:.2f}, Fafl={p2['galex_fafl']}, Nafl={p2['galex_nafl']}): "
          f"WD pred FUV(15kK)={p2['wd_fuv_by_teff'][15000]:.2f}, FUV(16kK)={p2['wd_fuv_by_teff'][16000]:.2f}, FUV(18kK)={p2['wd_fuv_by_teff'][18000]:.2f}")

    # ---- Strict verification assertions ----
    assert rl1["q090_snr"] > 5.0 and rm1["q090_snr"] > 6.0
    assert all(x > 0.02 for x in rl1["q090_per_line"])
    assert rl1["q090_pos_snr"] > 4.5 and rl1["q090_neg_snr"] > 3.0
    assert len(r1["omitted_transits"]) == 3
    assert all(om["f_mid_854"] > max(om["f_prim_854"], om["f_sec_854"]) for om in r1["omitted_transits"])
    assert a1["F_9v5"] < 0.5 and a1["F_sa"] > 15.0 and a1["coupled"]["corr"]["beta_95_lo"] >= 0.09

    assert abs(a2["plx_rec"] - a2["plx_cat"]) < 0.005
    assert a2["F_9v5"] > 16.0 and a2["sig_9v5"] > 5.5
    assert a2["n_beat_2000"] == 0 and a2["delta_omega_deg"] < 2.0 and a2["delta_omega_cal_deg"] < 2.0
    assert a2["F_13v9sa"] > 10.0 and a2["p_13v9sa"] < 1e-5
    assert cc2["beta_best"] == 0.0 and cc2["beta_95_hi"] <= 0.12 and cc2["dchi2_twin_b50"] > 16.0
    assert 1.15 <= bd_c["m2_med"] <= 1.21 and bd_c["p_gt_138_pct"] < 3.5
    assert rl2["ul_3sig_f2_f1"] <= 0.055 and rm2["ul_3sig_f2_f1"] <= 0.045
    assert rl2["raw_sec_flux_q090"] < 1.0 and rm2["raw_sec_flux_q090"] < 1.0
    assert p2["wd_fuv_by_teff"][15000] > 21.5 and p2["wd_fuv_by_teff"][18000] < 20.7

    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
