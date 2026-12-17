"""Folded light curves from epochs.csv. Run in this folder: uv run --with numpy --with pandas --with matplotlib python make_figure.py"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P = 93.66642; E = pd.read_csv('epochs.csv'); ink, mut, sf = '#0b0b0b', '#52514e', '#fcfcfb'; E['ph'] = ((E.bmjd - 57500) * 1440 / P) % 1
S = [('Gaia G, 2014-2020', E[E.survey == 'Gaia'], mut, 10), ('ZTF g, 2018-2025', E[(E.survey == 'ZTF') & (E.band == 'g')], '#2a78d6', 12), ('ZTF r, 2018-2025', E[(E.survey == 'ZTF') & (E.band == 'r')], '#eb6834', 12), ('Pan-STARRS g, r, i, z, 2009-2014', E[E.survey == 'Pan-STARRS'], '#00876c', 6)]
fig, axs = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True, sharey=True, facecolor=sf)
for ax, (t, q, c, n) in zip(axs.flat, S):
    b = np.floor(q.ph * n).astype(int); w = 1 / np.hypot(q.err, 0.02) ** 2; m = np.array([np.average(q.dmag[b == i], weights=w[b == i]) for i in range(n)]); e = np.array([1 / np.sqrt(w[b == i].sum()) for i in range(n)]); x = (np.arange(2 * n) + 0.5) / n
    ax.set_facecolor(sf); ax.plot(np.r_[q.ph, q.ph + 1], np.r_[q.dmag, q.dmag], '.', ms=3 if len(q) > 100 else 5, color=c, alpha=0.25); ax.errorbar(x, np.r_[m, m], np.r_[e, e], fmt='o', ms=6, color=c, mec=sf, mew=0.8, lw=1.3)
    ax.set_title(f'{t} ({len(q)} points)', loc='left', fontsize=10.5, color=ink); ax.grid(axis='y', color='#e5e4e0', lw=0.6); ax.tick_params(colors=mut, labelsize=9)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
axs[0, 0].set_ylim(0.3, -0.3)
for a in axs[:, 0]: a.set_ylabel('change in magnitude\n(fainter is lower)', fontsize=9.5, color=mut)
for a in axs[1]: a.set_xlabel('cycle (93.66642 minutes, shown twice)', fontsize=9.5, color=mut)
plt.tight_layout(); plt.savefig('folded.png', dpi=150, facecolor=sf)
