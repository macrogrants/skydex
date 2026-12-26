"""ESA's scan-angle test on 220 real binaries, and on the same binaries turning the other way. Needs numpy. Writes filter_strength.csv.
usage: python filter_test.py"""
import csv
import numpy as np

LIMIT = 5                                    # ESA drops orbits shorter than one year at 5 or more (Arenou et al. 2026)
stars = list(csv.DictReader(open('stars.csv')))
visits = np.vstack([np.loadtxt(f, delimiter=',', skiprows=1) for f in ('visits_missing.csv', 'visits_comparison.csv')])


def fit(columns, y, err):
    """weighted linear fit: values, covariance, chi2 per degree of freedom"""
    q, r = np.linalg.qr(columns / err[:, None])
    x = np.linalg.solve(r, q.T @ (y / err)); inv = np.linalg.inv(r)
    return x, inv @ inv.T, (((y - columns @ x) / err) ** 2).sum() / (len(y) - columns.shape[1])


def strength(day, scan, plx, y, err, constant):
    """size of the cos 3 psi, sin 3 psi signal over its error, fitted together with position, motion and parallax (their Eq. 14)"""
    s, c, yr = np.sin(scan), np.cos(scan), day / 365.25
    cols = ([np.ones(len(y))] if constant else []) + [s, c, plx, s * yr, c * yr, np.cos(3 * scan), np.sin(3 * scan)]
    x, cov, chi2 = fit(np.column_stack(cols), y, err)
    v = x[-2:]; size = np.hypot(*v); u = v / size
    return size / np.sqrt(u @ cov[-2:, -2:] @ u * max(chi2, 1))


def mirror(p):
    """the same orbit seen in a mirror (inclination i becomes 180 - i), from the Thiele-Innes numbers A, B, F, G"""
    a, b, f, g = p
    u, v = complex(a + g, b - f) / 2, complex(a - g, b + f) / 2      # anticlockwise and clockwise circular parts
    u, v = u / abs(u) * abs(v), v / abs(v) * abs(u)
    return np.array([u.real + v.real, u.imag + v.imag, v.imag - u.imag, u.real - v.real])


out = []
for z in stars:
    d = visits[visits[:, 0] == int(z['star'])]
    day, scan, plx, y, err = d[:, 1], np.radians(d[:, 2]), d[:, 3], d[:, 4], d[:, 5]
    e = float(z['eccentricity']); m = 2 * np.pi * day / float(z['period_d']) - float(z['phase_rad']); k = m + e * np.sin(m)
    for _ in range(50):
        k -= (k - e * np.sin(k) - m) / (1 - e * np.cos(k))
    s, c, yr, xx, yy = np.sin(scan), np.cos(scan), day / 365.25, np.cos(k) - e, np.sqrt(1 - e * e) * np.sin(k)
    orbit = np.column_stack([xx * c, xx * s, yy * c, yy * s])
    p = fit(np.column_stack([s, c, plx, s * yr, c * yr, orbit]), y, err)[0][5:]
    turned = y - orbit @ p + orbit @ mirror(p); rest = y - orbit @ p
    out.append([strength(day, scan, plx, q, err, constant) for constant in (True, False) for q in (y, turned, rest)])
out = np.array(out); group = np.array([z['group'] for z in stars])
with open('filter_strength.csv', 'w') as f:
    f.write('star,group,strength,strength_mirror,strength_orbit_removed\n')
    for z, o in zip(stars, out):
        f.write(f"{z['star']},{z['group']},{o[0]:.2f},{o[1]:.2f},{o[2]:.2f}\n")
for name, o in (("ESA's formula", out[:, :3]), ('without its constant term (the version fixed before the look)', out[:, 3:])):
    print(name)
    for g in ('missing', 'neighbour', 'listed'):
        own, mir, rest = o[group == g].T
        print(f'  {g:10s} {len(own):3d} stars: {(own >= LIMIT).sum():2d} at the limit or above; turned the other way {(mir >= LIMIT).sum():2d}; '
              f'only as they are {((own >= LIMIT) & (mir < LIMIT)).sum():2d}, only turned the other way {((own < LIMIT) & (mir >= LIMIT)).sum():2d}; orbit taken out {(rest >= LIMIT).sum()}')
