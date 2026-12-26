"""check_longer_cycles.py: does the light repeat only after two or three listed periods?
Run: uv run --with numpy,pandas python check_longer_cycles.py (about ten seconds; reads longer_cycles_epochs.csv)
For each star: waves at the listed frequency f and at 2f are fitted first (own size and moment in each band), and one at 3f.
Then waves at the frequencies in between are added, with one shape for all bands: f/2 and 3f/2 (two periods),
or f/3, 2f/3, 4f/3 and 5f/3 (three periods). The gain in chi-square is compared with the gain at 2,000 random places."""
import numpy as np
import pandas as pd

STARS = {'J0006+0755': (7989.342, 3), 'J2314-0642': (14542.38, 3), 'J1446+2826': (2633.688, 2), 'J1133+7906': (125589.6, 2), 'J1754+3846': (17003.1, 2), 'J1841+5249': (2419.9815, 2)}
D = pd.read_csv('longer_cycles_epochs.csv', dtype={'set': str}, keep_default_na=False)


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

    def gain(self, F):
        Z = basis(self.t, F) * self.w[:, None]
        Z -= self.Q @ (self.Q.T @ Z)
        b = Z.T @ self.y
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
    for name, sets, N in (('all', S, 2000), ('Gaia alone', [s for s in S if s[0] == 'G'], 1000), ('ZTF alone', [s for s in S if s[0] != 'G'], 1000)):
        B, rng = Base(sets, f), np.random.default_rng(1)
        g = B.gain(extra(f / n))
        r = np.array([B.gain(extra(x)) for x in places(n, f, T, rng, N)])
        out.append(f'{name}: gain {g:.0f}, 0.1% of random places reach {np.quantile(r, .999):.0f}, as good {np.sum(r >= g)} of {N}')
    print(f'{star}: listed {86400 / f:.4f} s, {n} of them = {n * 86400 / f:.3f} s = {n * 1440 / f:.4f} min |', ' | '.join(out), flush=True)
