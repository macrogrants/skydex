#!/usr/bin/env python3
"""Zero-network pure-stdlib verification script for:
Direct ESA Gaia DR4 Astrometric Weighing of 249 White-Dwarf Donors and Discovery
of Post-Common-Envelope and Massive-Companion Barium Binaries in GALAH DR4.

Recomputes from bundled archival CSVs (`barium_wd_dr4_catalog.csv`,
`control_1to1_dr4.csv`, `headline_benchmarks.csv`, and `photocenter_a0_a1.csv`):
  1. Exact dark-companion astrometric masses M2 (bisection on f_M0 = (a0/plx)^3 / P_yr^2)
     and SB1 minimum / inclination-corrected masses from K1, P, e, i
  2. Dwarf vs Giant vs 1:1 Control medians, 16-84% ranges, two-sample KS D,
     and Mann-Whitney U z-statistics
  3. Model-independent AstroSpectroSB1 photocenter dark-companion ratio a0 / a1
  4. Anti-slop partial correlation audit controlling for (Teff, log g, [Fe/H], M1)
  5. All 11 zero-prior-art headline benchmark systems (Post-CE, Massive, CEMP-s/CH)
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
AU_KM = 1.495978707e8


def sf(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except Exception:
        return None


def pct(xs, p):
    s = sorted(xs)
    n = len(s)
    idx = (n - 1) * (p / 100.0)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)


def solve_m2_dark(m1, fm):
    if fm is None or fm <= 0 or m1 is None or m1 <= 0:
        return None
    lo, hi = 0.01, 20.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if mid**3 / (m1 + mid)**2 < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def sb1_fm(P_d, K1_kms, e):
    if P_d is None or K1_kms is None or P_d <= 0 or K1_kms <= 0:
        return None
    e = e or 0.0
    return 1.036149e-7 * P_d * (K1_kms**3) * ((1.0 - e * e) ** 1.5)


def ks_2samp_d(x, y):
    sx = sorted(x)
    sy = sorted(y)
    nx, ny = len(sx), len(sy)
    vals = sorted(set(sx + sy))
    ix = iy = 0
    dmax = 0.0
    for v in vals:
        while ix < nx and sx[ix] <= v:
            ix += 1
        while iy < ny and sy[iy] <= v:
            iy += 1
        d = abs(ix / nx - iy / ny)
        if d > dmax:
            dmax = d
    return dmax


def mann_whitney_z(x, y):
    # Exact rank-sum U and asymptotic normal z (with tie correction)
    comb = sorted([(v, 0) for v in x] + [(v, 1) for v in y], key=lambda t: t[0])
    n1, n2 = len(x), len(y)
    n = n1 + n2
    r1 = 0.0
    tie_sum = 0.0
    i = 0
    while i < n:
        j = i
        while j < n and comb[j][0] == comb[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        c = j - i
        if c > 1:
            tie_sum += c * (c * c - 1)
        for k in range(i, j):
            if comb[k][1] == 0:
                r1 += avg_rank
        i = j
    u1 = r1 - n1 * (n1 + 1) / 2.0
    mu = n1 * n2 / 2.0
    var = (n1 * n2 / 12.0) * ((n + 1.0) - tie_sum / (n * (n - 1.0)))
    z = (u1 - mu) / math.sqrt(max(var, 1e-12))
    return u1, z


def solve_linear(A, b):
    # Gaussian elimination with partial pivoting (pure stdlib)
    m = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(m):
        piv = max(range(col, m), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        for r in range(col + 1, m):
            fac = M[r][col] / M[col][col]
            for c in range(col, m + 1):
                M[r][c] -= fac * M[col][c]
    x = [0.0] * m
    for r in range(m - 1, -1, -1):
        x[r] = (M[r][m] - sum(M[r][c] * x[c] for c in range(r + 1, m))) / M[r][r]
    return x


def corr_and_partial(rows, xfn, yfn):
    pts = []
    for r in rows:
        x, y = xfn(r), yfn(r)
        t, lg, fe, m1 = sf(r["teff_K"]), sf(r["logg"]), sf(r["fe_h"]), sf(r["m1_galah_msun"])
        if None not in (x, y, t, lg, fe, m1):
            pts.append((x, y, 1.0, t, lg, fe, m1))
    n = len(pts)
    X = [p[0] for p in pts]
    Y = [p[1] for p in pts]

    def pearson(a, b):
        ma = sum(a) / len(a)
        mb = sum(b) / len(b)
        num = sum((u - ma) * (v - mb) for u, v in zip(a, b))
        den = math.sqrt(sum((u - ma) ** 2 for u in a) * sum((v - mb) ** 2 for v in b))
        return num / den if den > 0 else 0.0

    r_raw = pearson(X, Y)
    t_raw = r_raw * math.sqrt((n - 2) / max(1e-12, 1 - r_raw * r_raw))

    # OLS residuals controlling for Z = [1, Teff, logg, FeH, M1]
    k = 5
    ZtZ = [[sum(p[2 + i] * p[2 + j] for p in pts) for j in range(k)] for i in range(k)]
    ZtX = [sum(p[2 + i] * p[0] for p in pts) for i in range(k)]
    ZtY = [sum(p[2 + i] * p[1] for p in pts) for i in range(k)]
    bx = solve_linear(ZtZ, ZtX)
    by = solve_linear(ZtZ, ZtY)
    rx = [p[0] - sum(bx[i] * p[2 + i] for i in range(k)) for p in pts]
    ry = [p[1] - sum(by[i] * p[2 + i] for i in range(k)) for p in pts]
    r_part = pearson(rx, ry)
    t_part = r_part * math.sqrt((n - k - 1) / max(1e-12, 1 - r_part * r_part))
    return n, r_raw, t_raw, r_part, t_part


def z_to_p2(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def main():
    with open(HERE / "barium_wd_dr4_catalog.csv", encoding="utf-8") as f:
        ba = list(csv.DictReader(f))
    with open(HERE / "control_1to1_dr4.csv", encoding="utf-8") as f:
        ct = list(csv.DictReader(f))
    with open(HERE / "headline_benchmarks.csv", encoding="utf-8") as f:
        hl = list(csv.DictReader(f))
    with open(HERE / "photocenter_a0_a1.csv", encoding="utf-8") as f:
        rat_rows = list(csv.DictReader(f))

    # Recompute M2 directly from (m1, a0, plx, P) and check exact agreement with bundled CSV
    max_diff = 0.0
    m2_all, m2_dw, m2_gi = [], [], []
    e_all, e_dw, e_gi = [], [], []
    P_all, P_dw, P_gi = [], [], []
    n_new = 0
    for r in ba:
        a0, plx, P, m1 = sf(r["semi_major_axis_mas"]), sf(r["parallax"]), sf(r["period_d"]), sf(r["m1_galah_msun"])
        fm0 = (a0 / plx) ** 3 / (P / 365.25) ** 2
        m2 = solve_m2_dark(m1, fm0)
        max_diff = max(max_diff, abs(m2 - sf(r["m2_ast_msun"])))
        e = sf(r["eccentricity"])
        m2_all.append(m2); e_all.append(e); P_all.append(P)
        if sf(r["logg"]) >= 3.8:
            m2_dw.append(m2); e_dw.append(e); P_dw.append(P)
        else:
            m2_gi.append(m2); e_gi.append(e); P_gi.append(P)
        if int(r["is_new_dr4"]) == 1:
            n_new += 1

    m2_ct = [sf(r["m2_app_msun"]) for r in ct]
    e_ct = [sf(r["eccentricity"]) for r in ct if sf(r["eccentricity"]) is not None]
    P_ct = [sf(r["period_d"]) for r in ct]

    print(f"=== GAIA DR4 x GALAH DR4 BARIUM-WD VERIFICATION (pure stdlib, offline) ===")
    print(f"HQ Astrometric Barium-WD sample: N={len(ba)} ({n_new} NEW in Gaia DR4; Dwarfs={len(m2_dw)}, Giants={len(m2_gi)}) | Max M2 recompute diff={max_diff:.5f} Msun")
    print(f"  M2_dark ALL    : med={pct(m2_all,50):.3f} [16-84%: {pct(m2_all,16):.3f}-{pct(m2_all,84):.3f}] Msun")
    print(f"  M2_dark DWARFS : med={pct(m2_dw,50):.3f} [16-84%: {pct(m2_dw,16):.3f}-{pct(m2_dw,84):.3f}] Msun")
    print(f"  M2_dark GIANTS : med={pct(m2_gi,50):.3f} [16-84%: {pct(m2_gi,16):.3f}-{pct(m2_gi,84):.3f}] Msun")
    print(f"  M2_app  CONTROL: med={pct(m2_ct,50):.3f} [16-84%: {pct(m2_ct,16):.3f}-{pct(m2_ct,84):.3f}] Msun (N={len(m2_ct)})")
    d_m2 = ks_2samp_d(m2_all, m2_ct)
    d_e = ks_2samp_d(e_all, e_ct)
    _, z_e = mann_whitney_z(e_all, e_ct)
    _, z_dg = mann_whitney_z(m2_dw, m2_gi)
    _, z_dge = mann_whitney_z(e_dw, e_gi)
    print(f"  KS D (M2 Barium vs Symmetric 1:1 Control N={len(m2_ct)}) = {d_m2:.3f}")
    print(f"  Eccentricity: Barium med={pct(e_all,50):.3f} (Dw={pct(e_dw,50):.3f}, Gi={pct(e_gi,50):.3f}) vs Ctrl med={pct(e_ct,50):.3f} | KS D={d_e:.3f}, MW z={z_e:+.2f} (p2={z_to_p2(z_e):.2e})")
    print(f"  Dwarf vs Giant M2_WD shift (+{pct(m2_gi,50)-pct(m2_dw,50):.3f} Msun): MW z={z_dg:+.2f} (p2={z_to_p2(z_dg):.2e})")
    print(f"  Dwarf vs Giant Eccentricity shift: MW z={z_dge:+.2f} (p2={z_to_p2(z_dge):.2e})")

    ba_rat = [float(r["a0_over_a1"]) for r in rat_rows if r["sample"] == "barium"]
    ct_rat = [float(r["a0_over_a1"]) for r in rat_rows if r["sample"] == "control"]
    _, z_rat = mann_whitney_z(ba_rat, ct_rat)
    print(f"  Model-Free a0/a1 (AstroSpectroSB1): Barium N={len(ba_rat)} med={pct(ba_rat,50):.3f} [{pct(ba_rat,16):.3f}-{pct(ba_rat,84):.3f}] vs Ctrl N={len(ct_rat)} med={pct(ct_rat,50):.3f} [{pct(ct_rat,16):.3f}-{pct(ct_rat,84):.3f}] (MW z={z_rat:+.2f}, p2={z_to_p2(z_rat):.3f})")

    # Check a0/a1 vs 1/plx parallax zero-point regression across catalog AstroSpectroSB1 stars
    zp_pts = [(1.0 / sf(r["parallax"]), sf(r["a0_over_a1"])) for r in ba if r["solution_type"] == "AstroSpectroSB1" and sf(r["a0_over_a1"]) is not None]
    if len(zp_pts) >= 10:
        xs = [p[0] for p in zp_pts]; ys = [p[1] for p in zp_pts]
        mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
        slope = sum((x-mx)*(y-my) for x,y in zip(xs,ys)) / sum((x-mx)**2 for x in xs)
        intercept = my - slope * mx
        r_zp = sum((x-mx)*(y-my) for x,y in zip(xs,ys)) / math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
        print(f"  Parallax ZP check (N={len(zp_pts)} catalog AstroSB1): a0/a1 = {intercept:.4f} + ({slope:+.4f} mas)/plx (r={r_zp:+.3f})")

    print("\n=== ANTI-SLOP SIMPSON'S PARADOX PARTIAL-CORRELATION AUDIT ===")
    n, rr, tr, rp, tp = corr_and_partial(ba, lambda r: sf(r["m2_ast_msun"]), lambda r: sf(r["y_fe"]))
    print(f"  ALL M2 vs [Y/Fe]          (N={n}): raw r={rr:+.3f} (t={tr:+.2f}) -> partial r={rp:+.3f} (t={tp:+.2f})")
    n, rr, tr, rp, tp = corr_and_partial(ba, lambda r: sf(r["m2_ast_msun"]), lambda r: sf(r["hs_minus_ls"]))
    print(f"  ALL M2 vs [hs/ls]         (N={n}): raw r={rr:+.3f} (t={tr:+.2f}) -> partial r={rp:+.3f} (t={tp:+.2f})")
    dw_rows = [r for r in ba if sf(r["logg"]) >= 3.8]
    gi_rows = [r for r in ba if sf(r["logg"]) < 3.8]
    n, rr, tr, rp, tp = corr_and_partial(dw_rows, lambda r: sf(r["ba_fe"]), lambda r: math.log10(sf(r["period_d"])))
    print(f"  DWARFS [Ba/Fe] vs log10 P (N={n}): raw r={rr:+.3f} (t={tr:+.2f}) -> partial r={rp:+.3f} (t={tp:+.2f})")
    n, rr, tr, rp, tp = corr_and_partial(gi_rows, lambda r: sf(r["eccentricity"]), lambda r: math.log10(sf(r["period_d"])))
    print(f"  GIANTS e vs log10 P       (N={n}): raw r={rr:+.3f} (t={tr:+.2f}) -> partial r={rp:+.3f} (t={tp:+.2f})")

    print("\n=== 11 ZERO-PRIOR-ART HEADLINE BENCHMARK SYSTEMS ===")
    for r in hl:
        P, e, m1 = sf(r["period_d"]), sf(r["eccentricity"]), sf(r["m1_galah_msun"])
        a0, plx, K1, inc = sf(r["semi_major_axis_mas"]), sf(r["parallax"]), sf(r["K1_kms"]), sf(r["inclination_deg"])
        m2_a = solve_m2_dark(m1, (a0 / plx) ** 3 / (P / 365.25) ** 2) if (a0 and plx) else None
        m2_s = solve_m2_dark(m1, sb1_fm(P, K1, e)) if K1 else None
        tag = "NEW-DR4" if int(r["is_new_dr4"]) else "in-DR3 "
        m_str = f"M2_ast={m2_a:.3f} [{r['m2_ast_mc_lo']}-{r['m2_ast_mc_hi']}]" if m2_a else f"M2_SB1_min={m2_s:.3f}"
        print(f"  [{r['headline_class']:9s}] [{tag}] DR4 {r['source_id']:19s} ({r['tmass_id']}) | {r['solution_type']:15s} P={P:6.1f}d e={e:.3f} | {m_str} | [Fe/H]={sf(r['fe_h']):+.2f} [Ba]={sf(r['ba_fe']):+.2f}")


if __name__ == "__main__":
    main()
