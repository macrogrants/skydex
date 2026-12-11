#!/usr/bin/env python3
"""Verify the 3D astrometry + RV confirmation of LP 768-113 b (Gaia-ASOI-03073).

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 -I findings/code/lp-768-113-b/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys
import time

CODE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parents[2]
FINDING_MD = REPO_ROOT / "findings" / "lp-768-113-b.md"


def solve_linear(a_in: list[list[float]], b_in: list[float]) -> list[float]:
    """Solve A x = b via Gaussian elimination with partial pivoting."""
    n = len(b_in)
    a = [row[:] + [b_in[i]] for i, row in enumerate(a_in)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[piv] = a[piv], a[col]
        diag = a[col][col]
        if abs(diag) < 1e-18:
            raise ValueError("Singular normal matrix")
        inv_d = 1.0 / diag
        for j in range(col, n + 1):
            a[col][j] *= inv_d
        for r in range(n):
            if r == col:
                continue
            f = a[r][col]
            if f != 0.0:
                for j in range(col, n + 1):
                    a[r][j] -= f * a[col][j]
    return [a[i][n] for i in range(n)]


def solve_kepler(m_rad: float, ecc: float) -> float:
    if ecc == 0.0:
        return m_rad
    m_wrap = (m_rad + math.pi) % (2.0 * math.pi) - math.pi
    e_anom = m_wrap + ecc * math.sin(m_wrap) + 0.5 * ecc * ecc * math.sin(2.0 * m_wrap)
    for _ in range(20):
        de = (e_anom - ecc * math.sin(e_anom) - m_wrap) / (1.0 - ecc * math.cos(e_anom))
        e_anom -= de
        if abs(de) < 1e-13:
            break
    return e_anom


def thiele_innes(a0_mas: float, inc_rad: float, om_rad: float, om_node_rad: float) -> tuple[float, float, float, float]:
    ci = math.cos(inc_rad)
    cw, sw = math.cos(om_rad), math.sin(om_rad)
    c_o, s_o = math.cos(om_node_rad), math.sin(om_node_rad)
    a_ti = a0_mas * (cw * c_o - sw * s_o * ci)
    b_ti = a0_mas * (cw * s_o + sw * c_o * ci)
    f_ti = a0_mas * (-sw * c_o - cw * s_o * ci)
    g_ti = a0_mas * (-sw * s_o + cw * c_o * ci)
    return a_ti, b_ti, f_ti, g_ti


def ast_orbit_al(
    t_rel: list[float],
    sin_psi: list[float],
    cos_psi: list[float],
    period_d: float,
    t0_rel: float,
    ecc: float,
    a0_mas: float,
    inc_rad: float,
    om_rad: float,
    om_node_rad: float,
) -> list[float]:
    a_ti, b_ti, f_ti, g_ti = thiele_innes(a0_mas, inc_rad, om_rad, om_node_rad)
    two_pi_over_p = 2.0 * math.pi / period_d
    root_1me2 = math.sqrt(max(1e-12, 1.0 - ecc * ecc))
    out: list[float] = []
    for tk, sp, cp in zip(t_rel, sin_psi, cos_psi):
        e_an = solve_kepler(two_pi_over_p * (tk - t0_rel), ecc)
        x = math.cos(e_an) - ecc
        y = root_1me2 * math.sin(e_an)
        dn = a_ti * x + f_ti * y
        de = b_ti * x + g_ti * y
        out.append(de * sp + dn * cp)
    return out


def rv_model_ms(
    bjd: list[float],
    period_d: float,
    t0_bjd: float,
    ecc: float,
    k_ms: float,
    om_rad: float,
) -> list[float]:
    two_pi_over_p = 2.0 * math.pi / period_d
    if ecc == 0.0:
        return [k_ms * math.cos(two_pi_over_p * (t - t0_bjd) + om_rad) for t in bjd]
    s1 = math.sqrt(1.0 + ecc)
    s2 = math.sqrt(1.0 - ecc)
    e_cos_w = ecc * math.cos(om_rad)
    out: list[float] = []
    for t in bjd:
        e_an = solve_kepler(two_pi_over_p * (t - t0_bjd), ecc)
        nu = 2.0 * math.atan2(s1 * math.sin(0.5 * e_an), s2 * math.cos(0.5 * e_an))
        out.append(k_ms * (math.cos(nu + om_rad) + e_cos_w))
    return out


def profile_linear_logl(
    cols: list[list[float]],
    y: list[float],
    e: list[float],
    sig: float,
) -> tuple[float, float, list[float], list[float]]:
    """Analytically profile linear parameters given jitter sig (columns-first design matrix)."""
    m = len(cols)
    n = len(y)
    s2 = sig * sig
    w = [1.0 / (ek * ek + s2) for ek in e]
    xtx = [[0.0] * m for _ in range(m)]
    xty = [0.0] * m
    for i in range(m):
        ci = cols[i]
        xty[i] = sum(ci[k] * w[k] * y[k] for k in range(n))
        for j in range(i, m):
            cj = cols[j]
            val = sum(ci[k] * w[k] * cj[k] for k in range(n))
            xtx[i][j] = val
            xtx[j][i] = val
    beta = solve_linear(xtx, xty)
    res: list[float] = []
    chi2 = 0.0
    log_det = 0.0
    two_pi = 2.0 * math.pi
    for k in range(n):
        pred = sum(beta[i] * cols[i][k] for i in range(m))
        rk = y[k] - pred
        res.append(rk)
        vk = e[k] * e[k] + s2
        chi2 += (rk * rk) / vk
        log_det += math.log(two_pi * vk)
    logl = -0.5 * (log_det + chi2)
    return logl, chi2, beta, res


def maximize_1d_golden(fn, lo: float, hi: float, iters: int = 55) -> tuple[float, float]:
    """Golden-section maximization on [lo, hi]."""
    gr = 0.5 * (math.sqrt(5.0) - 1.0)
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc = fn(c)
    fd = fn(d)
    for _ in range(iters):
        if fc > fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc = fn(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd = fn(d)
    x_best = 0.5 * (lo + hi)
    return x_best, fn(x_best)


def fit_linear_mle(cols: list[list[float]], y: list[float], e: list[float], lo: float, hi: float) -> tuple[float, float]:
    lsig, ll = maximize_1d_golden(lambda ls: profile_linear_logl(cols, y, e, math.exp(ls))[0], lo, hi)
    return ll, math.exp(lsig)


def nelder_mead_min(fn, x0: list[float], step: list[float], max_iter: int = 1200, tol: float = 1e-6) -> tuple[list[float], float]:
    """Pure-Python Nelder-Mead simplex minimizer."""
    n = len(x0)
    simplex = [x0[:]]
    for i in range(n):
        pt = x0[:]
        pt[i] += step[i]
        simplex.append(pt)
    fvals = [fn(p) for p in simplex]

    for _ in range(max_iter):
        order = sorted(range(n + 1), key=lambda idx: fvals[idx])
        simplex = [simplex[i] for i in order]
        fvals = [fvals[i] for i in order]
        if fvals[-1] - fvals[0] < tol:
            break
        centroid = [sum(simplex[i][d] for i in range(n)) / n for d in range(n)]
        xr = [centroid[d] + (centroid[d] - simplex[-1][d]) for d in range(n)]
        fr = fn(xr)
        if fvals[0] <= fr < fvals[-2]:
            simplex[-1], fvals[-1] = xr, fr
            continue
        if fr < fvals[0]:
            xe = [centroid[d] + 2.0 * (xr[d] - centroid[d]) for d in range(n)]
            fe = fn(xe)
            if fe < fr:
                simplex[-1], fvals[-1] = xe, fe
            else:
                simplex[-1], fvals[-1] = xr, fr
            continue
        xc = [centroid[d] + 0.5 * (simplex[-1][d] - centroid[d]) for d in range(n)]
        fc = fn(xc)
        if fc < fvals[-1]:
            simplex[-1], fvals[-1] = xc, fc
            continue
        for i in range(1, n + 1):
            simplex[i] = [simplex[0][d] + 0.5 * (simplex[i][d] - simplex[0][d]) for d in range(n)]
            fvals[i] = fn(simplex[i])
    return simplex[0], fvals[0]


def m2_and_a_from_a0(a0_mas: float, period_d: float, plx_mas: float, m1: float, g_au: float, mjup_msun: float) -> tuple[float, float]:
    a0_au = a0_mas / plx_mas
    rhs = a0_au * ((4.0 * math.pi * math.pi) / (g_au * period_d * period_d)) ** (1.0 / 3.0)
    m2 = rhs * (m1 ** (2.0 / 3.0))
    for _ in range(15):
        m2 = rhs * ((m1 + m2) ** (2.0 / 3.0))
    a_au = (g_au * (m1 + m2) * period_d * period_d / (4.0 * math.pi * math.pi)) ** (1.0 / 3.0)
    return m2 / mjup_msun, a_au


def student_t_two_sided_p(t_stat: float, df: int) -> float:
    x = abs(t_stat)
    c = math.exp(math.lgamma(0.5 * (df + 1)) - math.lgamma(0.5 * df)) / math.sqrt(df * math.pi)
    n = 3000
    h = (0.5 * math.pi) / n
    total = 0.0
    for i in range(n):
        th = (i + 0.5) * h
        tan_th = math.tan(th)
        u = x + tan_th
        total += c * ((1.0 + (u * u) / df) ** (-0.5 * (df + 1))) * (1.0 + tan_th * tan_th)
    return min(1.0, 2.0 * total * h)


def pearson_r_p(xs: list[float], ys: list[float]) -> tuple[float, float]:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    r = sxy / math.sqrt(sxx * syy)
    t_stat = r * math.sqrt((n - 2) / max(1e-15, 1.0 - r * r))
    return r, student_t_two_sided_p(t_stat, n - 2)


def ranks(vals: list[float]) -> list[float]:
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[order[k]] = avg_r
        i = j + 1
    return out


def spearman_rho_p(xs: list[float], ys: list[float]) -> tuple[float, float]:
    return pearson_r_p(ranks(xs), ranks(ys))


def extract_frontmatter_series(md_path: pathlib.Path) -> list[list[list[float]]]:
    txt = md_path.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    series_blocks = re.split(r"\n\s*-\s+label:", fm)[1:]
    parsed: list[list[list[float]]] = []
    for blk in series_blocks:
        pts: list[list[float]] = []
        for m in re.finditer(r"\n\s*-\s*\[([^\]]+)\]", blk):
            pts.append([float(x.strip()) for x in m.group(1).split(",")])
        if pts:
            parsed.append(pts)
    return parsed


def main() -> int:
    t_start = time.monotonic()
    summary = json.loads((CODE_DIR / "summary.json").read_text(encoding="utf-8"))
    const = summary["constants"]
    gaia_epoch_bjd = const["gaia_epoch_bjd"]
    g_au = const["g_au_msun_day"]
    au_m = const["au_m"]
    day_s = const["day_s"]
    mjup_msun = const["mjup_msun"]
    rsun_au = const["rsun_au"]

    tgt = summary["target"]
    plx_mas = tgt["parallax_mas"]
    m1_cif = tgt["M1_cifuentes2025_msun"]
    r_star = tgt["R_star_rsun"]

    # 1. Load bundled Gaia DR4 transit astrometry (N = 60) and CARMENES DR1 RVs (N = 28)
    ast_rows = list(csv.DictReader((CODE_DIR / "gaia_transit_astrometry.csv").open(newline="", encoding="utf-8")))
    rv_all = list(csv.DictReader((CODE_DIR / "carmenes_rvs.csv").open(newline="", encoding="utf-8")))
    mod_rows = list(csv.DictReader((CODE_DIR / "model_rv_curve.csv").open(newline="", encoding="utf-8")))
    assert len(ast_rows) == 60, f"Expected 60 Gaia transits, got {len(ast_rows)}"
    assert len(rv_all) == 28, f"Expected 28 CARMENES epochs, got {len(rv_all)}"
    assert len(mod_rows) == 101

    rv24 = [r for r in rv_all if r["in_a_rv"] == "true"]
    rv27 = [r for r in rv_all if r["flare_excluded"] != "true"]
    flares = [r for r in rv_all if r["flare_excluded"] == "true"]
    assert len(rv24) == 24 and len(rv27) == 27 and len(flares) == 1
    assert int(flares[0]["row_idx"]) == 17 and float(flares[0]["halpha"]) > 3.6 and float(flares[0]["rv_ms"]) < -45.0

    t_rel = [float(r["t_rel_j2017p5_d"]) for r in ast_rows]
    t_yr = [float(r["t_yr_j2017p5"]) for r in ast_rows]
    psi = [float(r["psi_rad"]) for r in ast_rows]
    sin_p = [math.sin(p) for p in psi]
    cos_p = [math.cos(p) for p in psi]
    plx_f = [float(r["plx_f"]) for r in ast_rows]
    y_ast = [float(r["y_al_mas"]) for r in ast_rows]
    e_ast = [float(r["e_al_mas"]) for r in ast_rows]

    t_rv = [float(r["bjd"]) for r in rv24]
    y_rv = [float(r["a_rv_ms"]) for r in rv24]
    e_rv = [float(r["err_a_rv_ms"]) for r in rv24]
    bis24 = [float(r["ccf_bis"]) for r in rv24]
    bis_mean = sum(bis24) / len(bis24)
    bis_c = [b - bis_mean for b in bis24]
    ones_rv = [1.0] * len(rv24)

    # 2. Gaia-only 60-transit model comparison (5p, 7p, 9p, scan9p, yr9p -> 10p circ)
    x5 = [sin_p, cos_p, plx_f, [t * s for t, s in zip(t_yr, sin_p)], [t * c for t, c in zip(t_yr, cos_p)]]
    x7 = x5 + [[0.5 * t * t * s for t, s in zip(t_yr, sin_p)], [0.5 * t * t * c for t, c in zip(t_yr, cos_p)]]
    x9 = x7 + [
        [(t ** 3 / 6.0) * s for t, s in zip(t_yr, sin_p)],
        [(t ** 3 / 6.0) * c for t, c in zip(t_yr, cos_p)],
    ]
    x_scan9 = x5 + [
        [math.cos(2.0 * p) for p in psi],
        [math.sin(2.0 * p) for p in psi],
        [math.cos(4.0 * p) for p in psi],
        [math.sin(4.0 * p) for p in psi],
    ]
    x_yr9 = x5 + [
        [math.cos(2.0 * math.pi * t) for t in t_yr],
        [math.sin(2.0 * math.pi * t) for t in t_yr],
        [math.cos(4.0 * math.pi * t) for t in t_yr],
        [math.sin(4.0 * math.pi * t) for t in t_yr],
    ]

    ll_5p, sig_5p = fit_linear_mle(x5, y_ast, e_ast, -6.0, -0.5)
    ll_7p, _ = fit_linear_mle(x7, y_ast, e_ast, -6.0, -0.5)
    ll_9p, _ = fit_linear_mle(x9, y_ast, e_ast, -6.0, -0.5)
    ll_scan9, _ = fit_linear_mle(x_scan9, y_ast, e_ast, -6.0, -0.5)
    ll_yr9, _ = fit_linear_mle(x_yr9, y_ast, e_ast, -6.0, -0.5)

    go = summary["gaia_only_model_comparison"]
    orb_go = ast_orbit_al(
        t_rel, sin_p, cos_p,
        go["gaia_only_10p_P_d"], go["gaia_only_10p_T0_rel"], 0.0,
        go["gaia_only_10p_a0_mas"], math.radians(go["gaia_only_10p_i_deg"]),
        0.0, math.radians(go["gaia_only_10p_Om_deg"]),
    )
    ll_10p, _, _, _ = profile_linear_logl(x5, [y - o for y, o in zip(y_ast, orb_go)], e_ast, go["sig_10p_mas"])
    ln_n60 = math.log(60.0)
    dbic_5_10 = 2.0 * (ll_10p - ll_5p) - 5.0 * ln_n60
    dbic_7_10 = 2.0 * (ll_10p - ll_7p) - 3.0 * ln_n60
    dbic_9_10 = 2.0 * (ll_10p - ll_9p) - 1.0 * ln_n60
    dbic_sc_10 = 2.0 * (ll_10p - ll_scan9) - 1.0 * ln_n60
    dbic_yr_10 = 2.0 * (ll_10p - ll_yr9) - 1.0 * ln_n60
    assert abs(dbic_5_10 - go["dBIC_5p_to_10p"]) < 0.02
    assert abs(dbic_7_10 - go["dBIC_7p_to_10p"]) < 0.02
    assert abs(dbic_9_10 - go["dBIC_9p_to_10p"]) < 0.02
    assert abs(dbic_sc_10 - go["dBIC_scan9p_to_10p"]) < 0.02
    assert abs(dbic_yr_10 - go["dBIC_yr9p_to_10p"]) < 0.02

    # 3. Null RV MLEs & Joint 3D Circular / Eccentric / BIS-Decorrelated likelihoods & dBIC (N = 60 + 24)
    ll_rv0, sig_rv0 = fit_linear_mle([ones_rv], y_rv, e_rv, -2.0, 3.5)
    ll_rv0_bis, _ = fit_linear_mle([ones_rv, bis_c], y_rv, e_rv, -2.0, 3.5)
    assert abs(sig_5p - summary["null_ast_sig_mas"]) < 1e-4
    assert abs(sig_rv0 - summary["null_rv_sig_ms"]) < 1e-3

    def eval_joint_dict(d: dict, circular: bool, use_bis: bool = False) -> tuple[float, float, float, float, float, float, list[float]]:
        p_d = d["P"]
        t0_r = d["T0_rel"]
        e_orb = 0.0 if circular else d["e"]
        om_r = 0.0 if circular else math.radians(d["om_deg"])
        a0_m = d["a0_mas"]
        inc_r = math.radians(d["i_deg"])
        om_n = math.radians(d["Om_deg"])
        sa, sr = d["sig_ast_mas"], d["sig_rv_ms"]

        orb_a = ast_orbit_al(t_rel, sin_p, cos_p, p_d, t0_r, e_orb, a0_m, inc_r, om_r, om_n)
        ll_a, chi2_a, _, _ = profile_linear_logl(x5, [y - o for y, o in zip(y_ast, orb_a)], e_ast, sa)
        k_ms = (2.0 * math.pi * (a0_m / plx_mas) * au_m * math.sin(inc_r)) / (p_d * day_s * math.sqrt(1.0 - e_orb * e_orb))
        orb_r = rv_model_ms(t_rv, p_d, gaia_epoch_bjd + t0_r, e_orb, k_ms, om_r)
        cols_r = [ones_rv, bis_c] if use_bis else [ones_rv]
        ll_r, chi2_r, _, res_r = profile_linear_logl(cols_r, [y - o for y, o in zip(y_rv, orb_r)], e_rv, sr)
        m2_mj, a_au = m2_and_a_from_a0(a0_m, p_d, plx_mas, m1_cif, g_au, mjup_msun)
        assert abs(ll_a - d["ll_ast"]) < 1e-4
        assert abs(ll_r - d["ll_rv"]) < 1e-4
        assert abs(chi2_a - d["chi2_ast"]) < 1e-3
        assert abs(chi2_r - d["chi2_rv"]) < 1e-3
        assert abs(k_ms - d["K_ms"]) < 1e-4
        assert abs(m2_mj - d["M2_mj"]) < 1e-4
        assert abs(a_au - d["a_au"]) < 1e-4
        ll_null = ll_5p + (ll_rv0_bis if use_bis else ll_rv0)
        two_dlogl = 2.0 * ((ll_a + ll_r) - ll_null)
        dk = 5.0 if circular else 7.0
        dbic = two_dlogl - dk * math.log(84.0)
        assert abs(two_dlogl - d["two_dlogL_tot"]) < 0.02
        assert abs(dbic - d["dBIC_tot"]) < 0.02
        return ll_a + ll_r, two_dlogl, dbic, chi2_a, chi2_r, k_ms, res_r

    jc = summary["joint_circular"]
    je = summary["joint_eccentric"]
    jb_c = summary["joint_bis_decorrelated"]["circular"]
    jb_e = summary["joint_bis_decorrelated"]["eccentric"]

    ll_jc, tdl_jc, dbic_jc, _, _, k_jc, res_rv_c = eval_joint_dict(jc, circular=True, use_bis=False)
    ll_je, tdl_je, dbic_je, _, _, k_je, res_rv_e = eval_joint_dict(je, circular=False, use_bis=False)
    _, _, dbic_jbc, _, _, _, _ = eval_joint_dict(jb_c, circular=True, use_bis=True)
    _, _, dbic_jbe, _, _, _, _ = eval_joint_dict(jb_e, circular=False, use_bis=True)

    # Thiele-Innes round-trip check on circular primary
    a_ti, b_ti, f_ti, g_ti = thiele_innes(jc["a0_mas"], math.radians(jc["i_deg"]), 0.0, math.radians(jc["Om_deg"]))
    u_ti = 0.5 * (a_ti * a_ti + b_ti * b_ti + f_ti * f_ti + g_ti * g_ti)
    v_ti = a_ti * g_ti - b_ti * f_ti
    a0_rt = math.sqrt(u_ti + math.sqrt(max(0.0, u_ti * u_ti - v_ti * v_ti)))
    assert abs(a0_rt - jc["a0_mas"]) < 1e-8

    # 4. Strict Omega_best + 180 deg node-breaking via genuine pure-Python Nelder-Mead re-optimization!
    def refit_opposite_node(d: dict, circular: bool) -> tuple[float, float]:
        fix_om_node = math.radians(d["Om_deg"]) + math.pi

        def neg_ll_circ(z: list[float]) -> float:
            p_d, t0_r, a0_m, ci, lsa, lsr = z
            if p_d < 200.0 or p_d > 5000.0 or a0_m <= 0.005 or a0_m > 2.0 or abs(ci) > 0.9995 or lsa < -9.0 or lsa > 0.0 or lsr < -5.0 or lsr > 4.0:
                return 1e12
            inc_r = math.acos(ci)
            orb_a = ast_orbit_al(t_rel, sin_p, cos_p, p_d, t0_r, 0.0, a0_m, inc_r, 0.0, fix_om_node)
            la, _, _, _ = profile_linear_logl(x5, [y - o for y, o in zip(y_ast, orb_a)], e_ast, math.exp(lsa))
            k_m = (2.0 * math.pi * (a0_m / plx_mas) * au_m * math.sin(inc_r)) / (p_d * day_s)
            orb_r = rv_model_ms(t_rv, p_d, gaia_epoch_bjd + t0_r, 0.0, k_m, 0.0)
            lr, _, _, _ = profile_linear_logl([ones_rv], [y - o for y, o in zip(y_rv, orb_r)], e_rv, math.exp(lsr))
            return -(la + lr)

        def neg_ll_ecc(z: list[float]) -> float:
            p_d, t0_r, sc, ss, a0_m, ci, lsa, lsr = z
            e_o = sc * sc + ss * ss
            if e_o >= 0.88 or p_d < 200.0 or p_d > 5000.0 or a0_m <= 0.005 or a0_m > 2.0 or abs(ci) > 0.9995 or lsa < -9.0 or lsa > 0.0 or lsr < -5.0 or lsr > 4.0:
                return 1e12
            om_r = math.atan2(ss, sc)
            inc_r = math.acos(ci)
            orb_a = ast_orbit_al(t_rel, sin_p, cos_p, p_d, t0_r, e_o, a0_m, inc_r, om_r, fix_om_node)
            la, _, _, _ = profile_linear_logl(x5, [y - o for y, o in zip(y_ast, orb_a)], e_ast, math.exp(lsa))
            k_m = (2.0 * math.pi * (a0_m / plx_mas) * au_m * math.sin(inc_r)) / (p_d * day_s * math.sqrt(1.0 - e_o * e_o))
            orb_r = rv_model_ms(t_rv, p_d, gaia_epoch_bjd + t0_r, e_o, k_m, om_r)
            lr, _, _, _ = profile_linear_logl([ones_rv], [y - o for y, o in zip(y_rv, orb_r)], e_rv, math.exp(lsr))
            return -(la + lr)

        if circular:
            z = [d["P"], d["T0_rel"] + 0.5 * d["P"], d["a0_mas"], math.cos(math.radians(d["i_deg"])), math.log(d["sig_ast_mas"]), math.log(d["sig_rv_ms"])]
            st = [40.0, 40.0, 0.015, 0.08, 0.25, 0.25]
            for scale in (1.0, 0.5, 0.15):
                z, f_opp = nelder_mead_min(neg_ll_circ, z, [scale * s for s in st], max_iter=1400, tol=1e-8)
        else:
            om_opp = math.radians(d["om_deg"]) + math.pi
            se = math.sqrt(d["e"])
            z = [d["P"], d["T0_rel"], se * math.cos(om_opp), se * math.sin(om_opp), d["a0_mas"], math.cos(math.radians(d["i_deg"])), math.log(d["sig_ast_mas"]), math.log(d["sig_rv_ms"])]
            st = [40.0, 40.0, 0.08, 0.08, 0.015, 0.08, 0.25, 0.25]
            for scale in (1.0, 0.5, 0.2, 0.05):
                z, f_opp = nelder_mead_min(neg_ll_ecc, z, [scale * s for s in st], max_iter=1600, tol=1e-8)
        two_dlogl_node = 2.0 * (d["ll_tot"] - (-f_opp))
        return two_dlogl_node, math.sqrt(max(0.0, two_dlogl_node))

    node_c_2dl, node_c_sig = refit_opposite_node(jc, circular=True)
    node_e_2dl, node_e_sig = refit_opposite_node(je, circular=False)
    assert abs(node_c_2dl - jc["node_breaking_2dlogL"]) < 0.01, f"Circ node {node_c_2dl:.3f} vs {jc['node_breaking_2dlogL']:.3f}"
    assert abs(node_e_2dl - je["node_breaking_2dlogL"]) < 0.50, f"Ecc node {node_e_2dl:.3f} vs {je['node_breaking_2dlogL']:.3f}"

    # 5. Physical angular-radius activity bound, TESS impact parameter, & companion K_1 exclusions
    pb = summary["physical_activity_and_mass_bounds"]
    theta_star_mas = (r_star * rsun_au / (1000.0 / plx_mas)) * 1000.0
    a0_in_rstar = jc["a0_mas"] / theta_star_mas
    b_impact = (jc["a_au"] * abs(math.cos(math.radians(jc["i_deg"])))) / (r_star * rsun_au)
    assert abs(theta_star_mas - pb["theta_star_mas"]) < 1e-6
    assert abs(a0_in_rstar - pb["a0_in_stellar_radii"]) < 1e-4
    assert abs(b_impact - pb["tess_transit_impact_parameter_rstar"]) < 0.2

    sin_i_c = math.sin(math.radians(jc["i_deg"]))
    p_sec_c = jc["P"] * day_s
    k_exclusions: dict[str, float] = {}
    for cname, entry in pb["rv_companion_exclusion_table"].items():
        m2_s = entry["m2_msun"]
        a_rel_m = ((g_au * (m1_cif + m2_s) * jc["P"] ** 2 / (4.0 * math.pi * math.pi)) ** (1.0 / 3.0)) * au_m
        k_pred_m = (2.0 * math.pi * a_rel_m * (m2_s / (m1_cif + m2_s)) * sin_i_c) / p_sec_c
        assert abs(k_pred_m - entry["K_pred_ms"]) < 0.2
        k_exclusions[cname] = k_pred_m

    # 6. Activity forensics (Pearson & Spearman on BIS, FWHM, contrast, dLW, Halpha)
    af = summary["activity_forensics"]
    for col in ["ccf_bis", "ccf_fwhm", "ccf_contrast", "dlw", "halpha"]:
        vals = [float(r[col]) for r in rv24]
        r_raw, p_raw = pearson_r_p(vals, y_rv)
        r_rc, p_rc = pearson_r_p(vals, res_rv_c)
        rho_rc, prho_rc = spearman_rho_p(vals, res_rv_c)
        r_re, p_re = pearson_r_p(vals, res_rv_e)
        assert abs(r_raw - af[col]["raw_r"]) < 1e-4 and abs(p_raw - af[col]["raw_p"]) < 2e-3
        assert abs(r_rc - af[col]["resid_circ_r"]) < 1e-4 and abs(p_rc - af[col]["resid_circ_p"]) < 2e-3
        assert abs(rho_rc - af[col]["resid_circ_spearman_rho"]) < 1e-4 and abs(prho_rc - af[col]["resid_circ_spearman_p"]) < 2e-3
        assert abs(r_re - af[col]["resid_r"]) < 1e-4 and abs(p_re - af[col]["resid_p"]) < 2e-3
    r_bis_c, p_bis_c = pearson_r_p(bis24, res_rv_c)
    rho_bis_c, prho_bis_c = spearman_rho_p(bis24, res_rv_c)

    # 7. Exact frontmatter viewer_data.plot parity with bundled CSVs (4 series)
    md_series = extract_frontmatter_series(FINDING_MD)
    assert len(md_series) == 4, f"Expected 4 plot series in frontmatter, found {len(md_series)}"
    exp_raw = [[float(r["orbital_phase_circ"]), float(r["a_rv_rel_ms"]), float(r["a_rv_eff_err_ms"])] for r in rv24]
    exp_bis = [[float(r["orbital_phase_circ"]), float(r["a_rv_bis_corr_ms"]), float(r["a_rv_bis_eff_err_ms"])] for r in rv24]
    exp_mod = [[float(r["orbital_phase"]), float(r["circ_model_rv_ms"])] for r in mod_rows]
    exp_opp = [[float(r["orbital_phase"]), float(r["opp_node_circ_rv_ms"])] for r in mod_rows]
    for label, got, exp in [
        ("Raw a_rv", md_series[0], exp_raw),
        ("BIS a_rv", md_series[1], exp_bis),
        ("Circ model", md_series[2], exp_mod),
        ("Opp node", md_series[3], exp_opp),
    ]:
        assert len(got) == len(exp), f"{label} count mismatch: MD {len(got)} != CSV {len(exp)}"
        for idx, (mp, cp) in enumerate(zip(got, exp)):
            assert len(mp) == len(cp) and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp)), f"{label} mismatch at {idx}"

    dt_s = time.monotonic() - t_start
    print(f"OK: Primary transit-level N=60+24 Circular: P={jc['P']:.1f} d, M2={jc['M2_mj']:.3f} M_J, K={k_jc:.2f} m/s, 2dlogL=+{tdl_jc:.2f}, dBIC=+{dbic_jc:.2f} (BIS dBIC=+{dbic_jbc:.2f})")
    print(f"OK: Primary transit-level N=60+24 Eccentric: P={je['P']:.1f} d, e={je['e']:.3f}, M2={je['M2_mj']:.3f} M_J, K={k_je:.2f} m/s, 2dlogL=+{tdl_je:.2f}, dBIC=+{dbic_je:.2f} (BIS dBIC=+{dbic_jbe:.2f})")
    print(f"OK: Strict Omega+180 node breaking (re-optimized): Circ 2dlogL=+{node_c_2dl:.2f} ({node_c_sig:.2f} sigma) | Ecc 2dlogL=+{node_e_2dl:.2f} ({node_e_sig:.2f} sigma)")
    print(f"OK: Gaia-only 60-transit dBIC: 5p->10p=+{dbic_5_10:.2f}, 7p->10p=+{dbic_7_10:.2f}, 9p->10p=+{dbic_9_10:.2f}, scan9->10p=+{dbic_sc_10:.2f}, yr9->10p=+{dbic_yr_10:.2f}")
    print(f"OK: Physical bounds: theta_*={theta_star_mas:.4f} mas, a0={a0_in_rstar:.2f} R_* (>12x spot limit), TESS b={b_impact:.1f} R_*, 13 M_J BD K={k_exclusions['13_Mj_brown_dwarf']:.1f} m/s, 0.55 Msun WD K={k_exclusions['0.55_Msun_white_dwarf']:.1f} m/s")
    print(f"OK: Activity & cleaning: BIS circ resid r={r_bis_c:+.3f} (p={p_bis_c:.3f}), Spearman rho={rho_bis_c:+.3f} (p={prho_bis_c:.3f}); Row 17 flare flagged (N=27 flare-clean RACOON)")
    print(f"OK: All 24 raw, 24 BIS-clean, 101 circular-model, and 101 opposite-node points in findings/lp-768-113-b.md match CSVs exactly (verified in {dt_s:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
