"""Draws the figure from dr3_lean.csv, prediction_dr3.csv, velocity_binaries.csv and filter_strength.csv. usage: python make_figure.py [figure.webp]"""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

BLUE, ORANGE, INK, SOFT, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e4e4e4'
plt.rcParams.update({'font.size': 12.5, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': '#bbbbbb', 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 13.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
fig = plt.figure(figsize=(11, 9.4), dpi=120)
g = fig.add_gridspec(2, 2, height_ratios=[1.1, 1], hspace=.42, wspace=.5, left=.088, right=.985, top=.95, bottom=.075)

ax = fig.add_subplot(g[0, :]); q = pd.read_csv('dr3_lean.csv'); p = pd.read_csv('prediction_dr3.csv'); q = q[q.period_from != 'all'].astype(int); q = q[q.period_from.isin(p.lo)].reset_index(drop=True)
lean = 100 * (q.north_anticlockwise / q.north_orbits - q.south_anticlockwise / q.south_orbits); err = 50 * np.sqrt(1 / q.north_orbits + 1 / q.south_orbits); mid = np.sqrt(q.period_from * q.period_to)
ax.axhline(0, color='#999999', lw=1)
for i in range(len(p)): ax.fill_between([p.lo[i], p.hi[i]], *[[100 * (p.modelT[i] + s * p.modelT_err[i])] * 2 for s in (-1, 1)], color=ORANGE, alpha=.22, lw=0)
ax.stairs(100 * p.modelT, np.r_[p.lo, p.hi.iloc[-1]], baseline=None, color=ORANGE, lw=2, label='predicted: scan pattern and published cuts')
ax.errorbar(mid, lean, err, color=BLUE, ls='', marker='o', ms=8, mec='white', mew=1.2, elinewidth=2, label='Gaia DR3 orbits')
ax.set_xscale('log'); ax.set_xlim(98, 1020); ax.set_xticks([100, 150, 200, 300, 400, 500, 700, 1000], ['100', '150', '200', '300', '400', '500', '700', '1000']); ax.minorticks_off()
ax.set_title('Gaia DR3: a larger share turns anticlockwise north of the ecliptic than south of it'); ax.set_xlabel('Orbital period (days)'); ax.set_ylabel('Anticlockwise share, north\nminus south (% points)'); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True); ax.legend(frameon=False, loc='upper left')

ax = fig.add_subplot(g[1, 0]); v = pd.read_csv('velocity_binaries.csv'); x = (v.period_from + v.period_to) / 2; s = v.with_esa_orbit / v.velocity_binaries
ax.axvspan(88, 100, color='#f1f1f1', lw=0); ax.errorbar(x, 100 * s, 100 * np.sqrt(s * (1 - s) / v.velocity_binaries), color=BLUE, ls='', marker='o', ms=7, mec='white', mew=1, elinewidth=1.6)
ax.set_title('Gaia DR4: orbits missing near 91 days'); ax.set_xlabel('Orbital period (days)'); ax.set_ylabel('Velocity binaries that also have\nan ESA position orbit (%)'); ax.set_ylim(0, 75); ax.set_xlim(59, 151); ax.text(101.5, 12, 'shaded: 88 to 100 days', color=SOFT, fontsize=11); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True)

ax = fig.add_subplot(g[1, 1]); f = pd.read_csv('filter_strength.csv'); rng = np.random.default_rng(4)
ax.axvline(5, color=INK, lw=1.4); ax.text(5.3, 2.98, "ESA's limit", fontsize=11, va='top')
for y, k in enumerate(('listed', 'neighbour', 'missing')):
    z = f.strength[f.group == k]; ax.scatter(z, y + rng.uniform(-.2, .2, len(z)), s=44, color=BLUE, alpha=.75, edgecolor='white', lw=.8)
    ax.text(24.6, y + .36, f'{(z >= 5).sum()} of {len(z)} at 5 or more', ha='right', va='center', fontsize=11.5)
ax.set_yticks([0, 1, 2], ['listed by ESA,\n88-100 d', 'missing, 76-86\nand 101-112 d', 'missing,\n88-100 d']); ax.set_ylim(-.45, 3.1); ax.set_xlim(0, 25); ax.set_xlabel('Scan-angle signal of a real binary (sigma)'); ax.set_title('The test, star by star'); ax.grid(axis='x', color=GRID, lw=.8); ax.set_axisbelow(True)
o = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'
fig.savefig(o, pil_kwargs={'quality': 84, 'method': 6}); print(o)
