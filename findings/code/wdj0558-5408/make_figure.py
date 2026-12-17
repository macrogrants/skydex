"""Figure for WDJ0558-5408 from gaia_visits.csv and decam_nights.csv (run in this folder)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = '.'
BLUE, ORANGE, AQUA, VIOLET, GREY = '#257de0', '#f47230', '#00b894', '#7a52c7', '#8a8f98'
INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
V = pd.read_csv('gaia_visits.csv'); N = pd.read_csv('decam_nights.csv')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, ax = plt.subplots(figsize=(12, 6.6)); fig.patch.set_facecolor('white'); ax.set_facecolor('white')
ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
ax.axhline(0, color=AXIS, lw=1.0, zorder=1)
ax.errorbar(V.yr, V.d, yerr=V.e, fmt='none', ecolor=BLUE, elinewidth=0.9, alpha=0.7, zorder=2)
ax.scatter(V.yr, V.d, s=34, color=BLUE, edgecolor='white', linewidth=0.6, zorder=3, label='Gaia G, one point per visit')
for b, mk in (('g', 'o'), ('r', 's'), ('i', '^'), ('z', 'D')):
    q = N[N['filter'] == b]
    ax.scatter(q.yr, q.d, s=62, marker=mk, color=VIOLET, edgecolor='white', linewidth=0.8, zorder=4, label=f'DECam {b}')
ax.set_ylim(0.55, -0.2); ax.set_xlim(2013.4, 2020.3); ax.set_xticks(range(2014, 2021)); ax.spines['bottom'].set_color(AXIS)
ax.set_ylabel('mag fainter than normal', fontsize=9.5)
ax.legend(loc='lower right', ncol=5, frameon=False, fontsize=9.5, handletextpad=0.3, columnspacing=1.3)
fig.suptitle('WDJ0558−5408: a white dwarf candidate that dropped 0.3 mag in 2015 and slowly recovered', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.915, 'Gaia DR4 4791835329281700992, G 20.34, 250 pc. Gaia and DECam (a separate telescope, on the ground in Chile) agree on the depth,\n'
         'and DECam shows the same drop in g, r, i and z. DECam points are corrected with comparison stars on the same exposures;\n'
         'stars of similar brightness moved by 0.02\u20130.06 between the same dates. Down is fainter.',
         ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.765, bottom=0.07)
fig.savefig(f'{D}/wdj0558_dip.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj0558_dip.png')
