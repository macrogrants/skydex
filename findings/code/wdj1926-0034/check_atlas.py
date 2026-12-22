"""WDJ1926-0034 in ATLAS. Run in this folder: uv run --with numpy,pandas python check_atlas.py
1. Size of the cycle in ATLAS at the period, change of period and time of maximum fixed by ZTF. 2. ATLAS alone, constant against changing period."""
import numpy as np, pandas as pd
T0 = 2459000.5; P, PDOT, PHASE = 298.31059, -8.82e-12, 0.530          # from ZTF g and r together
f0 = 86400 / P; fd0 = -PDOT * f0**2                                       # cycles per day, and its change per day
a = pd.read_csv('atlas.csv'); t = a.bjd_tdb.values - T0; y = np.array(a.flux_uJy, dtype=float); w = 1 / (a.err_uJy.values**2 + 5.0**2)
for k in a.block.unique():
    m = (a.block == k).values; y[m] -= np.average(y[m], weights=w[m])     # one zero level per filter and 200-day block
def size(f, fd, ph, m=slice(None)):
    c = np.cos(2 * np.pi * ((f * t[m] + .5 * fd * t[m]**2 - ph) % 1)); c -= np.average(c, weights=w[m]); s = (w[m] * c * c).sum(); q = (w[m] * c * y[m]).sum() / s; return q, q * np.sqrt(s)
q, z = size(f0, fd0, PHASE); star = 3631e6 * 10**(-.4 * 19.9); print(f'{len(t)} measurements; at the ZTF prediction {q:+.1f} uJy ({100*q/star:.0f}% of the star), {z:.1f} sigma')
for b in 'oc': print('  filter', b, '%+.1f uJy, %.1f sigma' % size(f0, fd0, PHASE, (a['filter'] == b).values))
rng = np.random.default_rng(7); R = np.array([size(f0 + d, fd0, p)[1] for d, p in zip(rng.uniform(-8, 8, 5000), rng.uniform(0, 1, 5000))]); print(f'5,000 random periods and phases: scatter {R.std():.2f}, highest {R.max():.1f} sigma')
def gain(F, fd):
    W = w / w.sum(); v = (W * y * y).sum(); M = np.exp(-2j * np.pi * ((F[:, None] * t + .5 * fd * t * t) % 1)); z = M @ (W * y); c2 = (M * M) @ W; C, S = z.real, -z.imag
    CC, SS, CS = .5 * (1 + c2.real), .5 * (1 - c2.real), -.5 * c2.imag; return -len(t) * np.log(1 - (SS * C * C + CC * S * S - 2 * CS * C * S) / (CC * SS - CS**2) / v)
F = f0 + np.arange(-8e-4, 8.01e-4, 1e-5); FD = np.linspace(-1.6e-6, 2.4e-6, 81); G = np.array([gain(F, q) for q in FD]); i, j = np.unravel_index(G.argmax(), G.shape); c = gain(F, 0.0)
print(f'ATLAS alone: constant period gain {c.max():.0f}; changing period gain {G.max():.0f}, P {86400/F[j]:.4f} s on 2020-05-31, change {-FD[i]/F[j]**2:.1e} s per s')
