#!/usr/bin/env python
"""Robustness checks of the H-alpha bump of WDJ0830-2453 in Gaia's red-prism spectra (statistic S as in xp_bump.py).

    uv run -q --with pandas --with numpy python -I runs/vanish2/xp/xp_checks.py

(1) S for the bluest faint stars within 150 arcsec of the target (neighbours.csv): same sky, same scans.
(2) S for the target with its visits split by date, and with each single visit left out.
(3) The bump measured against the mean spectrum of the ten bright comparison white dwarfs: excess in each sample."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '.')
R = './'
import importlib.util
sp = importlib.util.spec_from_file_location('xb', R + 'xp_lib.py'); xb = importlib.util.module_from_spec(sp); sp.loader.exec_module(xb)
N = pd.read_csv(R + 'neighbours.csv', dtype={'Source': str}); rng = np.random.default_rng(2)
print('(1) neighbours of WDJ0830 (G, BP-RP, distance arcsec, visits, S +- bootstrap error)')
for _, r in N.iterrows():
    F = xb.visits(int(r.Source))
    if F is None or len(F) < 20: print(f'  {int(r.Source)}  no usable spectra'); continue
    s = xb.S(F)[0]; B = np.array([xb.S(F[rng.integers(0, len(F), len(F))])[0] for _ in range(1000)]); print(f"  {int(r.Source)}  G {r.Gmag:.2f}  BP-RP {r['BP-RP']:.2f}  {r._r:5.0f}  {len(F):3d}  {s:.3f} +- {1.4826 * np.median(np.abs(B - np.median(B))):.3f}")
sid = 5695682510641460224; F, T = xb.visits(sid, dates=True); o = np.argsort(T); F, T = F[o], T[o]
print(f'(2) target: {len(F)} visits, {str(T[0])[:10]} to {str(T[-1])[:10]}')
for lab, k in (('first half of visits', np.arange(len(F)) < len(F) // 2), ('second half', np.arange(len(F)) >= len(F) // 2), ('before July 2017', T < np.datetime64('2017-07-01')), ('from June 2019', T > np.datetime64('2019-05-31')), ('odd visits', np.arange(len(F)) % 2 == 1), ('even visits', np.arange(len(F)) % 2 == 0)):
    B = np.array([xb.S(F[k][rng.integers(0, k.sum(), k.sum())])[0] for _ in range(1000)]); print(f'  {lab:22s} n={k.sum():2d}  S = {xb.S(F[k])[0]:.3f} +- {1.4826 * np.median(np.abs(B - np.median(B))):.3f}')
J = np.array([xb.S(np.delete(F, i, 0))[0] for i in range(len(F))]); print(f'  leaving out one visit at a time: S from {J.min():.3f} to {J.max():.3f}')
mean_S = xb.S_mean(F); print(f'  with a clipped mean instead of the median over visits: S = {mean_S:.3f}')
C = pd.read_csv(R + 'comparison.csv'); T0 = np.array([(lambda m: m / m[20:36].mean())(np.nanmedian(xb.visits(int(s)), 0)) for s in C[C.kind == 'bright'].source_id]); tm, ts = T0.mean(0), T0.std(0)
m = np.nanmedian(F, 0); m = m / m[20:36].mean(); B = np.array([(lambda q: q / q[20:36].mean())(np.nanmedian(F[rng.integers(0, len(F), len(F))], 0)) for _ in range(1000)]); e = 1.4826 * np.median(np.abs(B - np.median(B, 0)), 0)
print('(3) sample: target / line-free template - 1, in units of the continuum (error)'); print('   ' + '  '.join(f'{i}:{m[i] - tm[i]:+.2f}({e[i]:.2f})' for i in range(10, 26)))
pd.DataFrame(dict(sample=np.arange(60), target=m.round(4), target_err=e.round(4), line_free_template=tm.round(4), template_spread=ts.round(4))).to_csv(R + 'wdj0830_vs_template.csv', index=False)
