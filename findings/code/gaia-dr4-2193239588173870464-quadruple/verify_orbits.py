"""Reproduce both Gaia DR4 astrometric orbits of the wide pair 2193239588173870464 + 2193239588173870720.

Python standard library only:  python3 -I findings/code/gaia-dr4-2193239588173870464-quadruple/verify_orbits.py

Reads results.json (beside this script): one along-scan position per Gaia field-of-view transit for each star, binned
from the DR4 per-CCD epoch astrometry with ESA's rule, and ESA's published DR4 `Orbital` solution for each star.

For each star the script holds ESA's period P, eccentricity e and periastron time T0 fixed and solves the nine linear
parameters by weighted least squares:
    w = da sin(psi) + dd cos(psi) + plx f + (mua sin(psi) + mud cos(psi)) tau + (B X + G Y) sin(psi) + (A X + F Y) cos(psi)
with X = cos E - e, Y = sqrt(1 - e^2) sin E and A, B, F, G the Thiele-Innes constants. It then checks that the fit
reproduces ESA's objective function, photocentre semimajor axis a0 and inclination, and that the orbit beats a
single-star (five-parameter) model by a wide margin. Exit status 0 means every check passed.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / 'results.json').read_text())
TREF = DATA['t_ref_J2017_5']        # ESA's t_periastron counts days from J2017.5


def kepler_E(M, e):
    E = M if e < 0.8 else math.pi
    for _ in range(100):
        d = (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        E -= d
        if abs(d) < 1e-13:
            break
    return E


def solve_wls(rows, y, s):
    """Weighted least squares by normal equations and Gauss-Jordan elimination. Returns (beta, chi2)."""
    k = len(rows[0])
    N = [[0.0] * k for _ in range(k)]
    b = [0.0] * k
    for r, yi, si in zip(rows, y, s):
        w = 1.0 / (si * si)
        for i in range(k):
            b[i] += w * r[i] * yi
            for j in range(k):
                N[i][j] += w * r[i] * r[j]
    A = [N[i] + [b[i]] for i in range(k)]
    for c in range(k):
        p = max(range(c, k), key=lambda i: abs(A[i][c]))
        A[c], A[p] = A[p], A[c]
        for i in range(k):
            if i != c:
                f = A[i][c] / A[c][c]
                A[i] = [a - f * q for a, q in zip(A[i], A[c])]
    beta = [A[i][k] / A[i][i] for i in range(k)]
    chi2 = sum(((yi - sum(bi * ri for bi, ri in zip(beta, r))) / si) ** 2 for r, yi, si in zip(rows, y, s))
    return beta, chi2


def design(tr, orbit=None):
    rows = []
    for t, _, _, psi, pf in tr:
        sp, cp, tau = math.sin(psi), math.cos(psi), (t - TREF) / 365.25
        r = [sp, cp, pf, sp * tau, cp * tau]
        if orbit:
            P, e, T0 = orbit
            E = kepler_E((2 * math.pi * (t - T0) / P) % (2 * math.pi), e)
            X, Y = math.cos(E) - e, math.sqrt(1 - e * e) * math.sin(E)
            r += [X * cp, X * sp, Y * cp, Y * sp]          # A, B, F, G
        rows.append(r)
    return rows


def campbell(A, B, F, G):
    u, v = (A * A + B * B + F * F + G * G) / 2, A * G - B * F
    a0 = math.sqrt(u + math.sqrt(max(u * u - v * v, 0.0)))
    return a0, math.degrees(math.acos(max(-1.0, min(1.0, v / (a0 * a0)))))


def m2_dark(f, m1):
    lo, hi = 0.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid ** 3 / (m1 + mid) ** 2 < f else (lo, mid)
    return (lo + hi) / 2


failures = []


def check(ok, text):
    print(('  PASS ' if ok else '  FAIL ') + text)
    if not ok:
        failures.append(text)


for lab, star in DATA['stars'].items():
    esa, ref, tr = star['esa_dr4_orbital'], star['reference_fit_esa_shape'], star['transits']
    P, e, T0 = esa['period'], esa['eccentricity'], TREF + esa['t_periastron']
    y, s = [r[1] for r in tr], [r[2] for r in tr]
    beta, chi2 = solve_wls(design(tr, (P, e, T0)), y, s)
    a0, inc = campbell(*beta[5:9])
    _, chi2_single = solve_wls(design(tr), y, s)
    plx = star['parallax_corrected_mas']
    fM = (a0 / plx) ** 3 / (P / 365.25) ** 2
    m1 = star['masses_msun_p16_p50_p84']['primary_dark'][1]
    print(f"Star {lab} = Gaia DR4 {star['source_id']}: {len(tr)} transits over {tr[-1][0] - tr[0][0]:.0f} d")
    print(f"  ESA orbit held fixed: P = {P:.2f} d, e = {e:.3f}")
    print(f"  chi2 = {chi2:.2f} for {len(tr) - 12} dof (ESA objective {esa['obj_func_value']:.2f}); single star chi2 = {chi2_single:.0f}")
    print(f"  a0 = {a0:.3f} mas (ESA {esa['semi_major_axis']:.3f} +/- {esa['semi_major_axis_error']:.3f}); "
          f"inclination = {inc:.1f} deg (ESA {esa['inclination']:.1f}); fitted parallax {beta[2]:.3f} mas")
    print(f"  mass function = {fM:.4f} Msun; dark-companion mass for a {m1:.2f} Msun primary = {m2_dark(fM, m1):.3f} Msun")
    check(abs(chi2 - ref['chi2']) < 0.05, f"chi2 matches the reference fit ({ref['chi2']})")
    check(abs(chi2 / esa['obj_func_value'] - 1) < 0.01, "chi2 within 1% of ESA's objective function")
    check(abs(a0 - esa['semi_major_axis']) < esa['semi_major_axis_error'], "a0 within ESA's 1-sigma error")
    check(abs(inc - esa['inclination']) < 2.0, "inclination within 2 deg of ESA")
    check(abs(beta[2] - esa['parallax']) < 0.01, "parallax within 0.01 mas of ESA's orbital-solution parallax")
    check(chi2_single - chi2 > 1000, f"orbit beats a single star by delta chi2 = {chi2_single - chi2:.0f}")
    print()

print('ALL CHECKS PASSED' if not failures else f'{len(failures)} CHECK(S) FAILED')
sys.exit(1 if failures else 0)
