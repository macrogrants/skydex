"""Light curve from epochs.csv and gaia_visits.csv. Run in this folder: uv run --with numpy --with pandas --with matplotlib python make_figure.py"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
E = pd.read_csv('epochs.csv'); V = pd.read_csv('gaia_visits.csv'); ink, mut, sf = '#0b0b0b', '#52514e', '#fcfcfb'; LIM = (22.5, 18.8)
fig, ax = plt.subplots(figsize=(10, 4.6), facecolor=sf); ax.set_facecolor(sf); g = E[E.survey == 'Gaia']
ax.plot(g.year, g.mag, 'o', ms=4.6, color=mut, mec=sf, mew=0.6, label='Gaia G')
m = V[V.recorded == 0]; ax.plot(m.year, np.full(len(m), LIM[1] + 0.16), '|', ms=8, color=mut, alpha=0.8, label='Gaia visit, star not recorded')
for k, c, mk in (('g', '#2a78d6', 's'), ('r', '#eb6834', 'D')):
    q = E[(E.survey == 'DECam') & (E.band == k) & ~E.note.fillna('').str.contains('not used')]
    ax.errorbar(q.year, q.mag, np.hypot(q.err, q.comp_scatter), fmt=mk, ms=7, color=c, mec=sf, mew=0.8, lw=1.2, label='DECam ' + k)
ax.set_ylim(*LIM); ax.set_ylabel('magnitude (fainter is lower)', color=mut, fontsize=10); ax.grid(axis='y', color='#e5e4e0', lw=0.6); ax.tick_params(colors=mut, labelsize=9)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=9, loc='lower right', labelcolor=ink); ax.set_title('WDJ2320-5522 flickers until April 2016, then stays steady', loc='left', fontsize=12, color=ink); plt.tight_layout(); plt.savefig('lightcurve.png', dpi=150, facecolor=sf)
