#!/usr/bin/env python3
"""Refit Gaia along-scan positions and velocities for TIC 367881745.

Times are days from J2017.5, angles in the orbit records are degrees.
The joint solution is supplied for propagation only. The mass profile,
bootstrap, light constraints and uncertainty on the joint ratio are external.
"""
from datetime import date
import json
from math import acos, atan2, cos, degrees, hypot, log, radians, sin, sqrt, tau
from pathlib import Path


def xy(t, period, e, peri):
    mean = tau * ((t - peri) / period % 1)
    E = mean
    for _ in range(15):
        step = (E - e*sin(E) - mean) / (1 - e*cos(E))
        E -= step
        if abs(step) < 1e-13:
            break
    else:
        raise ArithmeticError("Kepler equation did not converge")
    return cos(E) - e, sqrt(1 - e*e)*sin(E)


def linear(rows, values):
    """Small weighted least squares system, inputs already whitened."""
    cols = list(zip(*rows))
    def dot(x, y):
        return sum(a*b for a, b in zip(x, y))
    mat = [[dot(x, y) for y in cols] + [dot(x, values)] for x in cols]
    for i in range(len(cols)):
        k = max(range(i, len(cols)), key=lambda j: abs(mat[j][i]))
        mat[i], mat[k] = mat[k], mat[i]
        pivot = mat[i] = [x / mat[i][i] for x in mat[i]]
        for j, row in enumerate(mat):
            if j != i:
                mat[j] = [a - row[i]*b for a, b in zip(row, pivot)]
    coeff = [row[-1] for row in mat]
    return sum((v - dot(row, coeff))**2 for row, v in zip(rows, values)), coeff


def minimize(loss, start):
    """Three-dimensional Nelder-Mead search in period, e and phase."""
    simplex = [start] + [tuple(a + b for a, b in zip(start, delta))
                         for delta in [(80, 0, 0), (0, .06, 0), (0, 0, .05)]]
    points = [(loss(p), p) for p in simplex]
    for _ in range(350):
        points.sort()
        if points[-1][0] - points[0][0] < 1e-11:
            return points[0]
        center = [sum(c)/3 for c in zip(*(p for _, p in points[:3]))]
        def trial(scale):
            p = tuple(x + scale*(x - y) for x, y in zip(center, points[-1][1]))
            return loss(p), p
        reflected = trial(1)
        if reflected < points[0]:
            points[-1] = min(reflected, trial(2))
        elif reflected < points[2]:
            points[-1] = reflected
        else:
            contracted = trial(.5 if reflected < points[-1] else -.5)
            if contracted < min(reflected, points[-1]):
                points[-1] = contracted
            else:
                for j in range(1, 4):
                    p = tuple((x+y)/2 for x, y in zip(points[0][1], points[j][1]))
                    points[j] = loss(p), p
    raise ArithmeticError("Orbit search did not converge")


def refit(data, transits):
    times, base, obs = [], [], []
    for t, y, sigma, angle, factor in transits:
        err = hypot(sigma, data['esa']['astrometric_jitter'])
        s, c = sin(angle)/err, cos(angle)/err
        times.append(t)
        base.append([s, c, s*t/365, c*t/365, factor/err])
        obs.append(y/err)
    acceleration, _ = linear([b + [v*(t/365)**2 for v in b[:2]]
                              for b, t in zip(base, times)], obs)

    def design(p):
        period, e, phase = p
        rows = []
        for b, t in zip(base, times):
            x, y = xy(t, period, e, phase*period)
            s, c = b[:2]
            rows.append(b + [c*x, s*x, c*y, s*y])
        return rows

    def loss(p):
        return linear(design(p), obs)[0] if 50 <= p[0] <= 10000 and 0 <= p[1] < .85 else float('inf')

    # Circular frequency search independent of the catalogue period.
    seeds = [(12000/j, .01, 0) for j in range(2, 241)]
    best = sorted(seeds, key=loss)[:3]
    chi, p = min(minimize(loss, start) for start in best)
    rows = design(p)
    _, coeff = linear(rows, obs)
    residuals = [y - sum(a*b for a, b in zip(row, coeff))
                 for row, y in zip(rows, obs)]
    A, B, F, G = coeff[5:]
    l, r = hypot(A+G, B-F), hypot(A-G, B+F)
    omega = degrees(atan2(B-F, A+G) - atan2(B+F, A-G))/2
    n = len(times)
    bic = n*log(acceleration/chi) - 5*log(n)
    orbit = dict(period=p[0], eccentricity=p[1], t_periastron=p[0]*(p[2] % 1),
                 arg_periastron=omega, semi_major_axis=(l+r)/2,
                 inclination=degrees(acos((l-r)/(l+r))), parallax=coeff[4])
    return orbit, chi, bic, residuals


def shape(t, o):
    e, w = o['eccentricity'], radians(o['arg_periastron'])
    x, y = xy(t, o['period'], e, o['t_periastron'])
    return cos(atan2(y, x) + w) + e*cos(w)


def amplitude(o, bias):
    a = o['semi_major_axis'] / (o['parallax'] - bias)
    return tau*a*149597870.7*sin(radians(o['inclination'])) / (
        86400*o['period']*sqrt(1-o['eccentricity']**2))


def fit_rv(rows, o, dark):
    x, v, weights = zip(*[(shape(t, o), y, 1/s**2) for t, y, s in rows])
    def mean(values):
        return sum(a*w for a, w in zip(values, weights))/sum(weights)
    u, b = mean(x), mean(v)
    info = sum(w*(a-u)**2 for w, a in zip(weights, x))
    k = sum(w*(a-u)*(y-b) for a, y, w in zip(x, v, weights))/info
    gamma = b-k*u
    chi = sum(w*(y-gamma-k*a)**2 for a, y, w in zip(x, v, weights))
    signed = dark if k > 0 else -dark
    return k, 1/sqrt(info), chi, (b-signed*u, signed)


def velocity(t, model):
    orbit, (gamma, k) = model
    return gamma + k*shape(t, orbit)


def calculate(data):
    if (len(data['astrometry']), len(data['rv'])) != (76, 33):
        raise ValueError("Expected 76 transits and 33 velocities")
    esa, joint = data['esa'], data['joint']
    rows = data['astrometry']
    full = refit(data, rows)
    residuals = full[-1]
    worst = max(range(len(rows)), key=lambda i: abs(residuals[i]))
    # Both cuts use the original residuals, without iterative clipping.
    cuts = {'blind': [], 'drop_one': [worst],
            'clip_both': [i for i, z in enumerate(residuals) if abs(z) > 3]}
    if worst == 0 or len(cuts['clip_both']) != 2:
        raise ValueError("Unexpected transit residuals")
    t, prev = rows[worst][0], rows[worst-1][0]
    s, u = [hypot(rows[i][2], esa['astrometric_jitter']) for i in (worst, worst-1)]
    diff = s*residuals[worst] - u*residuals[worst-1]
    pair = dict(day=round(t, 3), sigma=round(residuals[worst], 2),
                minutes=round((t-prev)*1440, 1), difference_mas=round(diff, 2),
                difference_sigma=round(diff/hypot(s, u), 1))
    models = {'joint': (joint, (joint['gamma'], joint['K']))}
    bias = data['parallax_bias_mas']
    dark = amplitude(esa, bias)
    k, err, rv_chi, anchor = fit_rv(data['rv'], esa, dark)
    models['ESA'] = esa, anchor
    fits = {}
    for key, omitted in cuts.items():
        subset = [row for i, row in enumerate(rows) if i not in omitted]
        sky, chi, bic, _ = refit(data, subset) if omitted else full
        fits[key] = dict(n=len(subset), days=round(sky['period'], 1),
                         chi2=round(chi, 2), dof=len(subset)-12,
                         e=round(sky['eccentricity'], 3), a0_mas=round(sky['semi_major_axis'], 3),
                         delta_BIC=round(bic))
        # Use the same ephemeris precision for each sky solution.
        sky_k = round(amplitude(sky, bias), 5)
        table = {k: round(value, 2 if k == 't_periastron' else 5)
                 for k, value in sky.items()}
        models[key] = table, fit_rv(data['rv'], table, sky_k)[-1]
    forecasts = {}
    for day in data['dates']:
        t = (date.fromisoformat(day)-date(2000, 1, 1)).days - .5 + 2451545 - data['epoch_jd_tcb']
        forecasts[day] = {key: round(velocity(t, m), 2) for key, m in models.items()}
    return dict(fits=fits, transit_pair=pair, ESA_days=round(esa['period'], 1),
                ESA_dark_K=round(dark, 2), scaled_error=round(err*sqrt(rv_chi/31), 1),
                ESA_measured_K=round(k, 2), formal_error=round(err, 2), rv_chi2=round(rv_chi, 2),
                joint_ratio=round(joint['K_dark']/joint['K'], 3), forecast_kms=forecasts), models


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('results.json').read_text(encoding='utf-8'))
    result, _ = calculate(data)
    print(json.dumps(result, indent=2))
    if result != data.get('reference'):
        raise SystemExit('Mismatch against reference calculations')
    print('PASS | 76/75/74 transits, 33 velocities, two forecast dates | zero drift')
