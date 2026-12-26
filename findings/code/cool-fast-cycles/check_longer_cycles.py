"""check_longer_cycles.py: does the light repeat only after two listed periods?
Run: uv run --with numpy,pandas python check_longer_cycles.py (about a minute; reads epochs_1.csv and epochs_2.csv)
For each star: waves at the listed frequency f and at 2f are fitted first (own size and moment in each band), and one at 3f.
Then waves at f/2 and 3f/2 are added, with one shape for all bands. The gain in chi-square is compared with the gain at 10,000 random places.
Four stars show or may show a double cycle; for the other 12 a test wave at half the frequency, half as big as the main one, is planted
in the real data at 200 random places to see how often it would have been found (gain above the level that 0.1% of random places reach)."""
import numpy as np
import pandas as pd

STARS = {'J1112+3943': (2500.934, 2), 'J0749+7032': (463.9533, 2), 'J0125+1811': (2240.594, 2), 'J0634-1330': (1427.2525, 2)}
OTHERS = {'J1403+3308': 357.19686, 'J1305+4712': 396.52731, 'J0951+0548': 398.04871, 'J1222+3023': 581.98380, 'J1419+1103': 1066.9962, 'J0341+1908': 1402.6574,
          'J1023+3319': 1567.4165, 'J0834-0401': 1772.0848, 'J1133+2402': 2190.593, 'J0314+5439': 2663.645, 'J0445+0151': 3111.931, 'J1131+2421': 3270.265}
D = pd.concat([pd.read_csv('epochs_1.csv'), pd.read_csv('epochs_2.csv')]).assign(set='')


def basis(t, F):
    a = 2 * np.pi * np.outer(t, F)
    return np.hstack([np.cos(a), np.sin(a)])


class Base:
    """the data after the known waves have been taken out"""
    def __init__(self, sets, f):
        self.t = np.concatenate([s[1] for s in sets])
        m = np.concatenate([s[2] for s in sets])
        self.w = np.concatenate([1 / s[3] for s in sets])
        n = np.repeat(np.arange(len(sets)), [len(s[1]) for s in sets])
        c = np.array([s[0] for s in sets])[n]
        X = [(n[:, None] == np.arange(len(sets))).astype(float)] + [basis(self.t, [f, 2 * f]) * (c == b)[:, None] for b in np.unique(c)] + [basis(self.t, [3 * f])]
        self.Q = np.linalg.qr(np.hstack(X) * self.w[:, None])[0]
        y = m * self.w
        self.y = y - self.Q @ (self.Q.T @ y)
        self.chi, self.r, self.h = self.y @ self.y, self.y / self.w, np.sum(self.Q ** 2, 1)

    def gain(self, F, plant=None):
        Z = basis(self.t, F) * self.w[:, None]
        Z -= self.Q @ (self.Q.T @ Z)
        y = self.y
        if plant is not None:   # a test wave added to the data
            y = y + plant * self.w - self.Q @ (self.Q.T @ (plant * self.w))
        b = Z.T @ y
        return b @ np.linalg.solve(Z.T @ Z, b)


def load(star, P, bands='Ggr'):
    f, S = 86400 / P, []
    for (b, _), g in D[(D.star == star) & D.band.isin(list(bands))].groupby(['band', 'set']):
        if len(g) < 15:
            continue
        t, m, e = g.mjd_tdb.to_numpy(float) - 58600, g.mag.to_numpy(float), np.maximum(g.err.to_numpy(float), 5e-4)
        k = np.abs(m - np.median(m)) < 5 * 1.4826 * np.median(np.abs(m - np.median(m)))
        S.append([b, t[k], m[k], e[k], e[k]])
    for it in range(4):   # extra scatter of each set from what the fit leaves over; points beyond 5 sigma dropped
        B, j, N = Base([s[:4] for s in S], f), 0, []
        for b, t, m, e, e0 in S:
            r, h = B.r[j:j + len(t)], B.h[j:j + len(t)]
            j += len(t)
            x = r / np.sqrt(np.maximum(1 - h, .05))
            v = np.r_[0, np.geomspace(1e-9, (3 * x.std()) ** 2, 200)]
            s = v[np.argmin([np.sum(np.log(e0 ** 2 + q) + x ** 2 / (e0 ** 2 + q)) for q in v])]
            e = np.sqrt(e0 ** 2 + s) if s > 0 else e0 * min(1, np.sqrt(np.mean((x / e0) ** 2)))
            k = np.abs(r) < 5 * e
            N.append([b, t[k], m[k], e[k], e0[k]])
        S = N
        T = max(s[1].max() for s in S) - min(s[1].min() for s in S)   # the period is refined on the known waves
        F = f + np.linspace(-.3, .3, 41) / T
        f = F[np.argmin([Base([s[:4] for s in S], x).chi for x in F])]
    return [s[:4] for s in S], f, T


def places(n, f, T, rng, N):
    """random basic frequencies near f/n, away from it and its one-day copies"""
    o = []
    while len(o) < N:
        x = f / n * np.exp(rng.uniform(-.5, .5))
        near = min(abs(x - f / n - k * q) for k in range(-3, 4) for q in (1, 1.00274))
        if near > max(2 / T, min(.02, .005 * x)):
            o.append(x)
    return o


for star, (P, n) in STARS.items():
    S, f, T = load(star, P)
    extra = (lambda x: [x, x + f]) if n == 2 else (lambda x: [x, x + f / 3, x + f, x + 4 * f / 3])
    out = []
    for name, sets, N in (('all', S, 10000), ('Gaia alone', [s for s in S if s[0] == 'G'], 1000), ('ZTF alone', [s for s in S if s[0] != 'G'], 1000)):
        B, rng = Base(sets, f), np.random.default_rng(1)
        g = B.gain(extra(f / n))
        r = np.array([B.gain(extra(x)) for x in places(n, f, T, rng, N)])
        out.append(f'{name}: gain {g:.0f}, 0.1% of random places reach {np.quantile(r, .999):.0f}, the best {r.max():.0f}, as good {np.sum(r >= g)} of {N}')
    print(f'{star}: listed {86400 / f:.4f} s, {n} of them = {n * 86400 / f:.3f} s = {n * 1440 / f:.4f} min |', ' | '.join(out), flush=True)

print('Other stars, all bands together:')
for star, P in OTHERS.items():
    S, f, T = load(star, P)
    B, rng = Base(S, f), np.random.default_rng(1)
    X = places(2, f, T, rng, 2000)
    g, r = B.gain([f / 2, 1.5 * f]), np.array([B.gain([x, x + f]) for x in X])
    t, m, w = [s for s in S if s[0] == 'G'][0][1:]
    A = np.hstack([np.ones((len(t), 1)), basis(t, [f])]) / w[:, None]
    size = np.hypot(*np.linalg.lstsq(A, m / w, rcond=None)[0][1:])   # main wave in Gaia
    line = np.quantile(r, .999)
    seen = np.mean([B.gain([x, x + f], size / 2 * np.cos(2 * np.pi * (x * B.t + rng.uniform()))) >= line for x in X[:200]])
    print(f'{star}: gain {g:.0f}, 0.1% of random places reach {line:.0f}, as good {np.sum(r >= g)} of 2000; a wave half as big as the main one would be found in {100 * seen:.0f}% of trials', flush=True)
