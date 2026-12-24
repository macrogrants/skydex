"""Check Gaia DR4 transit astrometry at the supplied P, e and periastron time.

Refit the nine linear coefficients. Check the mass conversion for every
omission. Period searches and bootstrap percentiles are supplied results.

Scan tests: fit scan-angle harmonics in place of the orbit and beside it.
Then drop every transit in which a catalogued neighbour lies close to the
star along the scan, and refit at the period, eccentricity and periastron
time that a search on the kept transits supplied.
"""
import json
from math import atan2, cos, hypot, log, radians, sin, sqrt, tau, isclose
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


def design(epochs, ref, shape=None, orders=()):
    """Weighted rows: five single-star terms, the orbit if a shape is given, harmonics, position."""
    rows = []
    for t, position, sigma, angle, factor in epochs:
        s, c, dt = sin(angle), cos(angle), (t-ref)/365.25
        terms = [s, c, factor, dt*s, dt*c]
        if shape:
            period, e, start = shape
            mean = tau*(t-start)/period
            E = mean
            for _ in range(60):
                E -= (E-e*sin(E)-mean)/(1-e*cos(E))
            x, y = cos(E)-e, sqrt(1-e*e)*sin(E)
            terms += [x*c, x*s, y*c, y*s]
        for k in orders:
            terms += [cos(k*angle), sin(k*angle)]
        rows.append([v/sigma for v in terms+[position]])
    return rows


def photocentre(A, B, F, G):
    u = (A*A+B*B+F*F+G*G)/2
    return sqrt(u+sqrt(u*u-(A*G-B*F)**2))


def scan_tests(data, epochs, ref, chi):
    """Harmonics of the scan angle, then masks on neighbours close along the scan."""
    orbit, tests = data['orbit'], data['scan_tests']
    shape = (orbit['P'], orbit['e'], orbit['T0'])
    orders, n = tests['harmonic_orders'], len(epochs)
    alone = fit(design(epochs, ref, orders=orders))[1]
    beta, beside = fit(design(epochs, ref, shape, orders))
    # Orbit: nine linear terms plus P, e and periastron time.
    bic = (alone+(5+2*len(orders))*log(n))-(chi+12*log(n))
    check(alone, tests['single_plus_harmonics_chi2'])
    check(bic, tests['bic_single_plus_harmonics_minus_orbit'])
    check(beside, tests['orbit_plus_harmonics_chi2'])
    check(photocentre(*beta[5:9]), tests['orbit_plus_harmonics_a0'])

    # Separation and position angle of each neighbour from catalogue positions.
    ra, dec = data['target_deg']
    near = []
    for _, ra2, dec2, _ in data['neighbours']:
        east, north = (ra2-ra)*cos(radians(dec))*3600, (dec2-dec)*3600
        near.append((hypot(east, north), atan2(east, north)))
    check(len(near), tests['neighbours_within_6_arcsec'])
    check(min(near)[0], tests['nearest_arcsec'])
    for mask in tests['masks']:
        kept = [r for r in epochs
                if all(abs(sep*cos(pa-r[3])) >= mask['limit_arcsec'] for sep, pa in near)]
        check(len(kept), mask['kept'])
        check(fit(design(kept, ref))[1], mask['single_chi2'])
        beta, value = fit(design(kept, ref, (mask['P'], mask['e'], mask['T0'])))
        axis, plx = photocentre(*beta[5:9]), beta[2]-data['bias_mas']
        check(value, mask['chi2'])
        check(axis, mask['a0'])
        check(plx, mask['plx_corr'])
        check(mass(axis, plx, mask['P'], data['host_mass_solar']), mask['m2_dark'])
    return alone, bic, chi-beside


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
    alone, bic, gain = scan_tests(data, epochs, ref, chi)
    masks = data['scan_tests']['masks']
    print(f"P = {period:.2f} d, chi2 = {chi:.1f}/{len(rows)-12}, dark mass = {companion:.2f} solar")
    print(f"{len(trials)} omissions, {flips} flips, minimum = {low['m2_dark']:.2f} solar")
    print(f"Scan harmonics alone: chi2 = {alone:.1f}, BIC {bic:.1f} above the orbit; beside the orbit they lower chi2 by {gain:.1f}")
    for m in masks:
        print(f"Neighbours masked within {m['limit_arcsec']} arcsec along scan: {m['kept']} transits, "
              f"P = {m['P']:.1f} d, e = {m['e']:.2f}, dark mass = {m['m2_dark']:.2f} solar")
    print("All numerical checks passed.")


if __name__ == '__main__':
    main()
