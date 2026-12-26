"""Draws the figure from the tables in this folder.  uv run --with numpy,matplotlib,pillow python make_figure.py [output.webp]"""
import csv, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from recheck import col, fit, tpl, kt, k2, off, T0, S, MARS, WIND, C, mars_delay

BLUE, ORANGE, INK, SOFT, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': '#bbbbbb', 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .8})
fig = plt.figure(figsize=(9, 10.2)); gs = fig.add_gridspec(4, 1, height_ratios=[1.5, .8, .8, 1.05], hspace=.62, left=.09, right=.97, top=.955, bottom=.06)
title = lambda ax, s: ax.set_title(s, loc='left', fontsize=11.5, color=INK, pad=8)

ax = fig.add_subplot(gs[0]); hrs = lambda s: (sum(float(a) * b for a, b in zip(s[11:].split(':'), (3600, 60, 1))) - T0 - 8) / 3600
R = list(csv.DictReader(open('gaia_passes.csv'))); d = [(hrs(r['utc_at_gaia']), float(r['G_mag']), float(r['G_error'])) for r in R if r['recorded'] == 'yes']; n = [hrs(r['utc_at_gaia']) for r in R if r['recorded'] == 'no']
t, m, e = map(np.array, zip(*d))
for i in (0, 1):
    u = np.geomspace(t[i], t[i + 1], 40); ax.plot(u, m[i] + (m[i + 1] - m[i]) * np.log(u / t[i]) / np.log(t[i + 1] / t[i]), color=BLUE, lw=1.4, alpha=.6)
ax.errorbar(t, m, e, fmt='o', color=BLUE, ms=8, mec='white', mew=1.2, zorder=3); ax.bar(n, [.7] * 3, bottom=20, width=.16, facecolor='#dddddd', edgecolor=SOFT, lw=.9, zorder=3)
for a, b in zip(t, m): ax.annotate('G %.2f' % b, (a, b), (9, 3), textcoords='offset points', fontsize=10.5)
ax.annotate('Gaia passed, nothing recorded', (n[0], 20), (-6, 7), textcoords='offset points', fontsize=10, color=SOFT)
ax.axvline(0, color=ORANGE, lw=2); ax.annotate('gamma-ray burst\n06:55:23 UT', (0, 18.1), (-7, 0), textcoords='offset points', ha='right', va='top', fontsize=10.5)
ax.set(xlim=(-5.6, 9.6), ylim=(21.1, 17.95), xlabel='hours after the burst', ylabel='Gaia G magnitude'); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True); title(ax, 'Gaia, 5 February 2019: a point of light that fades by 2.2 magnitudes in 6 hours')

pred = mars_delay(S)[0][0]; x, y = col('mars_odyssey_counts.csv', 'ut_s_of_day_bin_middle', 'counts'); x = x - T0
W = 2.944; edges = kt[2] + W * np.arange(-9, 33); xl = (-40, 72)
ax = fig.add_subplot(gs[1]); ax.stairs(k2 - np.nanmean(k2[off]), np.append(kt, kt[-1] + W), color=ORANGE, lw=2)
ax.axhline(0, color='#bbbbbb', lw=.8); ax.set(xlim=xl, ylabel='counts per s'); title(ax, 'The burst at Konus-Wind, 80 to 350 keV, background removed')
ax = fig.add_subplot(gs[2]); z = x - pred; c, _ = np.histogram(z, edges, weights=y); k, _ = np.histogram(z, edges); r = c / k * 4; mid = edges[:-1] + W / 2; bg = np.polyval(np.polyfit(mid[(mid < -3) | (mid > 27)], r[(mid < -3) | (mid > 27)], 1), mid)
ax.stairs(r - bg, edges, color=BLUE, lw=2); ax.axhline(0, color='#bbbbbb', lw=.8); ax.set(xlim=xl, ylabel='counts per s', xlabel='seconds after 06:55:23 UT, Mars Odyssey moved by the %.1f s that the Gaia position demands' % -pred); title(ax, 'The same seconds at Mars Odyssey')

ax = fig.add_subplot(gs[3]); full = np.linalg.norm(MARS - WIND) / C; L = np.arange(-full, full, .5); q = np.array([fit(x - .125, y, l, tpl['80-350 keV'], .25, 80, 2) for l in L]); s = q[:, 0] / q[:, 1]; s /= np.nanstd(s[abs(L - pred) > 30])
ax.axvline(pred, color=ORANGE, lw=5, alpha=.35); ax.plot(L, s, color=BLUE, lw=1.1); ax.axhline(0, color='#bbbbbb', lw=.8); ax.annotate('delay demanded by\nthe Gaia position', (pred, 4.6), (12, 0), textcoords='offset points', va='top', fontsize=10.5)
ax.set(xlim=(-full, full), ylim=(-3.8, 5.2), xlabel='arrival at Mars Odyssey minus arrival at Konus-Wind (s); the full range that any place on the sky allows', ylabel='strength (sigma)'); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True); title(ax, 'The Konus burst shape searched for in the Mars Odyssey counts at every possible delay')
out = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'; fig.savefig(out, dpi=130, pil_kwargs={'quality': 88}); print(out)
