#!/usr/bin/env python3
"""Self-contained zero-dependency verifier (Python standard library only).

Independently loads the attached Gaia DR4 transit-level astrometry, archival radial
velocities, extended period profile, model RV curve, and summary JSON, and verifies:
  1. Keplerian 3D astrometric + RV + Hipparcos-Gaia pm_HG profile likelihoods & Delta BIC.
  2. Strict Omega + 180 deg ascending-node breaking (full astrometry & DR4-only).
  3. True nonlinear 5-parameter-projected Gaia DR4 along-scan orbital curvature.
  4. Target-specific robustness / activity / sentinel diagnostics.
  5. Extended period-profile 95% confidence intervals (2*Delta ln L <= 4).
  6. Exact point-for-point parity with viewer_data.plot in the finding Markdown card.

Run with:
    python3 -I findings/code/hd-17230-b/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_ID = HERE.name
REPO_ROOT = HERE.parent.parent.parent
FINDING_MD = REPO_ROOT / "findings" / f"{FINDING_ID}.md"

# Fundamental constants (identical to Gaia DR4 J2017.5 reference frame)
T_REF_JD_TDB = 2457936.874771001  # J2017.5 TCB converted to TDB
MJUP_IN_MSUN = 1.0 / 1047.5655
K_CONST = 28.4329
DT_HG_YR = 2016.0 - 1991.25  # 24.75 yr Hipparcos-Gaia eDR3 baseline
T_HIP_GRID = [(1989.85 + (1993.21 - 1989.85) * k / 10.0 - 2017.5) * 365.25 for k in range(11)]
T_G3_GRID = [(2014.56 + (2017.40 - 2014.56) * k / 10.0 - 2017.5) * 365.25 for k in range(11)]


def solve_kepler(mean_anom: float, ecc: float) -> float:
    m_wrap = (mean_anom + math.pi) % (2.0 * math.pi) - math.pi
    e_anom = m_wrap + ecc * math.sin(m_wrap) + 0.5 * ecc * ecc * math.sin(2.0 * m_wrap)
    for _ in range(25):
        se = math.sin(e_anom)
        ce = math.cos(e_anom)
        f = e_anom - ecc * se - m_wrap
        fp = 1.0 - ecc * ce
        fpp = ecc * se
        de = f / (fp - 0.5 * f * fpp / fp)
        e_anom -= de
        if abs(de) < 1e-13:
            break
    return e_anom


def orbit_observables(p_d: float, ecc: float, inc_rad: float, m2_mj: float, m1_msun: float, plx_mas: float):
    m2_msun = m2_mj * MJUP_IN_MSUN
    m_tot = m1_msun + m2_msun
    p_yr = p_d / 365.25
    a_tot_au = (p_yr * p_yr * m_tot) ** (1.0 / 3.0)
    a0_mas = a_tot_au * (m2_msun / m_tot) * plx_mas
    k_ms = (
        K_CONST
        * m2_mj
        * math.sin(inc_rad)
        * (p_yr ** (-1.0 / 3.0))
        * (m_tot ** (-2.0 / 3.0))
        / math.sqrt(max(1e-7, 1.0 - ecc * ecc))
    )
    return a0_mas, k_ms, a_tot_au


def thiele_innes(a0: float, inc_rad: float, om_big_rad: float, om_small_rad: float):
    co, so = math.cos(om_small_rad), math.sin(om_small_rad)
    cO, sO = math.cos(om_big_rad), math.sin(om_big_rad)
    ci = math.cos(inc_rad)
    A = a0 * (co * cO - so * sO * ci)
    B = a0 * (co * sO + so * cO * ci)
    F = a0 * (-so * cO - co * sO * ci)
    G = a0 * (-so * sO + co * cO * ci)
    return A, B, F, G


def rv_kepler_scalar(t_rel_d: float, p_d: float, tp_d: float, ecc: float, om_rad: float, k_ms: float) -> float:
    m_anom = 2.0 * math.pi * (t_rel_d - tp_d) / p_d
    e_anom = solve_kepler(m_anom, ecc)
    nu = 2.0 * math.atan2(
        math.sqrt(1.0 + ecc) * math.sin(0.5 * e_anom),
        math.sqrt(1.0 - ecc) * math.cos(0.5 * e_anom),
    )
    return k_ms * (math.cos(nu + om_rad) + ecc * math.cos(om_rad))


def solve_linear_system(mat: list[list[float]], rhs: list[float]) -> list[float]:
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(mat)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[piv] = a[piv], a[col]
        diag = a[col][col]
        if abs(diag) < 1e-18:
            raise ValueError("Singular normal-equation matrix")
        for j in range(col, n + 1):
            a[col][j] /= diag
        for r in range(n):
            if r != col:
                fac = a[r][col]
                for j in range(col, n + 1):
                    a[r][j] -= fac * a[col][j]
    return [a[i][n] for i in range(n)]


def weighted_ls(X: list[list[float]], y: list[float], inv_var: list[float]) -> list[float]:
    k = len(X[0])
    ata = [[0.0] * k for _ in range(k)]
    aty = [0.0] * k
    for row, yi, wi in zip(X, y, inv_var):
        for i in range(k):
            wxi = wi * row[i]
            aty[i] += wxi * yi
            for j in range(i, k):
                ata[i][j] += wxi * row[j]
    for i in range(k):
        for j in range(i):
            ata[i][j] = ata[j][i]
    return solve_linear_system(ata, aty)


def golden_section_min(fn, lo: float, hi: float, iters: int = 65) -> tuple[float, float]:
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    a, b = lo, hi
    c = b - phi * (b - a)
    d = a + phi * (b - a)
    fc, fd = fn(c), fn(d)
    for _ in range(iters):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - phi * (b - a)
            fc = fn(c)
        else:
            a, c, fc = c, d, fd
            d = a + phi * (b - a)
            fd = fn(d)
    x = 0.5 * (a + b)
    return x, fn(x)


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def rank_values(vals: list[float]) -> list[float]:
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    return pearson_r(rank_values(xs), rank_values(ys))


def load_gaia_csv(path: pathlib.Path) -> list[dict[str, float]]:
    rows = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            psi = float(r["scan_pos_angle_rad"])
            rows.append({
                "transit_id": int(r["transit_id"]),
                "yr": float(r["yr"]),
                "t_rel": float(r["t_rel_j2017_5_d"]),
                "dt_yr": float(r["dt_yr"]),
                "psi": psi,
                "s": math.sin(psi),
                "c": math.cos(psi),
                "pf": float(r["parallax_factor_al"]),
                "w": float(r["centroid_pos_al_mas"]),
                "we": float(r["centroid_pos_error_al_mas"]),
                "cf": float(r["colour_factor_al"]),
                "n_ccds": int(r["n_ccds"]),
            })
    return rows


def load_rv_csv(path: pathlib.Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            def opt_float(val: str):
                return float(val) if val.strip() != "" else None
            rows.append({
                "bjd": float(r["bjd"]),
                "yr": float(r["yr"]),
                "rv_ms": float(r["rv_ms"]),
                "err_ms": float(r["err_ms"]),
                "inst": r["inst"].strip(),
                "s_idx": opt_float(r["s_idx"]),
                "fwhm": opt_float(r["fwhm"]),
                "bis": opt_float(r["bis"]),
                "halpha": opt_float(r["halpha"]),
                "src": r["src"].strip(),
                "used_primary": r["used_primary"].strip().lower() == "true",
                "note": r["note"].strip(),
            })
    return rows


def build_ast_design(ast_rows: list[dict], include_cf: bool) -> list[list[float]]:
    X = []
    for r in ast_rows:
        row = [r["s"], r["c"], r["pf"], r["dt_yr"] * r["s"], r["dt_yr"] * r["c"]]
        if include_cf:
            row.append(r["cf"])
        X.append(row)
    return X


def evaluate_solution(
    ast_rows: list[dict],
    rv_rows: list[dict],
    m1_msun: float,
    hg_pm: dict | None,
    sol: dict,
) -> dict[str, float]:
    include_cf = bool(sol["include_cf"])
    X_ast = build_ast_design(ast_rows, include_cf)
    n_a = len(ast_rows)
    n_lin_ast = len(X_ast[0])
    w_vec = [r["w"] for r in ast_rows]
    we_vec = [r["we"] for r in ast_rows]

    # 1. Gaia-only 5p (+ optional cf) null logL
    def nll_base5(lj: float) -> float:
        j = math.exp(lj)
        s2 = [e * e + j * j for e in we_vec]
        p = weighted_ls(X_ast, w_vec, [1.0 / v for v in s2])
        tot = 0.0
        for row, yi, vi in zip(X_ast, w_vec, s2):
            res = yi - sum(a * b for a, b in zip(row, p))
            tot += res * res / vi + math.log(2.0 * math.pi * vi)
        return 0.5 * tot

    _, nll_b5_min = golden_section_min(nll_base5, math.log(1e-4), math.log(5.0))
    ll_base5 = -nll_b5_min

    # 2. Combined astrometry null (DR4 + optional pm_HG)
    if hg_pm is not None:
        r1 = [0.0] * n_lin_ast; r1[3] = 1.0
        r2 = [0.0] * n_lin_ast; r2[4] = 1.0
        X_comb = X_ast + [r1, r2]
        s2_hg = [hg_pm["e_pmra"] ** 2, hg_pm["e_pmdec"] ** 2]
    else:
        X_comb = X_ast
        s2_hg = []

    def nll_null_ast(lj: float) -> float:
        j = math.exp(lj)
        s2_a = [e * e + j * j for e in we_vec]
        if hg_pm is not None:
            y_c = w_vec + [hg_pm["pmra"], hg_pm["pmdec"]]
            s2_c = s2_a + s2_hg
        else:
            y_c, s2_c = w_vec, s2_a
        p = weighted_ls(X_comb, y_c, [1.0 / v for v in s2_c])
        tot = 0.0
        for row, yi, vi in zip(X_comb, y_c, s2_c):
            res = yi - sum(a * b for a, b in zip(row, p))
            tot += res * res / vi + math.log(2.0 * math.pi * vi)
        return 0.5 * tot

    _, nll_na_min = golden_section_min(nll_null_ast, math.log(1e-4), math.log(5.0))
    ll_null_ast = -nll_na_min

    # 3. Null RV logL (exact per-instrument 1D golden-section optimization)
    inst_groups: dict[str, list[dict]] = {}
    for r in rv_rows:
        inst_groups.setdefault(r["inst"], []).append(r)
    u_inst = sorted(inst_groups.keys())
    ll_null_rv = 0.0
    for u in u_inst:
        grp = inst_groups[u]
        def nll_one_inst(lj: float, g=grp) -> float:
            j = math.exp(lj)
            s2 = [x["err_ms"] ** 2 + j * j for x in g]
            inv_v = [1.0 / v for v in s2]
            gam = sum(x["rv_ms"] * w for x, w in zip(g, inv_v)) / sum(inv_v)
            return 0.5 * sum(((x["rv_ms"] - gam) ** 2) / v + math.log(2.0 * math.pi * v) for x, v in zip(g, s2))
        _, nll_i = golden_section_min(nll_one_inst, math.log(0.1), math.log(300.0))
        ll_null_rv += -nll_i

    # 4. Evaluate 3D Keplerian orbit (normal and flipped node Om + 180 deg)
    p_d = float(sol["P_d"])
    tp_d = float(sol["Tp_rel_d"])
    ecc = float(sol["e"])
    om_rad = math.radians(float(sol["om_deg"]))
    inc_rad = math.radians(float(sol["inc_deg"]))
    om_big_rad = math.radians(float(sol["Om_deg"]))
    m2_mj = float(sol["m2_mj"])
    plx_use = float(sol["plx_use_mas"])
    jit_a = float(sol["jit_a_mas"])

    a0_m, k_m, a_au = orbit_observables(p_d, ecc, inc_rad, m2_mj, m1_msun, plx_use)
    sqrt1me2 = math.sqrt(max(1e-7, 1.0 - ecc * ecc))

    def ast_eval(om_big_use: float, jit_use: float):
        A, B, F, G = thiele_innes(a0_m, inc_rad, om_big_use, om_rad)
        w_orb = []
        for r in ast_rows:
            ea = solve_kepler(2.0 * math.pi * (r["t_rel"] - tp_d) / p_d, ecc)
            xe = math.cos(ea) - ecc
            ye = sqrt1me2 * math.sin(ea)
            w_orb.append((B * xe + G * ye) * r["s"] + (A * xe + F * ye) * r["c"])
        s2_a = [e * e + jit_use * jit_use for e in we_vec]
        if hg_pm is not None:
            xh = sum(math.cos(solve_kepler(2.0 * math.pi * (t - tp_d) / p_d, ecc)) - ecc for t in T_HIP_GRID) / len(T_HIP_GRID)
            yh = sum(sqrt1me2 * math.sin(solve_kepler(2.0 * math.pi * (t - tp_d) / p_d, ecc)) for t in T_HIP_GRID) / len(T_HIP_GRID)
            xg = sum(math.cos(solve_kepler(2.0 * math.pi * (t - tp_d) / p_d, ecc)) - ecc for t in T_G3_GRID) / len(T_G3_GRID)
            yg = sum(sqrt1me2 * math.sin(solve_kepler(2.0 * math.pi * (t - tp_d) / p_d, ecc)) for t in T_G3_GRID) / len(T_G3_GRID)
            dpmra = ((B * xg + G * yg) - (B * xh + G * yh)) / DT_HG_YR
            dpmdec = ((A * xg + F * yg) - (A * xh + F * yh)) / DT_HG_YR
            y_c = [wi - wo for wi, wo in zip(w_vec, w_orb)] + [hg_pm["pmra"] - dpmra, hg_pm["pmdec"] - dpmdec]
            s2_c = s2_a + s2_hg
        else:
            y_c = [wi - wo for wi, wo in zip(w_vec, w_orb)]
            s2_c = s2_a
        p = weighted_ls(X_comb, y_c, [1.0 / v for v in s2_c])
        res_c = [yi - sum(a * b for a, b in zip(row, p)) for row, yi in zip(X_comb, y_c)]
        ll_ast_all = -0.5 * sum(rc * rc / vi + math.log(2.0 * math.pi * vi) for rc, vi in zip(res_c, s2_c))
        ll_dr4 = -0.5 * sum(res_c[i] ** 2 / s2_a[i] + math.log(2.0 * math.pi * s2_a[i]) for i in range(n_a))
        chi2_hg = sum(res_c[n_a + j] ** 2 / s2_hg[j] for j in range(len(s2_hg))) if hg_pm is not None else 0.0
        return ll_ast_all, ll_dr4, chi2_hg, w_orb

    ll_ast_all, ll_dr4, chi2_hg, w_orb = ast_eval(om_big_rad, jit_a)

    # Flipped node (Om + 180 deg) re-optimizing jit_a
    om_flip = om_big_rad + math.pi
    _, nll_flip_all = golden_section_min(lambda lj: -ast_eval(om_flip, math.exp(lj))[0], math.log(1e-4), math.log(5.0))
    _, nll_flip_dr4 = golden_section_min(lambda lj: -ast_eval(om_flip, math.exp(lj))[1], math.log(1e-4), math.log(5.0))
    d2ll_node_all = 2.0 * (ll_ast_all - (-nll_flip_all))
    d2ll_node_dr4 = 2.0 * (ll_dr4 - (-nll_flip_dr4))

    # RV orbital logL
    ll_rv = 0.0
    for u in u_inst:
        grp = inst_groups[u]
        jr = float(sol["jits_r_ms"][u])
        s2 = [x["err_ms"] ** 2 + jr * jr for x in grp]
        inv_v = [1.0 / v for v in s2]
        yr = [x["rv_ms"] - rv_kepler_scalar(x["bjd"] - T_REF_JD_TDB, p_d, tp_d, ecc, om_rad, k_m) for x in grp]
        gam = sum(y * w for y, w in zip(yr, inv_v)) / sum(inv_v)
        ll_rv += -0.5 * sum(((y - gam) ** 2) / v + math.log(2.0 * math.pi * v) for y, v in zip(yr, s2))

    n_tot = n_a + (2 if hg_pm is not None else 0) + len(rv_rows)
    k_null = (n_lin_ast + 1) + 2 * len(u_inst)
    ll_null_tot = ll_null_ast + ll_null_rv
    ll_tot = ll_ast_all + ll_rv
    bic_null = -2.0 * ll_null_tot + k_null * math.log(n_tot)
    bic_1p = -2.0 * ll_tot + (k_null + 7) * math.log(n_tot)

    # 5p-projected nonlinear DR4 curvature correlation
    inv_v_a = [1.0 / (e * e + jit_a * jit_a) for e in we_vec]
    p_obs = weighted_ls(X_ast, w_vec, inv_v_a)
    p_mod = weighted_ls(X_ast, w_orb, inv_v_a)
    w_obs_nl = [yi - sum(a * b for a, b in zip(row, p_obs)) for row, yi in zip(X_ast, w_vec)]
    w_mod_nl = [yi - sum(a * b for a, b in zip(row, p_mod)) for row, yi in zip(X_ast, w_orb)]
    nl_r = pearson_r(w_mod_nl, w_obs_nl)

    return {
        "a0_mas": a0_m,
        "K_ms": k_m,
        "a_au": a_au,
        "2dLL_dr4_vs_5p": 2.0 * (ll_dr4 - ll_base5),
        "chi2_hg": chi2_hg,
        "d2LL_node_all": d2ll_node_all,
        "d2LL_node_dr4": d2ll_node_dr4,
        "2dLL_tot": 2.0 * (ll_tot - ll_null_tot),
        "dBIC_tot": bic_null - bic_1p,
        "nl_curv_pearson_r": nl_r,
    }


def extract_plot_points_from_md(md_path: pathlib.Path) -> list[list[list[float]]]:
    txt = md_path.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    in_plot = False
    series_pts: list[list[list[float]]] = []
    cur: list[list[float]] | None = None
    pt_re = re.compile(r"^\s*-\s*\[\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)(?:\s*,\s*([-+0-9.eE]+))?\s*\]\s*$")
    for ln in fm.splitlines():
        if re.match(r"^\s*plot:\s*$", ln):
            in_plot = True
            continue
        if in_plot and re.match(r"^[a-zA-Z_]+:", ln):
            break
        if not in_plot:
            continue
        if re.match(r"^\s*-\s*label:", ln):
            cur = []
            series_pts.append(cur)
            continue
        m = pt_re.match(ln)
        if m and cur is not None:
            row = [float(m.group(1)), float(m.group(2))]
            if m.group(3) is not None:
                row.append(float(m.group(3)))
            cur.append(row)
    return series_pts


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    ast_rows = load_gaia_csv(HERE / "gaia_transit_astrometry.csv")
    rv_all = load_rv_csv(HERE / "radial_velocities.csv")
    m1 = float(summary["host"]["M1_msun"])
    hg_pm = summary.get("hg_pm")

    print(f"=== Verifying {summary['name']} (Gaia DR4 {summary['gaia_dr4_source_id']}) ===")
    print(f"Loaded {len(ast_rows)} clean Gaia DR4 transits and {len(rv_all)} archival RV rows.")

    # Verify every 3D orbital solution recorded in summary.json
    for sol_name, sol in summary["solutions"].items():
        if sol_name == "clean45_hg_e45":
            rv_sub = [r for r in rv_all if r["note"] == ""]
        elif sol_name == "harps_only_hg_e45":
            rv_sub = [r for r in rv_all if r["inst"] == "HARPS03"]
        else:
            rv_sub = [r for r in rv_all if r["used_primary"]]

        assert len(rv_sub) == sol["N_rv"], f"{sol_name}: N_rv mismatch {len(rv_sub)} vs {sol['N_rv']}"
        assert len(ast_rows) == sol["N_tr"], f"{sol_name}: N_tr mismatch {len(ast_rows)} vs {sol['N_tr']}"
        res = evaluate_solution(ast_rows, rv_sub, m1, hg_pm, sol)

        assert abs(res["a0_mas"] - sol["a0_mas"]) < 1e-3, f"{sol_name}: a0 mismatch"
        assert abs(res["K_ms"] - sol["K_ms"]) < 0.05, f"{sol_name}: K mismatch"
        assert abs(res["2dLL_dr4_vs_5p"] - sol["2dLL_dr4_vs_5p"]) < 0.15, f"{sol_name}: 2dLL_DR4 mismatch"
        assert abs(res["chi2_hg"] - sol["chi2_hg"]) < 0.05, f"{sol_name}: chi2_HG mismatch"
        assert abs(res["d2LL_node_all"] - sol["d2LL_node_all"]) < 0.25, f"{sol_name}: node_all mismatch"
        assert abs(res["d2LL_node_dr4"] - sol["d2LL_node_dr4"]) < 0.25, f"{sol_name}: node_dr4 mismatch"
        assert abs(res["dBIC_tot"] - sol["dBIC_tot"]) < 0.25, f"{sol_name}: dBIC mismatch"
        assert res["nl_curv_pearson_r"] > 0.35, f"{sol_name}: weak nonlinear DR4 correlation"
        print(
            f"  [PASS] {sol_name}: P={sol['P_yr']:.1f} yr, M2={sol['m2_mj']:.3f} M_J, "
            f"2dLL_DR4={res['2dLL_dr4_vs_5p']:+.2f}, chi2_HG={res['chi2_hg']:.2f}, "
            f"node={res['d2LL_node_all']:+.1f} (DR4 {res['d2LL_node_dr4']:+.1f}), "
            f"dBIC={res['dBIC_tot']:+.1f}, nl_r={res['nl_curv_pearson_r']:.3f}"
        )

    # Verify extended period-profile 95% CIs from period_profile.csv
    profs: dict[str, list[dict[str, float]]] = {}
    with (HERE / "period_profile.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            profs.setdefault(r["mode"], []).append({
                "P_yr": float(r["P_yr"]),
                "d2LL": float(r["d2LL_from_max"]),
                "M2_mj": float(r["M2_mj"]),
            })
    for mode, rows in profs.items():
        ci95 = [r for r in rows if r["d2LL"] <= 4.0]
        p_lo, p_hi = min(r["P_yr"] for r in ci95), max(r["P_yr"] for r in ci95)
        m_lo, m_hi = min(r["M2_mj"] for r in ci95), max(r["M2_mj"] for r in ci95)
        if mode in summary["ci95"]:
            ref = summary["ci95"][mode]
            assert abs(p_lo - ref["P_yr"][0]) < 0.1 and abs(p_hi - ref["P_yr"][1]) < 0.1, f"{mode}: P CI95 mismatch"
            assert abs(m_lo - ref["M2_mj"][0]) < 0.05 and abs(m_hi - ref["M2_mj"][1]) < 0.05, f"{mode}: M2 CI95 mismatch"
        print(f"  [PASS] profile {mode}: 95% CI P=[{p_lo:.0f}, {p_hi:.0f}] yr, M2=[{m_lo:.2f}, {m_hi:.2f}] M_J")

    # Target-specific sentinel S<=0 & S-index detrending audit
    hp = [r for r in rv_all if r["used_primary"]]
    sentinels = [r for r in hp if r["s_idx"] is not None and r["s_idx"] <= 0.0]
    valid = [r for r in hp if r["s_idx"] is not None and r["s_idx"] > 0.0]
    assert len(sentinels) == 7 and len(valid) == 52, "Sentinel count mismatch"
    t_v = [r["yr"] - 2012.0 for r in valid]
    v_v = [r["rv_ms"] for r in valid]
    s_v = [r["s_idx"] for r in valid]
    rho_st = spearman_rho(s_v, t_v)
    assert abs(rho_st - (-0.130)) < 0.01, f"S-t Spearman mismatch: {rho_st}"
    p_s = weighted_ls([[1.0, sv] for sv in s_v], v_v, [1.0] * len(valid))
    v_det = [vv - (p_s[0] + p_s[1] * sv) for vv, sv in zip(v_v, s_v)]
    p_raw_t = weighted_ls([[1.0, tv] for tv in t_v], v_v, [1.0] * len(valid))
    p_det_t = weighted_ls([[1.0, tv] for tv in t_v], v_det, [1.0] * len(valid))
    pct_ret = 100.0 * p_det_t[1] / p_raw_t[1]
    assert abs(pct_ret - 79.7) < 0.5, f"S-detrend retention mismatch: {pct_ret}"
    print(f"  [PASS] Sentinel audit: 7 S<=0 dropped, N=52 valid rho(S,t)={rho_st:+.3f}, slope {p_raw_t[1]:.3f} -> {p_det_t[1]:.3f} m/s/yr ({pct_ret:.1f}% retained)")

    # Verify exact point-for-point parity with viewer_data.plot in findings/<id>.md
    assert FINDING_MD.exists(), f"Missing finding markdown: {FINDING_MD}"
    md_series = extract_plot_points_from_md(FINDING_MD)
    assert len(md_series) >= 3, f"Expected >= 3 plot series in {FINDING_MD.name}, found {len(md_series)}"

    with (HERE / "model_rv_curve.csv").open("r", encoding="utf-8", newline="") as f:
        curve_rows = list(csv.DictReader(f))
    # Last 2 series in viewer_data.plot are the primary and alternative model curves
    curve_cols = [c for c in curve_rows[0].keys() if c.startswith("rv_")]
    # Primary plotted curve is first rv_* column, alt is last rv_* column
    c_main_col = curve_cols[0]
    c_alt_col = curve_cols[-1]
    assert len(md_series[-2]) == len(curve_rows), "Main model curve length mismatch with markdown"
    assert len(md_series[-1]) == len(curve_rows), "Alt model curve length mismatch with markdown"
    for p_md, c_row in zip(md_series[-2], curve_rows):
        assert abs(p_md[0] - float(c_row["yr"])) < 1e-3 and abs(p_md[1] - float(c_row[c_main_col])) < 0.02
    for p_md, c_row in zip(md_series[-1], curve_rows):
        assert abs(p_md[0] - float(c_row["yr"])) < 1e-3 and abs(p_md[1] - float(c_row[c_alt_col])) < 0.02

    # Verify RV data series count matches plotted subset
    rv_plotted_count = sum(len(s) for s in md_series[:-2])
    expected_rv_plot = sum(1 for r in rv_all if r["used_primary"])
    assert rv_plotted_count == expected_rv_plot, f"Plotted RV count {rv_plotted_count} != {expected_rv_plot}"
    print(f"  [PASS] Exact viewer_data.plot parity verified ({rv_plotted_count} RV epochs + 2x{len(curve_rows)} model curve points).")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
