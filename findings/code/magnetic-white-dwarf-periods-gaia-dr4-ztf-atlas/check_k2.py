"""J1339-0713 in K2: is the cycle found in Gaia DR4 and ZTF there?
K2 campaign 17 watched the star (EPIC 212741111) once a minute for 67 days in 2018, so gaps between nights play no part.
k2_j1339-0713.csv: change in brightness, per cent, averaged over 10 minutes, 6-hour running median removed.
Run: uv run --with numpy --with pandas python check_k2.py"""
import numpy as np, pandas as pd
P = pd.read_csv('periods.csv').set_index('star').loc['J1339-0713']; F = 1440 / P.period_min
d = pd.read_csv('k2_j1339-0713.csv'); t = d.mjd_tdb.values - 58209; y = d.change_percent.values
def wave(f): X = np.c_[np.ones(len(t)), np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)]; c, r = np.linalg.lstsq(X, y, rcond=None)[:2]; return np.hypot(c[1], c[2]), r[0]
G = np.arange(8.5, 60, .002); A = np.array([wave(f)[0] for f in G]); noise = np.median(A); Q = A.copy()
print(f'{len(t)} averages over {np.ptp(t):.0f} days; typical size of a wave at a random period {noise:.3f} %; strongest periods:')
for _ in range(5): j = Q.argmax(); print(f'   {1440 / G[j]:8.3f} min  {Q[j]:.3f} %  ({24 * 60 / G[j] / 353:.2f} of the 353-minute (5.9-hour) thruster cycle)'); Q[abs(G - G[j]) < .1] = 0
g = np.arange(F - .02, F + .02, .00005); S = np.array([wave(f)[1] for f in g]); b = S.argmin(); s2 = S[b] / (len(t) - 3); e = np.ptp(g[S < S[b] + s2]) / 2
print(f'K2 {1440 / g[b]:.4f} +- {1440 / g[b] ** 2 * e:.4f} min, half-range {wave(g[b])[0]:.2f} %; Gaia and ZTF {P.period_min:.4f} min ({P.period_low_min:.4f} to {P.period_high_min:.4f})')
