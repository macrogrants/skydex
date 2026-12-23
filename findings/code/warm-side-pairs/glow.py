"""Colour of the varying light, as the temperature of a glowing (blackbody) patch:  uv run --with numpy,pandas python glow.py
For each star the size of the wave in every band, at the time of maximum in Gaia, is turned into light and compared with blackbodies.
Also tests whether alternate cycles differ. MAG: mean Pan-STARRS g, r, i, z magnitudes and Gaia G."""
import numpy as np, pandas as pd
P = {'WDJ1502-2113': 69.63585, 'WDJ1618+1028': 71.00311, 'WDJ1835+2126': 71.93515}
MAG = {'WDJ1502-2113': dict(g=19.857, r=20.184, i=20.347, z=20.455, G=19.90), 'WDJ1618+1028': dict(g=19.660, r=20.001, i=20.367, z=20.631, G=19.85), 'WDJ1835+2126': dict(g=20.161, r=20.463, i=20.504, z=20.608, G=20.24)}
LAM = {'PS1 g': 481, 'ZTF g': 472, 'Gaia G': 600, 'PS1 r': 617, 'ZTF r': 634, 'PS1 i': 752, 'ZTF i': 789, 'PS1 z': 866}   # nm
def solve(X, y, w): W = np.sqrt(w)[:, None]; c = np.linalg.lstsq(X * W, y * W[:, 0], rcond=None)[0]; r = (y - X @ c) * W[:, 0]; return c, np.linalg.inv((X * W).T @ (X * W)), (r * r).sum()
def waves(t, *F): return np.column_stack([np.ones(len(t))] + [h(2 * np.pi * f * t) for f in F for h in (np.cos, np.sin)])
for star, d in pd.read_csv('epochs.csv').groupby('star'):
    f = 1440 / P[star]; B = {b: (x.bjd_tdb.values - 2458000.5, x.dmag.values, 1 / (x.err.values ** 2 + .01 ** 2)) for b, x in d.groupby('band')}; c = solve(waves(B['Gaia G'][0], f), *B['Gaia G'][1:])[0]; p0 = np.arctan2(-c[2], -c[1]) / 2 / np.pi; L = []; print(star)
    for b in sorted(B, key=LAM.get):
        t, y, w = B[b]; X = np.c_[np.ones(len(t)), -np.cos(2 * np.pi * (f * t - p0))]; c, C, s = solve(X, y, w); e = np.sqrt(C[1, 1] * max(1, s / (len(t) - 2))); star_light = 10 ** (-.4 * (MAG[star][b[-1]] - 20)); L.append((LAM[b], star_light, star_light * 1.842 * c[1], star_light * 1.842 * np.hypot(e, .05 * c[1]))); print(f'  {b:7s} change from faintest to brightest {2 * c[1]:.2f} +- {2 * e:.2f} mag')
    l, S, V, E = np.array(L).T; nu = 2.998e17 / l; T = np.arange(1500, 20000, 50.); chi = []
    for x in T: m = nu ** 3 / np.expm1(4.799e-11 * nu / x); m /= m.max(); a = (m * V / E ** 2).sum() / (m * m / E ** 2).sum(); chi.append((((V - a * m) / E) ** 2).sum())
    chi = np.array(chi); ok = T[chi < chi.min() + max(1, chi.min() / (len(l) - 2))]; a = (S * V / E ** 2).sum() / (S * S / E ** 2).sum(); print(f'  varying light: {T[chi.argmin()]:.0f} K ({ok.min():.0f} to {ok.max():.0f}), chi-square {chi.min():.0f} for {len(l) - 2}; same colour as the star: {(((V - a * S) / E) ** 2).sum():.0f} for {len(l) - 1}')
    rng = np.random.default_rng(4); g0 = 0; N = np.zeros(300)
    for b in ('Gaia G', 'ZTF g', 'ZTF r'):
        t, y, w = B[b]; X1, X2 = waves(t, f), waves(t, f, f / 2); c, _, s = solve(X1, y, w); g0 += len(t) * np.log(s / solve(X2, y, w)[2]); m = X1 @ c
        for k in range(300): z = m + rng.permutation(y - m); N[k] += len(t) * np.log(solve(X1, z, w)[2] / solve(X2, z, w)[2])
    print(f'  alternate cycles: a wave at twice the period gains {g0:.1f}; {(N >= g0).sum()} of 300 shuffled copies gain as much')
