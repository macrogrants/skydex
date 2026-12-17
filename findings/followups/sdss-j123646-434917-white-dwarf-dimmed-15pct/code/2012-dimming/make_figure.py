#!/usr/bin/env python
"""Figure for SDSS J123646.98+434917.8 (Gaia DR4 1540632634823343232): the 2012 dimming in PTF and Pan-STARRS next to the 2018 one in Gaia.

    uv run --with pandas --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj1236/make_figure.py

Reads epochs.csv from assemble.py. Both panels use the same magnitudes per inch; down is fainter. Writes wdj1236_2012.png.
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from datetime import datetime, timedelta
D = '.'
BLUE, ORANGE, AQUA, VIOLET, GREY = '#257de0', '#f47230', '#00b894', '#7a52c7', '#8a8f98'
INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
E = pd.read_csv(f'{D}/epochs.csv'); E = E[E.err < 0.15].copy()
E['dt'] = [datetime(1858, 11, 17) + timedelta(days=float(m)) for m in E.mjd]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 8.8)); fig.patch.set_facecolor('white')
MK = {'g': 'o', 'r': 's', 'i': '^', 'z': 'D'}
def draw(ax, x, lab=True):
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS); ax.axhline(0, color=AXIS, lw=1.0, zorder=1)
    q = E[E.survey == 'Gaia']; ax.errorbar(q[x], q.delta, yerr=q.err, fmt='none', ecolor=BLUE, elinewidth=0.9, alpha=0.7, zorder=2)
    ax.scatter(q[x], q.delta, s=30, color=BLUE, edgecolor='white', linewidth=0.6, zorder=3, label='Gaia G, one point per visit' if lab else None)
    q = E[E.survey == 'PTF']; ax.errorbar(q[x], q.delta, yerr=q.err, fmt='none', ecolor=ORANGE, elinewidth=0.9, alpha=0.7, zorder=2)
    ax.scatter(q[x], q.delta, s=34, color=ORANGE, edgecolor='white', linewidth=0.6, zorder=3, label='PTF R, one point per night' if lab else None)
    for b, mk in MK.items():
        q = E[(E.survey == 'Pan-STARRS') & (E.band == b)]; ax.errorbar(q[x], q.delta, yerr=q.err, fmt='none', ecolor=AQUA, elinewidth=0.9, alpha=0.8, zorder=2)
        ax.scatter(q[x], q.delta, s=58, marker=mk, color=AQUA, edgecolor='white', linewidth=0.8, zorder=4, label=f'Pan-STARRS {b}' if lab else None)
    ax.set_ylim(0.85, -0.3); ax.set_ylabel('mag fainter than normal', fontsize=9.5)
draw(a1, 'yr'); a1.set_xlim(2009.0, 2020.3); a1.set_xticks(range(2009, 2021))
a1.legend(loc='lower right', ncol=3, frameon=False, fontsize=9.5, handletextpad=0.3, columnspacing=1.3)
a1.annotate('2012: 0.33 to 0.64 mag fainter\non 16 of 17 nights, Jan to May\n(Pan-STARRS, then PTF)', xy=(2012.45, 0.52), xytext=(2013.0, 0.62), fontsize=9.5, color=INK2, va='center')
a1.annotate('2018: 0.19 mag fainter\n(Gaia; posted to Skydex\nby V. Mathur, with ZTF)', xy=(2018.57, 0.19), xytext=(2016.25, 0.45), fontsize=9.5, color=INK2, va='center', arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
a1.set_title('2009 to 2020', loc='left', fontsize=10.5, color=INK2, pad=6)
draw(a2, 'dt', lab=False); a2.set_xlim(datetime(2011, 12, 15), datetime(2012, 6, 20)); a2.xaxis.set_major_locator(mdates.MonthLocator()); a2.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
a2.set_title('The 2012 event, night by night', loc='left', fontsize=10.5, color=INK2, pad=6)
a2.annotate('Pan-STARRS z\n15 Jan', xy=(datetime(2012, 1, 15), 0.59), xytext=(datetime(2011, 12, 22), 0.30), fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
a2.annotate('Pan-STARRS i\n11 Feb', xy=(datetime(2012, 2, 11), 0.64), xytext=(datetime(2012, 2, 20), 0.36), fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
a2.annotate('PTF R, 15 nights\n31 Mar to 29 May', xy=(datetime(2012, 4, 21), 0.44), xytext=(datetime(2012, 4, 12), 0.12), fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
fig.suptitle('SDSS J1236+4349: a deeper, longer dimming in 2012, six years before the 2018 one', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.935, 'White dwarf at 258 pc (Gaia DR4 1540632634823343232). Two ground telescopes on different mountains, Pan-STARRS and PTF, have it\n'
         '0.33 to 0.64 mag below normal on 16 of 17 nights in early 2012; both are corrected with stars of similar brightness on the same exposures,\n'
         'whose typical scatter is 0.04 to 0.10 mag. It was normal in g and i in March 2011 and again by March 2013. Down is fainter.',
         ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.80, bottom=0.05, hspace=0.30)
fig.savefig(f'{D}/wdj1236_2012.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj1236_2012.png')
