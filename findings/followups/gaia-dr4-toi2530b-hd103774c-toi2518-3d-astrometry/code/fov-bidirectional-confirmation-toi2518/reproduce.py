#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verifier for Skydex follow-up on
gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry (TOI-2518 / Gaia DR4 5578799133210115328)."""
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

def design_rows(rows, kind):
    X = []
    for r in rows:
        t, s, f, fov = r["t_yr"], r["scan_rad"], r["plx_fac"], float(r["fov"])
        sS, cS = math.sin(s), math.cos(s)
        base = [sS, cS, f, t * sS, t * cS]
        if kind == "H0": X.append(base)
        elif kind == "H1_7p": X.append(base + [0.5 * t * t * sS, 0.5 * t * t * cS])
        elif kind == "H3": X.append(base + [math.cos(2*s), math.sin(2*s), math.cos(3*s), math.sin(3*s), fov - 0.5])
    return X

def wls_profile_jitter(X, y, err):
    n, p = len(y), len(X[0])
    def eval_s(s):
        inv_v = [1.0 / (e*e + s*s) for e in err]
        XtX = [[0.0]*p for _ in range(p)]
        Xty = [0.0]*p
        for i in range(n):
            wi, xi, yi = inv_v[i], X[i], y[i]
            for a in range(p):
                Xty[a] += wi * xi[a] * yi
                xa = wi * xi[a]
                for b in range(a, p): XtX[a][b] += xa * xi[b]
        for a in range(p):
            XtX[a][a] += 1e-12
            for b in range(a): XtX[a][b] = XtX[b][a]
        beta = solve_linear(XtX, Xty)
        chi2 = sum((y[i] - sum(X[i][j]*beta[j] for j in range(p)))**2 / (err[i]**2 + s*s) for i in range(n))
        ld = sum(math.log(2.0*math.pi*(err[i]**2 + s*s)) for i in range(n))
        return -0.5*(chi2 + ld), beta, s
    best = eval_s(0.0)
    lo, hi, gr = -9.0, 2.0, (math.sqrt(5.0) - 1.0) / 2.0
    c, d = hi - gr*(hi - lo), lo + gr*(hi - lo)
    fc, fd = eval_s(math.exp(c)), eval_s(math.exp(d))
    for _ in range(28):
        if fc[0] > fd[0]: hi, d, fd = d, c, fc; c = hi - gr*(hi - lo); fc = eval_s(math.exp(c))
        else: lo, c, fc = c, d, fd; d = lo + gr*(hi - lo); fd = eval_s(math.exp(d))
    cand = fc if fc[0] > fd[0] else fd
    if cand[0] > best[0]: best = cand
    lnL, beta, sjit = best
    return {"lnL": lnL, "bic": (p + 1)*math.log(max(n, 2)) - 2.0*lnL, "beta": beta, "sjit": sjit}

def eval_holdout(tr, te, kind):
    fit = wls_profile_jitter(design_rows(tr, kind), [r["w_mas"] for r in tr], [r["e_mas"] for r in tr])
    Xte = design_rows(te, kind)
    lnL = 0.0
    for i, r in enumerate(te):
        res = r["w_mas"] - sum(Xte[i][j]*fit["beta"][j] for j in range(len(fit["beta"])))
        vi = r["e_mas"]**2 + fit["sjit"]**2
        lnL += -0.5*(res*res/vi + math.log(2.0*math.pi*vi))
    return lnL, fit

def main():
    rows = []
    with (HERE / "transits_toi2518.csv").open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append({k: (int(v) if k == "fov" else float(v)) for k, v in r.items() if k not in ("hostname", "source_id")})
    assert len(rows) == 89
    y, e = [r["w_mas"] for r in rows], [r["e_mas"] for r in rows]
    f0 = wls_profile_jitter(design_rows(rows, "H0"), y, e)
    f7 = wls_profile_jitter(design_rows(rows, "H1_7p"), y, e)
    f3 = wls_profile_jitter(design_rows(rows, "H3"), y, e)
    dBIC_H0, dBIC_H3 = f0["bic"] - f7["bic"], f3["bic"] - f7["bic"]
    fov0, fov1 = [r for r in rows if r["fov"] == 0], [r for r in rows if r["fov"] == 1]
    l01, fit0 = eval_holdout(fov0, fov1, "H1_7p"); l0_01, _ = eval_holdout(fov0, fov1, "H0")
    l10, fit1 = eval_holdout(fov1, fov0, "H1_7p"); l0_10, _ = eval_holdout(fov1, fov0, "H0")
    g0, g1 = fit0["beta"][5:7], fit1["beta"][5:7]
    cos_fov = (g0[0]*g1[0] + g0[1]*g1[1]) / (math.hypot(*g0)*math.hypot(*g1))
    _, fit_corr = eval_holdout(fov0, [dict(r, w_mas=r["w_mas"] + 1e4) for r in fov1], "H1_7p")
    sentinel = max(abs(a - b) for a, b in zip(fit0["beta"], fit_corr["beta"]))
    t_max = max(r["t_yr"] for r in rows)
    c75 = eval_holdout([r for r in rows if r["t_yr"] <= t_max - 0.75], [r for r in rows if r["t_yr"] > t_max - 0.75], "H1_7p")[0] - eval_holdout([r for r in rows if r["t_yr"] <= t_max - 0.75], [r for r in rows if r["t_yr"] > t_max - 0.75], "H0")[0]
    c125 = eval_holdout([r for r in rows if r["t_yr"] <= t_max - 1.25], [r for r in rows if r["t_yr"] > t_max - 1.25], "H1_7p")[0] - eval_holdout([r for r in rows if r["t_yr"] <= t_max - 1.25], [r for r in rows if r["t_yr"] > t_max - 1.25], "H0")[0]
    assert dBIC_H0 > 35 and dBIC_H3 > 55 and cos_fov > 0.99 and sentinel == 0.0 and c125 > 40
    print(f"[PASS] TOI-2518 (N=89): dBIC(H0/H3)={dBIC_H0:+.2f}/{dBIC_H3:+.2f}, FoV1<->2={l01-l0_01:+.2f}/{l10-l0_10:+.2f}, cos={cos_fov:+.4f}, conceal(0.75/1.25yr)={c75:+.2f}/{c125:+.2f}, sentinel={sentinel:.1f}")
    print("ALL FOLLOW-UP CHECKS PASSED (EXIT 0).")

if __name__ == "__main__":
    main()
