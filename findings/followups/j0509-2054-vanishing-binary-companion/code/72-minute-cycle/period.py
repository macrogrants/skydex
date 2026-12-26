"""Recomputes the numbers of this follow-up from measurements.csv (numpy only, about five minutes) and writes numbers.json.
Optional argument: number of shuffles (default 200). With any other number the results are printed and numbers.json is left alone."""
import csv, json, sys, numpy as np
M = int(sys.argv[1]) if len(sys.argv) > 1 else 200
R = list(csv.DictReader(open('measurements.csv')))
OFF = 2458029.0          # 2 October 2017, between the last bright night and the first empty one in ATLAS
rng = np.random.default_rng(20261224); out = {}

def get(survey, after=False):
    q = [r for r in R if r['survey'] == survey and (float(r['bjd_tdb']) > OFF) == after]
    t = np.array([float(r['bjd_tdb']) for r in q]); y = np.array([float(r['flux']) for r in q]); g = np.array([r['band'] + r['group'] for r in q])
    if survey != 'WISE pair':                      # flux as a fraction of the mean of its band
        for b in np.unique(g): y[g == b] /= y[g == b].mean()
    return t, y, g

def centre(A, g):                                  # one free constant per band (WISE: per visit)
    A = A.copy()
    for b in np.unique(g): A[..., g == b] -= A[..., g == b].mean(-1, keepdims=True)
    return A

def scan(t, y, g, f):                              # share of the variance taken by one sine wave; y may hold many rows
    Y = centre(np.atleast_2d(y), g); V = (Y ** 2).sum(1); P = np.empty((len(f), len(Y)), np.float32); t = t - t.mean()
    for a in range(0, len(f), 8000):
        x = 2 * np.pi * np.outer(f[a:a + 8000], t); S, C = centre(np.sin(x), g), centre(np.cos(x), g)
        ss, cc, sc = (S * S).sum(1), (C * C).sum(1), (S * C).sum(1); u, v = S @ Y.T, C @ Y.T
        P[a:a + 8000] = ((cc[:, None] * u * u - 2 * sc[:, None] * u * v + ss[:, None] * v * v) / (ss * cc - sc * sc + 1e-12)[:, None]) / V
    return P

def shuffled(y, g, n):
    Z = np.tile(y, (n, 1))
    for b in np.unique(g):
        i = np.flatnonzero(g == b)
        for k in range(n): Z[k, i] = y[rng.permutation(i)]
    return Z

def design(t, g, f, harmonics):
    return np.column_stack([(g == b) * 1. for b in np.unique(g)] + [h(2 * np.pi * k * f * (t - 2456800)) for k in harmonics for h in (np.cos, np.sin)])

def fit(t, y, g, f, harmonics):
    A = design(t, g, f, harmonics); c, *_ = np.linalg.lstsq(A, y, rcond=None); return y - A @ c, c[len(np.unique(g)):]

print(f'1. Each survey searched alone, 12 minutes to 10 hours, one sine wave, {M} shuffles')
for s in ('Gaia', 'Pan-STARRS', 'WISE pair', 'ATLAS'):
    t, y, g = get(s); f = np.arange(2.4, 120, 1 / (6 * np.ptp(t))); best = np.zeros(M); P0 = np.empty(len(f), np.float32); Z = np.vstack([y, shuffled(y, g, M)])
    for a in range(0, len(f), 40000):
        P = scan(t, Z, g, f[a:a + 40000]); P0[a:a + 40000] = P[:, 0]; best = np.maximum(best, P[:, 1:].max(0)) if M else best
    top = []
    for i in np.argsort(-P0):
        if all(abs(f[i] - q[0]) > .004 for q in top): top.append((f[i], P0[i]))   # .004 keeps half-yearly neighbours apart
        if len(top) == 5: break
    out[s] = dict(points=len(t), period_min=round(float(1440 / top[0][0]), 4), share=round(float(top[0][1]), 3), next_peaks=[[round(float(1440 / a), 4), round(float(b), 3)] for a, b in top[1:]], best_shuffle=round(float(best.max()), 3) if M else None)
    print('  ', s, out[s])

print('2. All surveys together')
N5 = ('Gaia', 'Pan-STARRS', 'DECam', 'WISE pair', 'ATLAS'); S = [get(s) for s in N5]; w = [1 / fit(t, y, g, 19.92102, (1,))[0].std() for t, y, g in S]
def total(f, D): return sum(((k * fit(t, y, g, f, (1,))[0]) ** 2).sum() for k, (t, y, g) in zip(w, D))
def best_f(D, half, step, f0=19.92102): F = np.arange(f0 - half, f0 + half, step); return F[int(np.argmin([total(x, D) for x in F]))]
f0 = best_f(S, 4e-4, 5e-6); f0 = best_f(S, 1e-5, 5e-7, f0); boot = []
for _ in range(60):
    D = []
    for t, y, g in S:
        r, _c = fit(t, y, g, f0, (1,)); D.append((t, y - r + rng.permutation(r), g))
    boot.append(best_f(D, 1.2e-4, 3e-6, f0))
out['together'] = dict(points=sum(len(q[0]) for q in S), period_min=round(float(1440 / f0), 5), error_min=round(float(1440 / f0 ** 2 * np.std(boot)), 5)); print('  ', out['together'])

print('   Best period of each survey near that value, with its own error (200 residual shuffles)')
rng2 = np.random.default_rng(3)
def near(t, y, g, f, half, n=41):                  # three finer and finer grids around f
    for _ in range(3):
        F = np.linspace(f - half, f + half, n); f = F[int(np.argmin([(fit(t, y, g, x, (1,))[0] ** 2).sum() for x in F]))]; half /= 15
    return f
for s, (t, y, g) in zip(N5, S):
    h = .35 / np.ptp(t); f1 = near(t, y, g, f0, h, 81); r, _c = fit(t, y, g, f1, (1,)); b = [near(t, y - r + rng2.permutation(r), g, f1, h) for _ in range(200)]
    out[s + ', own period'] = dict(period_min=round(float(1440 / f1), 5), error_min=round(float(1440 / f1 ** 2 * np.std(b)), 5)); print('  ', s, out[s + ', own period'])

c2 = sum(((out[s + ', own period']['period_min'] - 1440 / f0) / out[s + ', own period']['error_min']) ** 2 for s in N5); out['scatter_of_own_periods'] = round(float(np.sqrt(c2 / 4)), 1)
print('   They scatter by', out['scatter_of_own_periods'], 'times their own errors, so the error of the joint period is multiplied by that:', out['together']['period_min'], '+/-', round(out['together']['error_min'] * out['scatter_of_own_periods'], 5))

print('3. The wave in each survey at that period; phase of maximum in cycles')
for s, after in (('Gaia', 0), ('Pan-STARRS', 0), ('DECam', 0), ('ATLAS', 0), ('WISE pair', 0), ('WISE pair', 1), ('Gaia partner', 0)):
    t, y, g = get(s, bool(after)); r, c = fit(t, y, g, f0, (1,)); A = np.hypot(*c); e = r.std() * np.sqrt(2 / len(t)); k = s + (' after the switch-off' if after else '')
    z = [np.hypot(*fit(t, q, g, f0, (1,))[1]) for q in shuffled(y, g, 1000)]
    out[k + ', wave'] = dict(points=len(t), mean=round(float(y.mean()), 1), half_height=round(float(A), 3), error=round(float(e), 3), phase=round(float(np.arctan2(c[1], c[0]) / 2 / np.pi % 1), 3), phase_error=round(float(e / A / 2 / np.pi), 3), shuffles_as_strong_of_1000=int(np.sum(np.array(z) >= A))); print('  ', k, out[k + ', wave'])

print('4. Do alternate cycles differ? Waves of 144.57 min fitted beside the 72.29-min wave (size relative to it)')
T = np.concatenate([q[0] for q in S]); Y = np.concatenate([q[1] / (1 if s != 'WISE pair' else q[1].mean()) for q, s in zip(S, N5)]); G = np.concatenate([np.char.add(q[2].astype(str), str(i)) for i, q in enumerate(S)])
r, c = fit(T, Y, G, f0 / 2, (1, 2, 3, 4)); a = np.hypot(c[::2], c[1::2]); out['alternate'] = dict(relative_size=[round(float(x / a[1]), 2) for x in a], error=round(float(r.std() * np.sqrt(2 / len(T)) / a[1]), 2)); print('  ', out['alternate'])
if M == 200: json.dump(out, open('numbers.json', 'w'), indent=1)
