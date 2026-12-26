"""WDJ0803+1229: a 26.647-minute cycle with opposite sense in blue and red light. Reads j0803+1229_epochs.csv
(ZTF; Gaia G; ATLAS difference brightness divided by the star's mean brightness; barycentric times, magnitudes minus the mean of each set).
The period was found in ZTF g and r. ZTF i and ATLAS were not used to find it.
Run: uv run --with numpy --with pandas python check_j0803.py (about ten seconds)"""
import numpy as np, pandas as pd
D = pd.read_csv('j0803+1229_epochs.csv'); F = 54.03896; rng = np.random.default_rng(1); S = {}


def fit(d, f):
    """one wave at f cycles a day, own level per set: gain in chi-square, size, phase of the faintest moment, error of the size"""
    t, m, e = d[0], d[1], d[2]; O = d[3]; a = 2 * np.pi * f * t; X = np.c_[O, np.cos(a), np.sin(a)] / e[:, None]; C = np.linalg.inv(X.T @ X); c = C @ (X.T @ (m / e)); v = c[-2:]
    return v @ np.linalg.inv(C[-2:, -2:]) @ v, np.hypot(*v), np.arctan2(v[1], v[0]) / 2 / np.pi % 1, np.sqrt((C[-2, -2] + C[-1, -1]) / 2), m - (X @ c) * e


for b, g in D.groupby('band', sort=False):
    O = (g['set'].to_numpy()[:, None] == np.unique(g['set'])).astype(float); d = [g.mjd_tdb.to_numpy() - 58600, g.mag_change.to_numpy(), g.err.to_numpy(), O]
    for _ in range(3): d[2] = d[2] * np.sqrt(np.mean((fit(d, F)[4] / d[2]) ** 2))   # errors scaled to the scatter that is left
    S[b] = d; G, A, p, e, _ = fit(d, F); r = np.array([fit(d, x)[0] for x in rng.uniform(5, 150, 1000)]); s = []
    for _ in range(300): i = rng.permutation(len(d[0])); q = fit([d[0], d[1][i], d[2][i], O], F); s.append(q[1] ** 2 / 2)
    e = max(e, np.sqrt(np.mean(s))); print(f'{b:8s}{len(g):5d} points: size {1000 * A:5.1f} +- {1000 * e:.1f} thousandths of a magnitude ({A / e:.1f} sigma), faintest at {p:.3f} +- {e / A / 2 / np.pi:.3f} of the cycle; gain {G:.1f}, {np.sum(r >= G)} of 1,000 random periods as good')
use = [S[b] for b in S if b not in ('Gaia G', 'ATLAS c')]; J = lambda f: sum(fit(d, f)[0] for d in use); w = np.linspace(-2e-4, 2e-4, 81); y = np.array([J(F + x) for x in w]); i = y.argmax(); a = np.polyfit(w[i - 8:i + 9] - w[i], y[i - 8:i + 9], 2); f = F + w[i] - a[1] / 2 / a[0]
print(f'ZTF g, r, i and ATLAS o together: {f:.6f} cycles a day = {1440 / f:.5f} +- {1440 / f ** 2 / np.sqrt(-a[0]):.5f} min, gain {y.max():.0f}; best period one cycle a day away: gain {max(J(f + k * q + x) for k in (-1, 1) for q in (1, 1.00274) for x in w[::4]):.0f}')
