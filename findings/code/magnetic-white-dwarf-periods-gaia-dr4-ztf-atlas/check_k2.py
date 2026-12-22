"""Two stars of the list that the K2 mission watched: are the periods found in Gaia DR4 and ZTF there?
J1339-0713: EPIC 212741111, campaign 17 (2018), once a minute for 67 days; averaged here over 10 minutes.
J2314-0642: EPIC 246119563, campaign 12 (2016-2017), every 30 minutes for 79 days.
K2 watched without a break at night, so one-day aliases play no part. k2.csv: change in brightness in per cent, slow trends removed.
Run: uv run --with numpy --with pandas python check_k2.py"""
import numpy as np, pandas as pd
L = pd.read_csv('periods.csv').set_index('star'); K = pd.read_csv('k2.csv')
for star, d in K.groupby('star'):
    P = L.loc[star]; F = 1440 / P.period_min; t = d.mjd_tdb.values - d.mjd_tdb.values[0]; y = d.change_percent.values
    def wave(f): X = np.c_[np.ones(len(t)), np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)]; c, r = np.linalg.lstsq(X, y, rcond=None)[:2]; return np.hypot(c[1], c[2]), r[0]
    G = np.arange(3.5, 23.9 if star == 'J2314-0642' else 60, .003); A = np.array([wave(f)[0] for f in G]); noise = np.median(A); Q = A.copy()
    print(f'{star}: {len(t)} points over {np.ptp(t):.0f} days; typical size of a wave at a random period {noise:.3f} %; strongest periods:')
    for _ in range(4): j = Q.argmax(); print(f'   {1440 / G[j]:8.2f} min  {Q[j]:.3f} %  ({1440 / G[j] / 353:.2f} of the 353-minute thruster cycle)'); Q[abs(G - G[j]) < .1] = 0
    g = np.arange(F - .02, F + .02, .00005); S = np.array([wave(f)[1] for f in g]); b = S.argmin(); e = np.ptp(g[S < S[b] * (1 + 1 / (len(t) - 3))]) / 2
    print(f'   K2 {1440 / g[b]:.4f} +- {1440 / g[b] ** 2 * e:.4f} min, half-range {wave(g[b])[0]:.2f} %; Gaia and ZTF {P.period_min:.4f} min ({P.period_low_min:.4f} to {P.period_high_min:.4f})')
