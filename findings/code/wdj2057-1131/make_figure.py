#!/usr/bin/env python
"""Figure for WDJ2057+1131 (Gaia DR4 1756922549286313472): brightness from 2010 to 2026 in Pan-STARRS, Gaia, ZTF and ATLAS.

    uv run --with pandas --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj2057/make_figure.py

Reads epochs.csv from assemble.py. Down is fainter. Zero is the level from mid-2019 to early 2022 for Gaia, ZTF and ATLAS
(each survey's own; Gaia from its four visits after 2019.4). Pan-STARRS ended in 2014 and overlaps none of them: its zero
is its own nights outside the second half of 2012, so its height against the other surveys is not known.
Top: Pan-STARRS nights (error < 0.08), Gaia visits, ZTF 60-day medians (error < 0.08), ATLAS half-years (error < 0.15; this leaves out
one orange point, early 2023, 26 exposures, error 0.33). Bottom: ZTF nights (error < 0.15) and ATLAS 30-day bins (error
< 0.2) around the fade. Writes wdj2057_2010_2026.png.
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from datetime import datetime, timedelta
D = '.'
BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00b894', '#7a52c7'
INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
E = pd.read_csv(f'{D}/epochs.csv'); E['dt'] = [datetime(1858, 11, 17) + timedelta(days=float(m)) for m in E.mjd]
P = E[(E.survey == 'Pan-STARRS') & (E.err < 0.08)]; G = E[E.survey == 'Gaia']
Zb = E[(E.survey == 'ZTF') & (E.kind == 'bin60') & (E.err < 0.08)]; Zn = E[(E.survey == 'ZTF') & (E.kind == 'night') & (E.err < 0.15)]
Ah = E[(E.survey == 'ATLAS') & (E.kind == 'half') & (E.err < 0.15)]; Am = E[(E.survey == 'ATLAS') & (E.kind == 'bin30') & (E.err < 0.2)]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 9.2)); fig.patch.set_facecolor('white'); MK = {'g': 'o', 'r': 's', 'i': '^', 'z': 'D'}
def base(ax):
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS); ax.axhline(0, color=AXIS, lw=1.0, zorder=1); ax.set_ylabel('mag fainter than usual', fontsize=9.5)
def pts(ax, q, x, color, filled, s, label, z=4, bars=True):
    if bars: ax.errorbar(q[x], q.off, yerr=q.err, fmt='none', ecolor=color, elinewidth=0.8, alpha=0.6, zorder=z - 1)
    ax.scatter(q[x], q.off, s=s, facecolor=color if filled else 'white', edgecolor='white' if filled else color, linewidth=0.6 if filled else 1.2, zorder=z, label=label)
base(a1)
pts(a1, Zb[Zb.band == 'g'], 'yr', ORANGE, False, 30, 'ZTF g, 60-day medians', 3); pts(a1, Zb[Zb.band == 'r'], 'yr', ORANGE, True, 34, 'ZTF r, 60-day medians', 3)
pts(a1, Ah[Ah.band == 'c'], 'yr', VIOLET, False, 40, 'ATLAS cyan, half-years'); pts(a1, Ah[Ah.band == 'o'], 'yr', VIOLET, True, 46, 'ATLAS orange, half-years')
pts(a1, G, 'yr', BLUE, True, 30, 'Gaia G, one point per visit')
for b, mk in MK.items():
    q = P[P.band == b]; a1.errorbar(q.yr, q.off, yerr=q.err, fmt='none', ecolor=AQUA, elinewidth=0.9, alpha=0.8, zorder=3); a1.scatter(q.yr, q.off, s=56, marker=mk, color=AQUA, edgecolor='white', linewidth=0.8, zorder=5, label=f'Pan-STARRS {b}')
a1.set_ylim(0.78, -0.42); a1.set_xlim(2009.9, 2027.2); a1.set_xticks(range(2010, 2028))
a1.legend(loc='lower left', bbox_to_anchor=(0.0, -0.02), ncol=3, frameon=False, fontsize=9.2, handletextpad=0.3, columnspacing=1.2)
a1.set_title('2010 to 2026', loc='left', fontsize=10.5, color=INK2, pad=6)
L = dict(fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
a1.annotate('faded in May 2022', xy=(2022.42, 0.20), xytext=(2019.3, 0.33), **L)
base(a2)
q = Zn[Zn.band == 'g']; a2.scatter(q.dt, q.off, s=14, facecolor='white', edgecolor=ORANGE, linewidth=0.8, alpha=0.9, zorder=2, label='ZTF g, nightly')
q = Zn[Zn.band == 'r']; a2.scatter(q.dt, q.off, s=14, color=ORANGE, edgecolor='none', alpha=0.85, zorder=2, label='ZTF r, nightly')
pts(a2, Am[Am.band == 'c'], 'dt', VIOLET, False, 40, 'ATLAS cyan, 30-day bins'); pts(a2, Am[Am.band == 'o'], 'dt', VIOLET, True, 46, 'ATLAS orange, 30-day bins')
a2.set_ylim(1.05, -0.55); a2.set_xlim(datetime(2021, 3, 1), datetime(2024, 1, 31)); a2.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10))); a2.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
a2.legend(loc='lower left', ncol=4, frameon=False, fontsize=9.2, handletextpad=0.3, columnspacing=1.2)
a2.set_title('March 2021 to January 2024', loc='left', fontsize=10.5, color=INK2, pad=6)
fig.suptitle('WDJ2057+1131: a white dwarf candidate 0.3 to 0.4 mag fainter since May 2022', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.938, 'Gaia DR4 1756922549286313472, about 256 pc. Level from mid-2019 to April 2022, then 0.36 mag fainter in ZTF g and r and 0.38 to 0.40 mag in\n'
         'ATLAS cyan and orange, where three comparison stars measured on the same exposures stay level. Still about 0.3 mag down in 2025 (ZTF) and\n'
         '2026 (ATLAS). Down is fainter; zero is each survey\'s level from mid-2019 to early 2022. Pan-STARRS overlaps no other survey: its zero is its own.',
         ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.81, bottom=0.05, hspace=0.28)
fig.savefig(f'{D}/wdj2057_2010_2026.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj2057_2010_2026.png')
