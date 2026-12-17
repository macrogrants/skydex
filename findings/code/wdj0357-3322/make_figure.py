#!/usr/bin/env python
"""Figure for WDJ0357+3322 (Gaia DR4 218466676905945088): brightness from 2010 to 2026 in Pan-STARRS, Gaia, ZTF and ATLAS.

    uv run --with pandas --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj0357/make_figure.py

Reads epochs.csv from assemble.py. Up is brighter. Zero is the 2018-2022 level of Gaia, ZTF and ATLAS (each survey's own).
Pan-STARRS stopped in early 2015, so it is put on that scale through the weeks it overlaps Gaia: its nights after
2014.8 (r and i) are set equal to the Gaia visits before 2015.2 (the shift is printed and written into the caption).
ATLAS is drawn from mid-2018 on; its 2015-2018 readings are left out (see DRAFT.md). Pan-STARRS y and nights with an
error above 0.06 mag are left out. Writes wdj0357_2010_2026.png.
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from datetime import datetime, timedelta
D = '.'
BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00b894', '#7a52c7'
INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
E = pd.read_csv(f'{D}/epochs.csv'); E['dt'] = [datetime(1858, 11, 17) + timedelta(days=float(m)) for m in E.mjd]
P = E[(E.survey == 'Pan-STARRS') & E.band.isin(list('griz')) & (E.err < 0.06)].copy(); G = E[E.survey == 'Gaia']
tie = float(G[G.yr < 2015.2].brighter.median() - P[(P.yr > 2014.8) & P.band.isin(['r', 'i'])].brighter.median()); P['brighter'] += tie; print(f'Pan-STARRS shift onto the Gaia scale: {tie:+.3f} mag')
Z = E[(E.survey == 'ZTF') & (E.err < 0.08)]; A = E[(E.survey == 'ATLAS') & (E.yr > 2018.4)]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 9.2)); fig.patch.set_facecolor('white')
MK = {'g': 'o', 'r': 's', 'i': '^', 'z': 'D'}
def draw(ax, x, lab=True, zs=9):
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS); ax.axhline(0, color=AXIS, lw=1.0, zorder=1)
    q = Z[Z.band == 'g']; ax.scatter(q[x], q.brighter, s=zs, facecolor='white', edgecolor=ORANGE, linewidth=0.8, alpha=0.9, zorder=2, label='ZTF g, nightly' if lab else None)
    q = Z[Z.band == 'r']; ax.scatter(q[x], q.brighter, s=zs, color=ORANGE, edgecolor='none', alpha=0.85, zorder=2, label='ZTF r, nightly' if lab else None)
    q = A[A.band == 'c']; ax.errorbar(q[x], q.brighter, yerr=q.err, fmt='none', ecolor=VIOLET, elinewidth=0.8, alpha=0.6, zorder=3)
    ax.scatter(q[x], q.brighter, s=34, facecolor='white', edgecolor=VIOLET, linewidth=1.2, zorder=4, label='ATLAS cyan, 30-day medians' if lab else None)
    q = A[A.band == 'o']; ax.errorbar(q[x], q.brighter, yerr=q.err, fmt='none', ecolor=VIOLET, elinewidth=0.8, alpha=0.6, zorder=3)
    ax.scatter(q[x], q.brighter, s=34, color=VIOLET, edgecolor='white', linewidth=0.6, zorder=4, label='ATLAS orange, 30-day medians' if lab else None)
    ax.errorbar(G[x], G.brighter, yerr=G.err, fmt='none', ecolor=BLUE, elinewidth=0.8, alpha=0.6, zorder=3)
    ax.scatter(G[x], G.brighter, s=28, color=BLUE, edgecolor='white', linewidth=0.6, zorder=4, label='Gaia G, one point per visit' if lab else None)
    for b, mk in MK.items():
        q = P[P.band == b]; ax.errorbar(q[x], q.brighter, yerr=q.err, fmt='none', ecolor=AQUA, elinewidth=0.9, alpha=0.8, zorder=3)
        ax.scatter(q[x], q.brighter, s=56, marker=mk, color=AQUA, edgecolor='white', linewidth=0.8, zorder=5, label=f'Pan-STARRS {b}' if lab else None)
    ax.set_ylim(-0.25, 0.72); ax.set_ylabel('mag brighter than the 2018–2022 level', fontsize=9.5)
draw(a1, 'yr'); a1.set_xlim(2010.3, 2027.2); a1.set_xticks(range(2011, 2028))
a1.legend(loc='upper center', bbox_to_anchor=(0.50, 1.02), ncol=3, frameon=False, fontsize=9.2, handletextpad=0.3, columnspacing=1.2)
a1.set_title('2010 to 2026', loc='left', fontsize=10.5, color=INK2, pad=6)
L = dict(fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
a1.annotate('late 2010: bright\nin g, r, i and z', xy=(2011.05, 0.50), xytext=(2011.45, 0.56), **L)
a1.annotate('rise in the winter\nof 2022-23', xy=(2022.98, 0.2), xytext=(2019.6, 0.36), **L)
draw(a2, 'dt', lab=False, zs=16); a2.set_xlim(datetime(2022, 7, 1), datetime(2027, 1, 20)); a2.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7))); a2.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
a2.set_title('July 2022 to December 2026', loc='left', fontsize=10.5, color=INK2, pad=6)
fig.suptitle('WDJ0357+3322: a white dwarf candidate 0.2 to 0.4 mag brighter since early 2023', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.938, 'Gaia DR4 218466676905945088, 159 pc. Bright in late 2010 (Pan-STARRS), lower within a year, then a slow decline to 2018 (Gaia).\n'
         'Flat from 2018 to November 2022 (ZTF, ATLAS), then a rise of 0.3 mag in the bluer bands and 0.4 mag in the redder ones over that\n'
         f'winter; still above the old level in December 2026. Up is brighter. Pan-STARRS is tied to this scale through Gaia in late 2014 ({tie:+.2f} mag).',
         ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.81, bottom=0.05, hspace=0.28)
fig.savefig(f'{D}/wdj0357_2010_2026.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj0357_2010_2026.png')
