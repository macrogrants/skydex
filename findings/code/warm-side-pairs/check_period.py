"""Period check from epochs.csv alone:  uv run --with numpy,pandas python check_period.py
Each survey is searched on its own (5 to 60 cycles per day); then one frequency and one phase are fitted to all, with a free amplitude in every band."""
import sys, numpy as np, pandas as pd
def design(t, f): x = 2 * np.pi * f * (t - 58000); return np.c_[np.ones(len(t)), np.cos(x), np.sin(x)]
def fit(x, f):
    X = design(x.bjd_tdb.values - 2400000.5, f); w = 1 / (x.err.values ** 2 + .01 ** 2); C = np.linalg.inv(X.T @ (X * w[:, None])); p = C @ (X.T @ (w * x.dmag.values)); r = x.dmag.values - X @ p; s2 = np.sum(w * r * r) / (len(x) - 3)
    return p, C * s2, s2
def gain(x, fs):
    t = x.bjd_tdb.values - 2458000.5; w = 1 / (x.err.values ** 2 + .01 ** 2); w /= w.sum(); y = x.dmag.values - np.sum(w * x.dmag.values); o = []; base = np.exp(2j * np.pi * np.outer(fs[:2000] - fs[0], t))   # evenly spaced trial frequencies: one table of phases, shifted block by block
    for k in range(0, len(fs), 2000):
        z = base[:len(fs) - k] * np.exp(2j * np.pi * fs[k] * t); c, s = z.real, z.imag; C, S, YC, YS = c @ w, s @ w, c @ (w * y), s @ (w * y); CC = c ** 2 @ w - C ** 2; SS = 1 - c ** 2 @ w - S ** 2; CS = (c * s) @ w - C * S; o.append((SS * YC ** 2 + CC * YS ** 2 - 2 * CS * YC * YS) / (CC * SS - CS ** 2) / np.sum(w * y * y))
    return -(len(x) - 3) * np.log1p(-np.concatenate(o))
for star, d in pd.read_csv('epochs.csv').groupby('star'):
    B = {k: x for k, x in d.groupby('band')}; print('\n' + star)
    S = {'Gaia': ['Gaia G'], 'ZTF': [b for b in ('ZTF g', 'ZTF r', 'ZTF i') if b in B]}
    fs = np.arange(5, 60, 1e-4); near = {}
    for s, bs in S.items():
        g = sum(gain(B[b], fs) for b in bs); f = fs[g.argmax()]; ff = np.arange(f - 2e-4, f + 2e-4, 2e-6); f = ff[sum(gain(B[b], ff) for b in bs).argmax()]; near[s] = f
        print(f'{s} alone: {f:.5f} per day, {1440 / f:.4f} min; gain {g.max():.0f}, best frequency more than 0.01 away {g[abs(fs - f) > .01].max():.0f}')
    ff = np.arange(near['Gaia'] - .008, near['Gaia'] + .008, 1e-6 * 4); tot = sum(gain(B[b], ff) for b in S['Gaia'] + S['ZTF']); f = ff[tot.argmax()]
    print(f'both: {f:.6f} per day, {1440 / f:.5f} min; next peak more than 0.0015 away lower by {tot.max() - tot[abs(ff - f) > .0015].max():.0f}')
    p = fit(B['Gaia G'], f)[0]; ref = np.arctan2(p[2], p[1]) / 2 / np.pi + .5
    for b, x in B.items():
        p, C, s2 = fit(x, f); A = np.hypot(p[1], p[2]); u = p[1:] / A; e = np.sqrt(u @ C[1:, 1:] @ u); ph = (np.arctan2(p[2], p[1]) / 2 / np.pi + .5 - ref + .5) % 1 - .5; print(f'{b:12s} n {len(x):4d}  half-range {A:.3f} +- {e:.3f} mag  maximum {ph:+.3f} +- {e / A / 2 / np.pi:.3f} cycle from Gaia')
    rng = np.random.default_rng(5); g, r = B['ZTF g'], B['ZTF r']; Q = {}
    for n, x in (('g', g), ('r', r)): p, C, s2 = fit(x, f); X = design(x.bjd_tdb.values - 2400000.5, f); A = np.hypot(p[1], p[2]); Q[n] = (x, X, A, np.sqrt(np.trace(C[1:, 1:]) / 2), x.dmag.values - X @ p, 1 / (x.err.values ** 2 + .01 ** 2), -p[1:] / A)
    m = sum(Q[n][2] / Q[n][3] ** 2 for n in Q) / sum(1 / Q[n][3] ** 2 for n in Q); D = np.zeros(4000)
    for n, sg in (('r', 1), ('g', -1)):
        x, X, A, s, res, w, u = Q[n]; H = np.linalg.solve(X.T @ (X * w[:, None]), (X * w[:, None]).T); wave = -m * (X[:, 1:] @ u)
        for k in range(4000): q = H @ (wave + rng.permutation(res)); D[k] += sg * np.hypot(q[1], q[2])
    print(f"r minus g half-range {Q['r'][2] - Q['g'][2]:.3f} mag; if both were {m:.3f}, shuffled noise gives a difference this large {np.sum(D >= Q['r'][2] - Q['g'][2])} times in 4000")
