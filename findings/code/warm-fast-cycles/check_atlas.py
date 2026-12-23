"""J2034+2956 in ATLAS difference images:  uv run --with numpy,pandas python check_atlas.py
Period and time of maximum are fixed by Gaia and ZTF, so ATLAS only gives the size of the wave. Then the same with 4,000 random periods and times."""
import numpy as np, pandas as pd
from check_cycles import D, P, bands, fit
B = bands(D[D.star == 'J2034+2956']); f = 86400 / P['J2034+2956']; R = {b: fit(*v, f) for b, v in B.items()}
p = np.angle(sum(len(B[b][0]) * R[b][0] * np.exp(2j * np.pi * R[b][2]) for b in B)) / 2 / np.pi
a = pd.read_csv('atlas_J2034+2956.csv'); t, y = a.mjd_tdb.values - 58600, a.flux_change_uJy.values; w = 1 / (a.err_uJy.values ** 2 + (.3 * 1.4826 * np.median(abs(y))) ** 2)
def size(f, p, m=slice(None)): v = w[m]; q = np.cos(2 * np.pi * (f * t[m] - p)); q = q - np.average(q, weights=v); s = (v * q * q).sum(); A = (v * q * y[m]).sum() / s; r = y[m] - A * q; return A, np.sqrt((v * r * r).sum() / len(r) / s)
A, e = size(f, p); rng = np.random.default_rng(1); r = np.array([np.divide(*size(f + rng.uniform(-9, 9), rng.random())) for _ in range(4000)])
print(f'{len(y)} measurements; wave at the predicted period and time {A:.2f} +- {e:.2f} microjansky = {A / e:.1f} sigma; {(r >= A / e).sum()} of 4,000 random tries do as well (highest {r.max():.1f})')
for q in 'co': A, e = size(f, p, a['filter'].values == q); print(f'  {q} filter: {A:.2f} +- {e:.2f}')
