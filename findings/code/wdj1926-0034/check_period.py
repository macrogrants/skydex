"""Period and period change from epochs.csv alone:  uv run --with numpy,pandas python check_period.py [folder]
1. Gaia on its own, blind, 5 to 700 cycles per day.  2. ZTF season by season.  3. ZTF with a constant and with a steadily changing period, both bands together and each alone.
Phase = f (t - t0) + rate (t - t0)^2 / 2, t0 = BJD 2459000.5. "Gain" is n ln(chi-square without the wave / chi-square with it)."""
import sys, numpy as np, pandas as pd
d = pd.read_csv((sys.argv[1] if len(sys.argv) > 1 else '.') + '/epochs.csv'); d['x'] = d.bjd_tdb - 2459000.5; B = {k: v for k, v in d.groupby('band')}
def gain(b, f, rate=0.0):                                    # f: array of frequencies
    x, y = b.x.values, b.dmag.values; w = 1 / (b.err.values ** 2 + .01 ** 2); w = w / w.sum(); y = y - w @ y; out = np.empty(len(f))
    for k in range(0, len(f), 4000):
        a = 2 * np.pi * (np.outer(f[k:k + 4000], x) + .5 * rate * x * x); c, s = np.cos(a), np.sin(a); c -= (c @ w)[:, None]; s -= (s @ w)[:, None]
        yc, ys, cc, ss, cs = c @ (w * y), s @ (w * y), c ** 2 @ w, s ** 2 @ w, (c * s) @ w; out[k:k + 4000] = (ss * yc ** 2 + cc * ys ** 2 - 2 * cs * yc * ys) / np.maximum(cc * ss - cs ** 2, 1e-9) / (w @ y ** 2)
    return -len(x) * np.log(1 - np.clip(out, 0, 1 - 1e-9))
def search(bs, f, rates):
    G = np.array([sum(gain(B[b], f, r) for b in bs) for r in rates]); i, j = np.unravel_index(G.argmax(), G.shape); ok = (G > G[i, j] - 1).any(1); return G[i, j], f[j], rates[i], rates[ok].min(), rates[ok].max(), G
f = np.arange(5, 700, 1.2e-4); best = (0, 0); second = 0
g = gain(B['Gaia G'], f); j = g.argmax(); far = np.abs(f - f[j]) > .01; print(f'Gaia alone, 5 to 700 per day: {f[j]:.4f} per day = {86400 / f[j]:.3f} s, gain {g[j]:.0f}; highest elsewhere {g[far].max():.0f}')
z = ['ZTF g', 'ZTF r']; print('ZTF by season (sum over g and r, one-day aliases ignored):')
for a, b in ((-800, -500), (-500, -150), (-150, 250), (250, 600), (600, 980), (980, 1330), (1330, 1700), (1700, 2100)):
    S = {k: B[k][(B[k].x >= a) & (B[k].x < b)] for k in z}; S = {k: v for k, v in S.items() if len(v) > 10}
    if not S: continue
    ff = np.arange(289.622, 289.642, 2e-5); q = sum(gain(v, ff) for v in S.values()); ok = ff[q > q.max() - 1]; xm = np.concatenate([v.x.values for v in S.values()]).mean(); print(f'   BJD {2459000.5 + xm:.0f}  n {sum(map(len, S.values())):4d}  {ff[q.argmax()]:.5f} ({ok.min():.5f} to {ok.max():.5f}) per day, gain {q.max():.0f}')
fr = np.arange(289.6285, 289.6335, 2e-5); rt = np.arange(-2.5e-6, 2.51e-6, 2e-8)
for nm, bs in (('g and r', z), ('g', z[:1]), ('r', z[1:])):
    q = search(bs, fr, rt); c = q[5][np.abs(rt).argmin()].max(); print(f'ZTF {nm}: constant period gain {c:.0f}; changing period gain {q[0]:.0f} at {q[1]:.5f} per day, rate {q[2]:.2e} per day^2 ({q[3]:.2e} to {q[4]:.2e}); period change {-q[2] / 86400 ** 2 * (86400 / q[1]) ** 2:.2e} s per s')
