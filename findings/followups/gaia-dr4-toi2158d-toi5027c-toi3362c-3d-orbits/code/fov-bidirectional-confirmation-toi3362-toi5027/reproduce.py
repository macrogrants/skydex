#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verifier for Skydex follow-up on
gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits (TOI-3362 & TOI-5027)."""
from __future__ import annotations
import csv, math
from pathlib import Path

HERE = Path(__file__).resolve().parent

def solve_linear(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col] if abs(M[col][col]) > 1e-18 else 1e-18
        for j in range(col, n + 1): M[col][j] /= d
        for r in range(n):
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1): M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]

def design_rows(rows, mode):
    X = []
    for r in rows:
        t, s, pf, fov = r["t_yr"], r["scan_angle_rad"], r["plx_factor"], r["fov"]
        sS, cS = math.sin(s), math.cos(s)
        base = [sS, cS, sS * t, cS * t, pf]
        if mode == "5p": X.append(base)
        elif mode == "7p": X.append(base + [0.5 * sS * t * t, 0.5 * cS * t * t])
        elif mode == "H3_full": X.append(base + [math.cos(2*s), math.sin(2*s), math.cos(3*s), math.sin(3*s), fov - 0.5])
    return X

def fit_gls(X, W, E):
    n, p = len(W), len(X[0])
    e2 = [ee*ee for ee in E]
    def eval_s(sj):
        v = [ee + sj*sj for ee in e2]
        inv_v = [1.0/vv for vv in v]
        N = [[0.0]*p for _ in range(p)]; rhs = [0.0]*p
        for i in range(n):
            wi, xi, yi = inv_v[i], X[i], W[i]
            for a in range(p):
                wia = wi * xi[a]; rhs[a] += wia * yi
                for b in range(a, p): N[a][b] += wia * xi[b]
        for a in range(p):
            N[a][a] += 1e-12
            for b in range(a + 1, p): N[b][a] = N[a][b]
        beta = solve_linear(N, rhs)
        ll = sum(-0.5*((W[i] - sum(X[i][j]*beta[j] for j in range(p)))**2 * inv_v[i] + math.log(2.0*math.pi*v[i])) for i in range(n))
        return ll, beta
    grid = [0.0] + [1e-4 * (15000.0 ** (k / 24.0)) for k in range(25)]
    vals = [eval_s(s)[0] for s in grid]
    bi = max(range(len(grid)), key=lambda i: vals[i])
    lo, hi = grid[max(0, bi - 1)], grid[min(len(grid) - 1, bi + 1)]
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = hi - gr*(hi - lo), lo + gr*(hi - lo)
    fc, fd = eval_s(c)[0], eval_s(d)[0]
    for _ in range(22):
        if fc > fd: hi, d, fd = d, c, fc; c = hi - gr*(hi - lo); fc = eval_s(c)[0]
        else: lo, c, fc = c, d, fd; d = lo + gr*(hi - lo); fd = eval_s(d)[0]
    ll0, b0 = eval_s(0.0); llo, bo = eval_s(0.5*(lo + hi))
    return (ll0, b0, 0.0) if ll0 >= llo else (llo, bo, 0.5*(lo + hi))

def eval_oos(X, W, E, beta, sj):
    return sum(-0.5*((W[i] - sum(X[i][j]*beta[j] for j in range(len(beta))))**2 / (E[i]**2 + sj*sj) + math.log(2.0*math.pi*(E[i]**2 + sj*sj))) for i in range(len(W)))

def main():
    by_host = {}
    with (HERE / "transits_toi3362_toi5027.csv").open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_host.setdefault(r["hostname"], []).append({
                "t_yr": float(r["t_yr"]), "fov": int(r["fov"]),
                "scan_angle_rad": float(r["scan_angle_rad"]), "plx_factor": float(r["plx_factor"]),
                "w_corr_mas": float(r["w_corr_mas"]), "err_mas": float(r["err_mas"]),
            })
    for hn in ("TOI-3362", "TOI-5027"):
        rows = by_host[hn]
        W, E = [r["w_corr_mas"] for r in rows], [r["err_mas"] for r in rows]
        ll0, _, _ = fit_gls(design_rows(rows, "5p"), W, E)
        ll7, _, _ = fit_gls(design_rows(rows, "7p"), W, E)
        ll3, _, _ = fit_gls(design_rows(rows, "H3_full"), W, E)
        dbic_h0 = (-2*ll0 + 6*math.log(len(rows))) - (-2*ll7 + 8*math.log(len(rows)))
        dbic_h3 = (-2*ll3 + 11*math.log(len(rows))) - (-2*ll7 + 8*math.log(len(rows)))
        f0, f1 = [r for r in rows if r["fov"] == 0], [r for r in rows if r["fov"] == 1]
        _, b0a, s0a = fit_gls(design_rows(f0, "5p"), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0])
        _, b7a, s7a = fit_gls(design_rows(f0, "7p"), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0])
        d12 = eval_oos(design_rows(f1, "7p"), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1], b7a, s7a) - eval_oos(design_rows(f1, "5p"), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1], b0a, s0a)
        _, b0b, s0b = fit_gls(design_rows(f1, "5p"), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1])
        _, b7b, s7b = fit_gls(design_rows(f1, "7p"), [r["w_corr_mas"] for r in f1], [r["err_mas"] for r in f1])
        d21 = eval_oos(design_rows(f0, "7p"), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0], b7b, s7b) - eval_oos(design_rows(f0, "5p"), [r["w_corr_mas"] for r in f0], [r["err_mas"] for r in f0], b0b, s0b)
        g0, g1 = b7a[5:7], b7b[5:7]
        cos_f = (g0[0]*g1[0] + g0[1]*g1[1]) / (math.hypot(*g0)*math.hypot(*g1))
        t_cut = max(r["t_yr"] for r in rows) - 1.5
        tr_e, te_l = [r for r in rows if r["t_yr"] <= t_cut], [r for r in rows if r["t_yr"] > t_cut]
        _, b0e, s0e = fit_gls(design_rows(tr_e, "5p"), [r["w_corr_mas"] for r in tr_e], [r["err_mas"] for r in tr_e])
        _, b7e, s7e = fit_gls(design_rows(tr_e, "7p"), [r["w_corr_mas"] for r in tr_e], [r["err_mas"] for r in tr_e])
        fwd = eval_oos(design_rows(te_l, "7p"), [r["w_corr_mas"] for r in te_l], [r["err_mas"] for r in te_l], b7e, s7e) - eval_oos(design_rows(te_l, "5p"), [r["w_corr_mas"] for r in te_l], [r["err_mas"] for r in te_l], b0e, s0e)
        assert dbic_h0 > 55 and dbic_h3 > 75 and d12 > 1.5 and d21 > 10 and cos_f > 0.95 and fwd > 100
        print(f"[PASS] {hn} (N={len(rows)}): dBIC(H0/H3)={dbic_h0:+.2f}/{dbic_h3:+.2f}, FoV1<->2={d12:+.2f}/{d21:+.2f}, cos={cos_f:+.4f}, conceal1.5yr={fwd:+.1f}")
    print("ALL FOLLOW-UP CHECKS PASSED (EXIT 0).")

if __name__ == "__main__":
    main()
