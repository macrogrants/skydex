"""Check Gaia DR4 transit astrometry at the supplied P, e and periastron time.

Refit the nine linear coefficients. Check the mass conversion for every
omission. Period searches and bootstrap percentiles are supplied results.
"""
import json
from math import cos, sin, sqrt, tau, isclose
from pathlib import Path


def fit(rows):
    """Weighted least squares via the normal equations with partial pivoting."""
    n = len(rows[0]) - 1
    matrix = [[sum(r[i]*r[j] for r in rows) for j in range(n+1)] for i in range(n)]
    for i in range(n):
        k = max(range(i, n), key=lambda j: abs(matrix[j][i]))
        matrix[k], matrix[i] = matrix[i], matrix[k]
        pivot = matrix[i][i]
        matrix[i] = [x/pivot for x in matrix[i]]
        for j in range(n):
            if j != i:
                f = matrix[j][i]
                matrix[j] = [x-f*y for x, y in zip(matrix[j], matrix[i])]
    coeff = [row[-1] for row in matrix]
    chi = sum((r[-1]-sum(x*y for x, y in zip(r, coeff)))**2 for r in rows)
    return coeff, chi


def mass(axis, parallax, period, host):
    f = (axis/parallax)**3 / (period/365.25)**2
    lo, hi = 0., 20.
    for _ in range(80):
        mid = (lo+hi)/2
        if mid**3 < f*(mid+host)**2:
            lo = mid
        else:
            hi = mid
    return mid


def check(actual, expected):
    if not isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError((actual, expected))


def main():
    data = json.loads(Path(__file__).with_name('results.json').read_text())
    orbit = data['orbit']
    epochs = data['epochs']
    period, e = orbit['P'], orbit['e']
    ref = sum(r[0] for r in epochs)/len(epochs)
    rows = []
    for t, position, sigma, angle, factor in epochs:
        mean = tau*(t-orbit['T0'])/period
        E = mean
        for _ in range(12):
            E -= (E-e*sin(E)-mean)/(1-e*cos(E))
        x, y = cos(E)-e, sqrt(1-e*e)*sin(E)
        s, c, dt = sin(angle), cos(angle), (t-ref)/365.25
        terms = [s, c, factor, dt*s, dt*c, x*c, x*s, y*c, y*s, position]
        rows.append([v/sigma for v in terms])
    check(fit([r[:5]+r[-1:] for r in rows])[1], data['single_chi2'])
    beta, chi = fit(rows)
    A, B, F, G = beta[5:]
    u = (A*A+B*B+F*F+G*G)/2
    axis = sqrt(u+sqrt(u*u-(A*G-B*F)**2))
    plx = beta[2]-data['bias_mas']
    host = data['host_mass_solar']
    companion = mass(axis, plx, period, host)
    for value, field in [(axis,'a0'), (plx,'plx_corr'), (chi,'chi2'),
                         (len(rows)-12,'dof'), (companion,'m2_dark')]:
        check(value, orbit[field])
    trials = data['omissions']
    check(len(trials), len(rows))
    for row, trial in zip(epochs, trials):
        check(row[0], trial['dropped_t_days'])
        check(mass(trial['a0'], trial['plx_corr'], trial['P'], host), trial['m2_dark'])
    flips = sum(abs(t['P']/period-1) > .05 for t in trials)
    check(flips, 0)
    low = min(trials, key=lambda t: t['m2_dark'])
    print(f"P = {period:.2f} d, chi2 = {chi:.1f}/{len(rows)-12}, dark mass = {companion:.2f} solar")
    print(f"{len(trials)} omissions, {flips} flips, minimum = {low['m2_dark']:.2f} solar")
    print("All numerical checks passed.")


if __name__ == '__main__':
    main()
