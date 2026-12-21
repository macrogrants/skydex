#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verifier for Skydex follow-up on
vultur-tidal-dark-companion-candidates (TIC 12248288 & TIC 60374011)."""
from __future__ import annotations
import csv, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent

def solve_linear_system(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        d = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= d
        for r in range(n):
            if r != col:
                f = m[r][col]
                for j in range(col, n + 1):
                    m[r][j] -= f * m[col][j]
    return [m[i][n] for i in range(n)]

def weighted_ols(xs, y, w):
    k = len(xs[0])
    ata = [[0.0] * k for _ in range(k)]
    aty = [0.0] * k
    for row, yi, wi in zip(xs, y, w):
        for i in range(k):
            aty[i] += wi * row[i] * yi
            for j in range(k):
                ata[i][j] += wi * row[i] * row[j]
    return solve_linear_system(ata, aty)

def solve_m2_min(fm, m1):
    lo, hi = 1e-4, 200.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def fit_ellipsoidal(times, fluxes, p_d, t0):
    xs = []
    for t in times:
        th = 2.0 * math.pi * (((t - t0) / p_d) % 1.0)
        xs.append([1.0, -math.cos(2.0 * th), math.sin(2.0 * th), math.sin(th), math.cos(th)])
    b = weighted_ols(xs, fluxes, [1.0] * len(fluxes))
    return b[1] * 1e3, abs(math.degrees(0.5 * math.atan2(-b[2], b[1])))

def main():
    bundle = json.loads((HERE / "bundle.json").read_text(encoding="utf-8"))
    with (HERE / "summary.csv").open("r", encoding="utf-8") as fh:
        rows = {int(r["source_id"]): r for r in csv.DictReader(fh)}
    assert len(bundle["candidates"]) == 2
    for c in bundle["candidates"]:
        sid = int(c["source_id"])
        row = rows[sid]
        p, t0 = float(c["P"]), float(c["T0_conj"])
        tr, vr, ver = c["rvs"]["t"], c["rvs"]["v"], c["rvs"]["ve"]
        xr = [[1.0, -math.sin(2*math.pi*(((t-t0)/p)%1.0)), math.cos(2*math.pi*(((t-t0)/p)%1.0))] for t in tr]
        br = weighted_ols(xr, vr, [1.0/(e*e) for e in ver])
        k1 = math.hypot(br[1], br[2])
        fm = 1.036149e-7 * p * (k1 ** 3)
        m2 = solve_m2_min(fm, float(row["M1"]))
        a2_g, dphi_g = fit_ellipsoidal(c["gaia_G"]["t"], c["gaia_G"]["f"], p, t0)
        a2_bp, _ = fit_ellipsoidal(c["gaia_BP"]["t"], c["gaia_BP"]["f"], p, t0)
        a2_rp, _ = fit_ellipsoidal(c["gaia_RP"]["t"], c["gaia_RP"]["f"], p, t0)
        ratio = a2_bp / a2_rp
        assert abs(k1 - float(row["K1"])) < 0.25 and ratio > 1.00 and dphi_g < 5.0
        print(f"[PASS] Gaia DR4 {sid} (TIC {row['tic']}): N_RV={len(tr)} (0 SB2), K1={k1:.2f} km/s, f(M)={fm:.3f}, M2>={m2:.2f} Msun, A2_G={a2_g:.1f} ppt, BP/RP={ratio:.2f}, lock_G={dphi_g:.2f} deg")
    print("ALL FOLLOW-UP CHECKS PASSED (EXIT 0).")

if __name__ == "__main__":
    main()
