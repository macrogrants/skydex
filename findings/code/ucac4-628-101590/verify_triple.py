#!/usr/bin/env python3
"""Reproduce the UCAC4 628-101590 timing fit from TESS sector means."""
import json
import math
from pathlib import Path


def delay(t, orbit):
    """Opposite of the giant's line-of-sight displacement in light seconds."""
    p, e, w, tp, inc, k = orbit
    w = math.radians(w)
    mean = math.tau * (t - 936.875 - tp) / p  # J2017.5 in BTJD
    E = mean
    for _ in range(9):
        E -= (E - e * math.sin(E) - mean) / (1 - e * math.cos(E))
    b = math.sqrt(1 - e * e)
    a = k * p * 86400 * b / (math.tau * 299792.458)
    return -a * ((math.cos(E) - e) * math.sin(w) + b * math.sin(E) * math.cos(w))


def fit(rows, orbit):
    _, groups, _, t, y, sigma = zip(*rows)
    x = [(v - 2600) / 1000 for v in t]
    z = [delay(v, orbit) for v in t]

    def dot(a, b):
        return math.fsum(u * v / s**2 for u, v, s in zip(a, b, sigma))

    def subtract(a, b, scale):
        return [u - scale * v for u, v in zip(a, b)]

    # Weighted orthogonal projection removes an epoch and slope per family.
    basis = []

    def residual(a):
        for b in basis:
            a = subtract(a, b, dot(a, b) / dot(b, b))
        return a

    for group in sorted(set(groups)):
        mask = [int(g == group) for g in groups]
        basis.append(mask)
        basis.append(residual([m * v for m, v in zip(mask, x)]))
    obs, model = residual(y), residual(z)
    q = dot(obs, model) / dot(model, model)
    err = subtract(obs, model, q)
    curve = residual([v * v for v in x])
    drift = subtract(obs, curve, dot(obs, curve) / dot(curve, curve))
    return dict(q=round(q, 6), sigma_q=round(dot(model, model)**-0.5, 6),
                linear_chi2=round(dot(obs, obs), 4),
                quadratic_chi2=round(dot(drift, drift), 4),
                gaia_chi2=round(dot(err, err), 4), dof=len(t)-len(basis)-1,
                corrected_oc_s=[round(q*v+r, 3) for v, r in zip(z, err)],
                predicted_s=[round(q*v, 3) for v in z])


def calculate(data):
    rows, orbit = data['timings'], data['orbit']
    result = {'joint': fit(rows, orbit)}
    for g, name in enumerate(('primary', 'secondary')):
        result[name] = fit([r for r in rows if r[1] == g], orbit)
    result['omit_season_q'] = [
        fit([r for r in rows if r[0] not in season], orbit)['q']
        for season in data['seasons']]
    return result


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('results.json').read_text(encoding='utf8'))
    result = calculate(data)
    if result != data['expected']:
        raise SystemExit('Timing results differ from reference values')
    for name in ('primary', 'secondary', 'joint'):
        r = result[name]
        if not (r['q'] > 0 and r['gaia_chi2'] < r['quadratic_chi2'] < r['linear_chi2']):
            raise SystemExit('Failed timing comparison')
        print(name, 'q', r['q'], 'chi2', r['gaia_chi2'], 'dof', r['dof'])
    print('All reference values match.')
