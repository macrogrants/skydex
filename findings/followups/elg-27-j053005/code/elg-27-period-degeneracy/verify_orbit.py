"""Recompute both conditional fits from the grouped Gaia measurements.

Run python3 -I verify_orbit.py beside results.json. Period, eccentricity and
mean anomaly are inputs. The nonlinear search and deletion runs are separate.
"""
import json
from math import (acos, atan2, copysign, cos, degrees, radians, fsum, hypot, isclose,
                  sin, sqrt, tau)
from pathlib import Path
from statistics import median


def check(actual, expected):
    if not isclose(actual, expected, abs_tol=1e-9, rel_tol=0):
        raise ValueError(f'{actual} differs from {expected}')


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b, strict=True))


def solve(design, rows):
    """Householder QR on the weighted, augmented matrix."""
    a = [[v/r['sigma_mas'] for v in x + [r['al_mas']]]
         for x, r in zip(design, rows, strict=True)]
    n = len(design[0])
    for k in range(n):
        tail = a[k:]
        v = [row[k] for row in tail]
        v[0] += copysign(hypot(*v), v[0])
        scale = 2/dot(v, v)
        for j in range(k, n+1):
            factor = scale*dot(v, (row[j] for row in tail))
            for row, u in zip(tail, v):
                row[j] -= factor*u
    beta = [0.0]*n
    for i in reversed(range(n)):
        beta[i] = (a[i][-1]-dot(a[i][i+1:n], beta[i+1:]))/a[i][i]
    return beta


def regroup(row, floor, sigma, passes):
    samples = row['agis_ccds']
    for _ in range(passes):
        center = median(v[1] for v in samples)
        mad = median(abs(v[1]-center) for v in samples)
        if mad:
            samples = [v for v in samples if abs(v[1]-center) <= sigma*1.4826*mad]
    t, y, err, angle = zip(*samples)
    w = [1/s**2 for s in err]
    total = fsum(w)
    def mean(values):
        return fsum(a*b for a, b in zip(w, values, strict=True))/total
    theta = atan2(mean(sin(radians(x)) for x in angle),
                  mean(cos(radians(x)) for x in angle))
    return dict(day=mean(map(int, t))/86400e9, al_mas=mean(y), scan_rad=theta,
                sigma_mas=sqrt(1/total+floor**2), n_ccd=len(samples),
                parallax_factor=row['parallax_factor'])


def conditional_fit(rows, orbit, reference_day):
    p, e, m = (orbit[k] for k in ('p', 'e', 'phase'))
    design = []
    for row in rows:
        t = row['day'] - reference_day
        east, north = sin(row['scan_rad']), cos(row['scan_rad'])
        mean = m + tau*t/p
        E = mean
        for _ in range(10):
            E -= (E-e*sin(E)-mean)/(1-e*cos(E))
        x, z = cos(E)-e, sqrt(1-e*e)*sin(E)
        design.append([east, north, east*t/365.25, north*t/365.25,
                       row['parallax_factor'], north*x, east*x, north*z, east*z])
    beta = solve(design, rows)
    pred = [dot(x, beta) for x in design]
    residuals = [(r['al_mas']-y)/r['sigma_mas'] for r, y in zip(rows, pred, strict=True)]
    chi = dot(residuals, residuals)
    check(chi, orbit['chi2'])
    return beta, pred, chi


def verify_clipping(data):
    rows = data['transits']
    floor = data['error_floor_mas']
    for row in rows:
        for key, value in regroup(row, floor, 0, 0).items():
            check(value, row[key])
    for case, (sigma, passes) in zip(data['clipping'], [(5, 1), (3, 1), (3, 2)], strict=True):
        check(case['sigma'], sigma)
        check(case['passes'], passes)
        clipped = [regroup(r, floor, sigma, passes) for r in rows]
        check(len(clipped), case['transits'])
        check(len(clipped)-12, case['dof'])
        check(sum(r['n_ccd'] for r in clipped), case['n_ccd'])
        check(sum(r['n_ccd'] != c['n_ccd'] for r, c in zip(rows, clipped)), case['changed'])
        a, b = [conditional_fit(clipped, case[name], data['reference_day'])[2]
                for name in ('short', 'long')]
        check(b-a, case['delta_chi2'])
        print(f"{sigma}σ × {passes}   {case['n_ccd']} CCDs   χ² {a:.3f}, {b:.3f}   Δχ² {b-a:+.3f}")


def fit(data, name):
    rows = data['transits']
    orbit = data['solutions'][name]
    p, e, m = (orbit[k] for k in ('p', 'e', 'phase'))
    beta, pred, chi = conditional_fit(rows, orbit, data['reference_day'])
    for v, ref in zip(beta, orbit['coefficients'], strict=True):
        check(v, ref)
    for row, y in zip(rows, pred, strict=True):
        check(y, row[name]['predicted_mas'])
        check(row['al_mas']-y, row[name]['residual_mas'])
    parallax, A, B, F, G = beta[4:]
    # The two norms equal a0 times (1 + cos i) and (1 - cos i).
    a0 = (hypot(A+G, B-F) + hypot(A-G, B+F))/2
    inc = acos((A*G-B*F)/a0**2)
    au = a0/(parallax-data['tentative_bias_mas'])
    f = au**3/(p/365.25)**2
    lo, hi = 0., 20.
    for _ in range(80):
        mass = (lo+hi)/2
        if mass**3 < f*(mass+data['primary_mass_solar'])**2:
            lo = mass
        else:
            hi = mass
    K = tau*1731.45684*au*sin(inc)/(p*sqrt(1-e*e))
    for key, value in dict(chi2=chi, plx=parallax, a0=a0, inc=degrees(inc),
                           mass=mass, K=K).items():
        check(value, orbit[key])
    # Ascending node ambiguity swaps the signs but preserves extrema times.
    omega = (atan2(B-F, A+G)-atan2(B+F, A-G))/2
    phases = []
    for nu in (-omega, tau/2-omega):
        E = atan2(sqrt(1-e*e)*sin(nu), e+cos(nu))
        phases.append(((E-e*sin(E)-m)/tau) % 1)
    for v, ref in zip(sorted(phases), orbit['rv_extrema_phase'], strict=True):
        check(v, ref)
    print(f'{p:,.2f} d   chi² {chi:.3f}   M₂ {mass:.3f} M☉   K₁ {K:.2f} km/s')
    if name == 'short':
        def velocity(mean):
            E = mean
            for _ in range(8):
                E -= (E-e*sin(E)-mean)/(1-e*cos(E))
            return cos(atan2(sqrt(1-e*e)*sin(E), cos(E)-e)+omega)

        for gap, expected in [(21, 0.55), (28, 0.96)]:
            # The constant e*cos(omega) cancels in a velocity range.
            spans = []
            for j in range(20000):
                v = [velocity(tau*(j/20000+i*gap/p)) for i in range(3)]
                spans.append(max(v)-min(v))
            check(round(min(spans), 2), expected)
            print(f'{gap} d gaps, minimum sampled span {min(spans):.3f} K₁')
    return pred, chi, mass, K


def main():
    data = json.loads(Path(__file__).with_name('results.json').read_text(encoding='utf8'))
    rows = data['transits']
    check(len(rows), 70)
    check(len({r['transit_id'] for r in rows}), 70)
    check(sum(r['n_ccd'] for r in rows), 618)
    verify_clipping(data)
    short, a, m1, k1 = fit(data, 'short')
    long, b, m2, k2 = fit(data, 'long')
    diff = [abs(x-y) for x, y in zip(short, long)]
    errors = [r['sigma_mas'] for r in rows]
    count = sum(d <= s for d, s in zip(diff, errors))
    for key, value in dict(delta_chi2=b-a, within_one_sigma=count,
                           median_difference_mas=median(diff),
                           median_error_mas=median(errors)).items():
        check(value, data['summary'][key])
    for value, expected in zip([a, b, b-a, count, median(diff), median(errors), m1, m2],
                               [54.521, 54.911, .391, 63, .041, .083, 2.553, .188]):
        check(round(value, 3), expected)
    check(round(k1, 2), 33.38)
    check(round(k2, 2), 1.93)
    print(f'Δχ² {b-a:.3f}   {count}/70 within 1σ   median |Δ| {median(diff):.3f} mas'
          f'   median σ {median(errors):.3f} mas')


if __name__ == '__main__':
    main()
