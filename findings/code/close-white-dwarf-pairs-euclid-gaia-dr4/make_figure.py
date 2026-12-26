"""Draws the figure of the entry from the tables beside this file. Needs numpy, pandas, matplotlib, pillow."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator

INK, INK2, GRID, BLUE, GREY = '#191919', '#666666', '#e6e6e6', '#257de0', '#a8a8a8'
plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans', 'axes.edgecolor': INK2, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'text.color': INK})
e = pd.read_csv('euclid_pairs.csv').set_index('gaia_dr4_source_id')
s = pd.read_csv('stamps.csv')
fig = plt.figure(figsize=(12, 8.1))

fig.text(.045, .968, 'Six of the 69 pairs in Euclid\'s visible-light pictures', fontsize=13, weight='bold')
fig.text(.045, .941, 'separation in arcsec, and in Earth-Sun distances (au) as seen on the sky', fontsize=10.5, color=INK2)
for i, sid in enumerate(s.gaia_dr4_source_id.drop_duplicates()):
    ax = fig.add_axes([.045 + i * .1575, .655, .1475, .2185])
    z = s[s.gaia_dr4_source_id == sid].sort_values('row_from_south').iloc[:, 2:].to_numpy()
    ax.imshow(np.sqrt(np.clip(z, 0, 1)), origin='lower', cmap='gray_r', extent=[-1.05, 1.05, -1.05, 1.05], interpolation='nearest')
    ax.set(xticks=[], yticks=[])
    p = e.loc[sid]
    ax.set_title(f'{p.separation_arcsec:.2f}"  ·  {p.projected_au:.0f} au', fontsize=11, pad=5)
    ax.set_xlabel("two stars in\nGaia's main table" if p.gaia_dr4_second_source_id == p.gaia_dr4_second_source_id else "one star in\nGaia's main table", fontsize=9.5, labelpad=4)
    if i == 0:
        ax.plot([-.9, -.4], [-.85, -.85], color=INK, lw=2)
        ax.text(-.65, -.78, '0.5"', ha='center', va='bottom', fontsize=9.5)

# speed against separation
o = pd.read_csv('orbit_sample.csv')
o['v'] = np.sqrt(np.maximum(o.relative_speed_km_s**2 - o.relative_speed_error_km_s**2, 0))
n_all = len(o)
o = o[o.v > 0]  # a speed below its error is zero here and has no place on a logarithmic axis
f = o.second_star_unreliable_astrometry == 'yes'
ax = fig.add_axes([.07, .085, .40, .40])
ax.scatter(o.projected_au[~f], o.v[~f], s=17, color=BLUE, alpha=.55, lw=0, label='pair')
ax.scatter(o.projected_au[f], o.v[f], s=17, facecolor='none', edgecolor=GREY, lw=.9, label='pair, motion flagged unreliable by Gaia')
q = o[~f]
c = pd.qcut(q.projected_au, 6)
m = q.groupby(c, observed=True).agg(a=('projected_au', 'median'), v=('v', 'median'))
ax.plot(m.a, m.v, 'o', ms=9, color=INK, mec='white', mew=1.5, label='median of the blue dots, six groups', zorder=5)
x = np.array([12, 260.])
norm = np.exp(np.mean(np.log(m.v * np.sqrt(m.a))))
ax.plot(x, norm / np.sqrt(x), color=INK, lw=1.6, label='slope that orbits require', zorder=4)
ax.set(xscale='log', yscale='log', xlim=(10, 300), ylim=(.12, 50), xlabel='separation on the sky (au)', ylabel='relative speed on the sky (km/s)')
ax.xaxis.set_major_locator(FixedLocator([10, 20, 50, 100, 200])); ax.xaxis.set_major_formatter(FixedFormatter(['10', '20', '50', '100', '200'])); ax.xaxis.set_minor_locator(NullLocator())
ax.yaxis.set_major_locator(FixedLocator([.2, .5, 1, 2, 5, 10, 20])); ax.yaxis.set_major_formatter(FixedFormatter(['0.2', '0.5', '1', '2', '5', '10', '20'])); ax.yaxis.set_minor_locator(NullLocator())
h, l = ax.get_legend_handles_labels()
ax.legend(h, l, fontsize=8.8, frameon=False, loc='lower left', labelcolor=INK2, handletextpad=.4, borderaxespad=.2)
fig.text(.045, .545, 'Closer pairs move faster', fontsize=13, weight='bold')
fig.text(.045, .517, f'{len(o)} of {n_all} pairs in Gaia DR4, no cut on relative speed', fontsize=10.5, color=INK2)

# Euclid place against Gaia place
m = pd.read_csv('motion_test.csv')
ax2 = fig.add_axes([.575, .085, .40, .40])
near = m.miss_if_moved_mas < m.miss_if_still_mas
lim = (.5, 450)
ax2.fill_between(lim, (lim[0],) * 2, lim, color='#f3f7fd', lw=0, zorder=0)
ax2.plot(lim, lim, color=INK2, lw=1.2, zorder=1)
ax2.scatter(m.miss_if_still_mas[near], m.miss_if_moved_mas[near], s=52, color=BLUE, edgecolor='white', lw=1, zorder=3)
ax2.scatter(m.miss_if_still_mas[~near], m.miss_if_moved_mas[~near], s=44, facecolor='white', edgecolor=INK2, lw=1.4, zorder=3)
ax2.set(xscale='log', yscale='log', xlim=lim, ylim=lim, xlabel='distance from Gaia\'s place of 2017 (mas)', ylabel='distance from that place moved on\nby Gaia\'s relative motion (mas)')
for a in (ax2.xaxis, ax2.yaxis):
    a.set_major_locator(FixedLocator([1, 3, 10, 30, 100, 300])); a.set_major_formatter(FixedFormatter(['1', '3', '10', '30', '100', '300'])); a.set_minor_locator(NullLocator())
ax2.text(400, .7, f'moved place is nearer: {near.sum()}', ha='right', fontsize=10, color=INK)
ax2.text(.62, 190, f'unmoved place is nearer: {(~near).sum()}', fontsize=10, color=INK)
fig.text(.55, .545, 'In most pairs the second star moves as Gaia says', fontsize=13, weight='bold')
fig.text(.55, .517, f'where Euclid saw it in 2024-25, {len(m)} pairs', fontsize=10.5, color=INK2)
for a in (ax, ax2):
    a.grid(color=GRID, lw=.8); a.set_axisbelow(True)
    for k in ('top', 'right'):
        a.spines[k].set_visible(False)
fig.savefig('figure.png', dpi=130)
from PIL import Image
Image.open('figure.png').convert('RGB').save('figure.webp', quality=86, method=6)
