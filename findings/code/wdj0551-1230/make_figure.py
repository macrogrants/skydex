#!/usr/bin/env python
"""Figure for WDJ0551-1230 (Gaia DR4 2998557775919008384): the 2014-15 dimming in Gaia and Pan-STARRS.

    uv run --with pandas --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj0551/make_figure.py

Reads epochs.csv from assemble.py (Gaia G visits; Pan-STARRS g, r, i, z nights; y is left out, it is too noisy for this
star). Both panels use the same magnitude scale; down is fainter. Writes wdj0551_2014.png.
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from datetime import datetime, timedelta
D = '.'
BLUE, AQUA = '#257de0', '#00b894'
INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
E = pd.read_csv(f'{D}/epochs.csv'); E = E[((E.survey == 'Gaia') & (E.band == 'G')) | ((E.survey == 'Pan-STARRS') & E.band.isin(list('griz')))].copy()
E['dt'] = [datetime(1858, 11, 17) + timedelta(days=float(m)) for m in E.mjd]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 8.8)); fig.patch.set_facecolor('white')
MK = {'g': 'o', 'r': 's', 'i': '^', 'z': 'D'}
def draw(ax, x, lab=True):
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS); ax.axhline(0, color=AXIS, lw=1.0, zorder=1)
    q = E[(E.survey == 'Gaia') & (E.note != 'in a noisy Gaia interval')]; ax.errorbar(q[x], q.off, yerr=q.err, fmt='none', ecolor=BLUE, elinewidth=0.9, alpha=0.7, zorder=2)
    ax.scatter(q[x], q.off, s=30, color=BLUE, edgecolor='white', linewidth=0.6, zorder=3, label='Gaia G, one point per visit' if lab else None)
    q = E[(E.survey == 'Gaia') & (E.note == 'in a noisy Gaia interval')]
    ax.scatter(q[x], q.off, s=30, facecolor='white', edgecolor=BLUE, linewidth=1.2, zorder=3, label='Gaia G, single transit in a noisy stretch' if lab else None)
    for b, mk in MK.items():
        q = E[(E.survey == 'Pan-STARRS') & (E.band == b)]; ax.errorbar(q[x], q.off, yerr=q.err, fmt='none', ecolor=AQUA, elinewidth=0.9, alpha=0.8, zorder=2)
        ax.scatter(q[x], q.off, s=58, marker=mk, color=AQUA, edgecolor='white', linewidth=0.8, zorder=4, label=f'Pan-STARRS {b}' if lab else None)
    ax.set_ylim(1.05, -0.25); ax.set_ylabel('mag fainter than normal', fontsize=9.5)
draw(a1, 'yr'); a1.set_xlim(2010.5, 2020.3); a1.set_xticks(range(2011, 2021))
a1.legend(loc='lower right', ncol=3, frameon=False, fontsize=9.5, handletextpad=0.3, columnspacing=1.3)
a1.set_title('2010 to 2020', loc='left', fontsize=10.5, color=INK2, pad=6)
a1.annotate('Pan-STARRS: 18 nights at the normal level,\nOctober 2010 to March 2014', xy=(2012.3, 0.0), xytext=(2011.1, 0.42), fontsize=9.5, color=INK2, va='center')
a1.annotate('Gaia: 35 visits at the normal level,\nJuly 2015 to November 2019', xy=(2017.5, 0.0), xytext=(2016.4, 0.42), fontsize=9.5, color=INK2, va='center')
draw(a2, 'dt', lab=False); a2.set_xlim(datetime(2014, 1, 1), datetime(2015, 10, 15)); a2.xaxis.set_major_locator(mdates.MonthLocator(interval=2)); a2.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
a2.set_title('January 2014 to October 2015', loc='left', fontsize=10.5, color=INK2, pad=6)
L = dict(fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
a2.annotate('Gaia\n23 Oct 2014', xy=(datetime(2014, 10, 23), 0.90), xytext=(datetime(2014, 8, 5), 0.98), **L)
a2.annotate('Pan-STARRS z\n28 and 30 Oct', xy=(datetime(2014, 10, 29), 0.56), xytext=(datetime(2014, 8, 1), 0.36), **L)
a2.annotate('Pan-STARRS i\n4 Nov', xy=(datetime(2014, 11, 4), 0.75), xytext=(datetime(2014, 11, 25), 0.93), **L)
a2.annotate('Pan-STARRS i\n8 Jan 2015', xy=(datetime(2015, 1, 8), 0.54), xytext=(datetime(2015, 1, 2), 0.80), **L)
a2.annotate('Gaia\n17 Feb, 18 Mar', xy=(datetime(2015, 3, 3), 0.40), xytext=(datetime(2015, 3, 25), 0.62), **L)
a2.annotate('Gaia: normal\nfrom 22 Jul 2015', xy=(datetime(2015, 7, 22), 0.01), xytext=(datetime(2015, 7, 5), 0.30), **L)
a2.annotate('Pan-STARRS i\n18 Mar 2014', xy=(datetime(2014, 3, 18), 0.09), xytext=(datetime(2014, 3, 5), 0.36), **L)
fig.suptitle('WDJ0551−1230: Pan-STARRS also has the 2014–15 dimming that Gaia recorded', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.935, 'White dwarf at 215 pc (Gaia DR4 2998557775919008384). Gaia has it 0.9 mag below normal on 23 October 2014; Pan-STARRS, from the ground,\n'
         'has it 0.5 to 0.75 mag below normal on four nights from 28 October 2014 to 8 January 2015, corrected with 46 to 59 stars of similar\n'
         'brightness on the same exposures. Gaia has it at the normal level from July 2015 to the end of its public data. Down is fainter.',
         ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.80, bottom=0.05, hspace=0.30)
fig.savefig(f'{D}/wdj0551_2014.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj0551_2014.png')
