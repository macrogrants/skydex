"""Does the cycle keep perfect time? From measurements.csv (numpy only, under a minute).
The time of maximum is measured in blocks (a gap of more than 20 days starts a new one, at least 6 points). A constant period puts the blocks on a straight line;
a steadily changing period puts them on a parabola. Extra wander from block to block is fitted in both cases."""
import csv, numpy as np
P, T0, OFF = 72.2855, 2456800.0, 2458029.0; rng = np.random.default_rng(1)
R = list(csv.DictReader(open('measurements.csv'))); rows = []
for s in ('Gaia', 'Pan-STARRS', 'DECam', 'WISE pair', 'ATLAS'):
    q = [r for r in R if r['survey'] == s and float(r['bjd_tdb']) < OFF]; t = np.array([float(r['bjd_tdb']) for r in q]); y = np.array([float(r['flux']) for r in q]); g = np.array([r['band'] + r['group'] for r in q])
    if s != 'WISE pair':
        for b in np.unique(g): y[g == b] /= y[g == b].mean()
    x = 2 * np.pi * (t - T0) * 1440 / P; A = np.column_stack([(g == b) * 1. for b in np.unique(g)] + [np.cos(x), np.sin(x)]); c = np.linalg.lstsq(A, y, rcond=None)[0]; h = np.hypot(*c[-2:])
    rows += [(a, b, d, s) for a, b, d in zip(t, (y - A[:, :-2] @ c[:-2]) / h, np.full(len(t), h / (y - A @ c).std()))]          # each survey scaled to a wave of height 1
rows.sort(); t, y, w = (np.array([r[i] for r in rows]) for i in range(3)); s = np.array([r[3] for r in rows])

def blocks(k):
    B = []; i = np.flatnonzero(k)
    for b in np.split(i, np.flatnonzero(np.diff(t[i]) > 20) + 1):
        if len(b) < 6: continue
        x = 2 * np.pi * (t[b] - T0) * 1440 / P; A = np.column_stack([np.cos(x), np.sin(x)]) * w[b, None]; C = np.linalg.inv(A.T @ A); a = C @ (A.T @ (y[b] * w[b])); u = np.array([-a[1], a[0]]) / (a @ a) / 2 / np.pi; e = np.sqrt(u @ C @ u)
        if e < .08: B.append((t[b].mean(), len(b), np.arctan2(a[1], a[0]) / 2 / np.pi, e))
    return np.array(B)

def fit(x, p, e, degree):
    A = np.vander(x, degree + 1); best = None
    for j in np.linspace(0, .15, 31):                 # extra wander, in cycles
        v = e ** 2 + j ** 2; N = A.T @ (A / v[:, None]); c = np.linalg.solve(N, A.T @ (p / v)); L = ((p - A @ c) ** 2 / v + np.log(v)).sum()
        if best is None or L < best[0]: best = (L, j, c, np.sqrt(np.linalg.inv(N)[0, 0]))
    return best

UNIT = 2 / 1e6 * (P / 1440) ** 2 * 365.25 * 86400     # curvature in cycles per (1000 days)^2 -> seconds a year
for name, k in (('all surveys', s != ''), ('WISE alone', s == 'WISE pair'), ('all but WISE', s != 'WISE pair'), ('all but ATLAS', s != 'ATLAS'), ('all but Pan-STARRS', s != 'Pan-STARRS'), ('without 2010 and 2011', t > 2456000)):
    B = blocks(k); x, n, p, e = B.T; x = (x - T0) / 1000; a, b = fit(x, p, e, 1), fit(x, p, e, 2)
    print(f'{name}: {len(B)} blocks; period changes by {b[2][0] * UNIT:.4f} +/- {b[3] * UNIT:.4f} seconds a year ({abs(b[2][0]) / b[3]:.1f} sigma); better by {a[0] - b[0]:.1f} in -2 ln(likelihood); wander fitted {a[1]:.3f} (constant), {b[1]:.3f} (changing)')
    if name == 'all surveys':
        line = np.vander(x, 2) @ a[2]; r = p - line; m = 0
        print('   block centre (BJD), points, phase of maximum about the constant period, error'); [print(f'   {z[0]:.0f} {int(z[1]):4d} {q:+.3f} {z[3]:.3f}') for z, q in zip(B, r)]
        for _ in range(1000): i = rng.permutation(len(r)); m += fit(x, line + r[i], e[i], 1)[0] - fit(x, line + r[i], e[i], 2)[0] >= a[0] - b[0]
        print(f'   blocks put in random order 1,000 times: as good {m} times; largest offset {abs(r).max():.2f} cycle')
