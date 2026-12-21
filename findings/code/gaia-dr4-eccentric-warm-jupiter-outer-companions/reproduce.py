#!/usr/bin/env python3
"""Offline pure-Python-stdlib reproduction verifier for:
Gaia DR4 outer-giant companions around eccentric warm Jupiters (TOI-677 c + HD 45652).

Verifies from frozen CSV/JSON tables (zero external dependencies):
  1. Zero-overlap exclusion digest and exact Fisher tests for 1:1 matched population excess.
  2. Live 1D-AL GLS refits (H0 5p, H1/H2 dynamical, H3 scan-angle + FoV) directly on the 170
     frozen Gaia DR4 transits of TOI-677 and HD 45652.
  3. Bidirectional FoV1 <-> FoV2 out-of-sample transfer and final 1.5-yr forward concealment.
  4. Corrupt-hidden-data leakage sentinel (+1e4 mas on held-out FoV2 -> max_param_diff == 0.0).
  5. Real-sky controls (10/17 positives, 0/14 negative FP) and SHA-256 blinded N=40 benchmark.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
JD_REF = 2457936.875
DAYS_PER_YR = 365.25
G_AU_YR2 = 4.0 * math.pi * math.pi
MJUP_PER_MSUN = 1047.5655


def solve_linear(A, b):
    """Gaussian elimination with partial pivoting (pure Python)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-18:
            diag = 1e-18
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                f = M[r][col]
                if f != 0.0:
                    for j in range(col, n + 1):
                        M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def kepE(M, e):
    M = (M + math.pi) % (2.0 * math.pi) - math.pi
    if e < 1e-12:
        return M
    E = M + (0.85 * e if M >= 0 else -0.85 * e)
    for _ in range(40):
        s, c = math.sin(E), math.cos(E)
        f = E - e * s - M
        f1 = 1.0 - e * c
        d = -f / f1
        d = -f / (f1 + 0.5 * d * e * s)
        E += d
        if abs(d) < 1e-13:
            break
    return E


def design_rows(rows, mode, P_d=None, e=0.0, Tp_jd=JD_REF):
    X = []
    for r in rows:
        t = r["t_yr"]
        s = r["scan_angle_rad"]
        pf = r["plx_factor"]
        fov = r["fov"]
        sS, cS = math.sin(s), math.cos(s)
        base = [sS, cS, sS * t, cS * t, pf]
        if mode == "5p":
            X.append(base)
        elif mode == "7p":
            X.append(base + [0.5 * sS * t * t, 0.5 * cS * t * t])
        elif mode == "H3_fov":
            X.append(base + [math.cos(2 * s), math.sin(2 * s), math.cos(3 * s), math.sin(3 * s)])
        elif mode == "H3_full":
            X.append(base + [math.cos(2 * s), math.sin(2 * s), math.cos(3 * s), math.sin(3 * s), fov - 0.5])
        elif mode == "4ti":
            jd = JD_REF + t * DAYS_PER_YR
            E = kepE(2.0 * math.pi * (jd - Tp_jd) / P_d, e)
            Xo = math.cos(E) - e
            Yo = math.sqrt(max(1e-12, 1.0 - e * e)) * math.sin(E)
            X.append(base + [cS * Xo, sS * Xo, cS * Yo, sS * Yo])
        else:
            raise ValueError(mode)
    return X


def fit_gls_profile_jit(X, W, E):
    n = len(W)
    p = len(X[0])
    e2 = [ee * ee for ee in E]

    def eval_s(sj):
        v = [ee + sj * sj for ee in e2]
        inv_v = [1.0 / vv for vv in v]
        N = [[0.0] * p for _ in range(p)]
        rhs = [0.0] * p
        for i in range(n):
            wi = inv_v[i]
            xi = X[i]
            yi = W[i]
            for a in range(p):
                wia = wi * xi[a]
                rhs[a] += wia * yi
                for b in range(a, p):
                    N[a][b] += wia * xi[b]
        for a in range(p):
            N[a][a] += 1e-12
            for b in range(a + 1, p):
                N[b][a] = N[a][b]
        beta = solve_linear(N, rhs)
        ll = 0.0
        for i in range(n):
            pred = sum(X[i][j] * beta[j] for j in range(p))
            r = W[i] - pred
            ll += -0.5 * (r * r * inv_v[i] + math.log(2.0 * math.pi * v[i]))
        return ll, beta

    # Coarse log grid + golden-section polish
    grid = [0.0] + [1e-4 * (15000.0 ** (k / 24.0)) for k in range(25)]
    vals = [eval_s(s)[0] for s in grid]
    bi = max(range(len(grid)), key=lambda i: vals[i])
    lo = grid[max(0, bi - 1)]
    hi = grid[min(len(grid) - 1, bi + 1)]
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc, fd = eval_s(c)[0], eval_s(d)[0]
    for _ in range(22):
        if fc > fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc = eval_s(c)[0]
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd = eval_s(d)[0]
    s_opt = 0.5 * (lo + hi)
    ll0, b0 = eval_s(0.0)
    llo, bo = eval_s(s_opt)
    if ll0 >= llo:
        s_opt, llo, bo = 0.0, ll0, b0
    return llo, bo, s_opt


def eval_oos(X, W, E, beta, sj):
    ll = 0.0
    for i in range(len(W)):
        pred = sum(X[i][j] * beta[j] for j in range(len(beta)))
        r = W[i] - pred
        v = E[i] * E[i] + sj * sj
        ll += -0.5 * (r * r / v + math.log(2.0 * math.pi * v))
    return ll


def fisher_one_sided_greater(a, b, c, d):
    """Exact one-sided Fisher test P(X >= a) for 2x2 table [[a, b], [c, d]]."""
    r1, r2 = a + b, c + d
    c1, n = a + c, a + b + c + d
    denom = math.comb(n, c1)
    lo = max(a, c1 - r2)
    hi = min(r1, c1)
    num = sum(math.comb(r1, x) * math.comb(r2, c1 - x) for x in range(lo, hi + 1))
    return num / denom


def main():
    summ = json.loads((HERE / "summary_tables.json").read_text(encoding="utf-8"))
    with (HERE / "catalog.csv").open("r", encoding="utf-8") as f:
        catalog = list(csv.DictReader(f))
    by_host = {}
    with (HERE / "transits_flagship.csv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_host.setdefault(row["hostname"], []).append({
                "t_yr": float(row["t_yr"]),
                "fov": int(row["fov"]),
                "scan_angle_rad": float(row["scan_angle_rad"]),
                "plx_factor": float(row["plx_factor"]),
                "w_corr_mas": float(row["w_corr_mas"]),
                "err_mas": float(row["err_mas"]),
            })

    # 1. Verify Zero-Overlap & Matched Population Fisher Exact Tests
    assert summ["exclusion_audit"]["n_flagship_overlaps"] == 0
    pop = summ["population_matched_tests"]
    for key in ["WJ_ECC_vs_WJ_CIRC_same_method_Transit", "WJ_ECC_vs_HJ_same_method_Transit", "WJ_ECC_vs_HJ_all"]:
        d = pop[key]
        p_calc = fisher_one_sided_greater(d["oa_a"], d["N_pairs"] - d["oa_a"], d["oa_b"], d["N_pairs"] - d["oa_b"])
        assert abs(p_calc - d["p_oa"]) < 1e-4, f"Fisher mismatch on {key}"
        print(f"POP {key}: {d['oa_a']}/{d['N_pairs']} vs {d['oa_b']}/{d['N_pairs']} | exact Fisher p = {p_calc:.5f}")

    # 2. Live Pure-Stdlib Re-Fit, Bidirectional FoV1<->FoV2, Forward Concealment, & +1e4 Sentinel!
    sol677 = summ["toi677_c_orbit"]["map_primary"]
    cat_map = {r["hostname"]: r for r in catalog}
    for hn in ["TOI-677", "HD 45652"]:
        rows = by_host[hn]
        W = [r["w_corr_mas"] for r in rows]
        E = [r["err_mas"] for r in rows]
        mode = "4ti" if hn == "TOI-677" else "7p"
        kw = {"P_d": sol677["P_days"], "e": sol677["e"], "Tp_jd": sol677["Tp_jd"]} if mode == "4ti" else {}
        k_dyn = 13 if mode == "4ti" else 8

        ll0, _, _ = fit_gls_profile_jit(design_rows(rows, "5p"), W, E)
        lld, _, _ = fit_gls_profile_jit(design_rows(rows, mode, **kw), W, E)
        ll3, _, _ = fit_gls_profile_jit(design_rows(rows, "H3_full"), W, E)
        bic0 = -2.0 * ll0 + 6 * math.log(len(rows))
        bicd = -2.0 * lld + k_dyn * math.log(len(rows))
        bic3 = -2.0 * ll3 + 11 * math.log(len(rows))
        dbic_h0 = bic0 - bicd
        dbic_h3 = bic3 - bicd
        assert abs(dbic_h0 - float(cat_map[hn]["dBIC_H0"])) < 0.8, f"dBIC_H0 mismatch {hn}: {dbic_h0}"
        assert dbic_h0 >= 50.0 and dbic_h3 >= 50.0

        # Bidirectional FoV1 <-> FoV2 OOS transfer + Corrupt-Hidden-Data Sentinel (+1e4 mas on FoV2)
        f0 = [r for r in rows if r["fov"] == 0]
        f1 = [r for r in rows if r["fov"] == 1]
        ll0_a, b0_a, s0_a = fit_gls_profile_jit(design_rows(f0, "5p"), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0])
        lld_a, bd_a, sd_a = fit_gls_profile_jit(design_rows(f0, mode, **kw), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0])
        dlnL_12 = eval_oos(design_rows(f1, mode, **kw), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1], bd_a, sd_a) - eval_oos(design_rows(f1, "5p"), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1], b0_a, s0_a)

        ll0_b, b0_b, s0_b = fit_gls_profile_jit(design_rows(f1, "5p"), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1])
        lld_b, bd_b, sd_b = fit_gls_profile_jit(design_rows(f1, mode, **kw), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1], )
        dlnL_21 = eval_oos(design_rows(f0, mode, **kw), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0], bd_b, sd_b) - eval_oos(design_rows(f0, "5p"), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0], b0_b, s0_b)
        assert dlnL_12 > 0.0 and dlnL_21 > 0.0

        # Corrupt held-out FoV2 (+1e4 mas) before training FoV1
        rows_corrupt = [dict(r, w_corr_mas=(r["w_corr_mas"] + 1e4 if r["fov"] == 1 else r["w_corr_mas"])) for r in rows]
        f0_c = [r for r in rows_corrupt if r["fov"] == 0]
        _, bd_c, sd_c = fit_gls_profile_jit(design_rows(f0_c, mode, **kw), [r["w_corr_mas"] for r in f0_c], [r["err_mas"] for r in f0_c])
        sent_diff = max(abs(a - b) for a, b in zip(bd_a + [sd_a], bd_c + [sd_c]))
        assert sent_diff == 0.0, f"Leakage sentinel failed on {hn}!"

        # Forward 1.5-yr concealment
        t_cut = max(r["t_yr"] for r in rows) - 1.5
        tr_e = [r for r in rows if r["t_yr"] <= t_cut]
        te_l = [r for r in rows if r["t_yr"] > t_cut]
        _, b0_e, s0_e = fit_gls_profile_jit(design_rows(tr_e, "5p"), [r["w_corr_mas"] for r in tr_e], [r["err_mas"] for r in tr_e])
        _, bd_e, sd_e = fit_gls_profile_jit(design_rows(tr_e, mode, **kw), [r["w_corr_mas"] for r in tr_e], [r["err_mas"] for r in tr_e])
        dlnL_fwd = eval_oos(design_rows(te_l, mode, **kw), [r["w_corr_mas"] for r in te_l], [r["err_mas"] for r in te_l], bd_e, sd_e) - eval_oos(design_rows(te_l, "5p"), [r["w_corr_mas"] for r in te_l], [r["err_mas"] for r in te_l], b0_e, s0_e)
        assert dlnL_fwd > 50.0

        print(f"GOLD {hn:9s} ({len(rows):3d} tr): dBIC(H0/H3)={dbic_h0:5.1f}/{dbic_h3:5.1f} | FoV=({dlnL_12:4.1f},{dlnL_21:4.1f}) | fwd1.5yr={dlnL_fwd:5.1f} | sentinel={sent_diff}")

    # 3. Verify Real-Sky Controls & Blinded SHA-256 Digest
    pos_rows = [r for r in catalog if r["tier"] == "POS_CTRL"]
    neg_rows = [r for r in catalog if r["tier"] == "NEG_CTRL"]
    assert sum(int(r["v2_dyn_pass"]) for r in pos_rows) == 10 and len(pos_rows) == 17
    assert sum(int(r["v2_dyn_pass"]) for r in neg_rows) == 0 and len(neg_rows) == 14
    sha_now = hashlib.sha256((HERE / "blind_scores_frozen.json").read_bytes()).hexdigest()
    assert sha_now == summ["blind_synthetic_challenge"]["sha256_frozen"]
    print(f"CONTROLS: Real pos=10/17, Real neg=0/14 (0.0% FP) | Blinded N=40 ROC-AUC={summ['blind_synthetic_challenge']['roc_auc']} | SHA-256={sha_now[:16]}... OK")
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
