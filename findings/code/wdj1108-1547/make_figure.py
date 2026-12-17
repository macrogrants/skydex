#!/usr/bin/env python
"""Figure for WDJ1108-1547: every Pan-STARRS, DECam and Gaia epoch as magnitudes fainter than the quiet level, plus ZTF.

    uv run --with pandas --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj1108/make_figure.py

Reads epochs.csv (assemble.py) and the Pan-STARRS control (runs/dr4_Cfaint/vet/<id>/ps1_control.csv). Three panels with
the same magnitudes per inch: (1) Pan-STARRS + DECam + Gaia, (2) ZTF 45-day medians against comparison stars,
(3) Pan-STARRS comparison stars on the nights the target was measured.
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = D = '.'; SID = 3562532882197308288
BLUE, ORANGE, AQUA, VIOLET, GREY = '#257de0', '#f47230', '#00b894', '#7a52c7', '#8a8f98'
INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
E = pd.read_csv(f'{D}/epochs.csv'); C = pd.read_csv(f'{D}/ps1_control.csv')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
YLS = [(0.66, -0.22), (0.42, -0.22), (0.22, -0.22)]
fig, axes = plt.subplots(3, 1, figsize=(12, 10.4), sharex=True, gridspec_kw=dict(height_ratios=[a - b for a, b in YLS], hspace=0.42))
fig.patch.set_facecolor('white')
for ax, YL in zip(axes, YLS):
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.tick_params(length=0); ax.set_ylim(*YL); ax.axhline(0, color=AXIS, lw=1.0, zorder=1); ax.set_yticks([t for t in (-0.2, 0, 0.2, 0.4, 0.6) if t <= YL[0]])
a0, a1, a2 = axes
MK = {'g': 'o', 'r': 's', 'i': '^', 'z': 'D'}
P = E[E.survey == 'Pan-STARRS']
for b, mk in MK.items():
    q = P[P.band == b]
    a0.errorbar(q.yr, q.delta, yerr=q.err, fmt='none', ecolor=ORANGE, elinewidth=1.0, alpha=0.8, zorder=2)
    a0.scatter(q.yr, q.delta, s=46, marker=mk, color=ORANGE, edgecolor='white', linewidth=0.8, zorder=4, label=f'Pan-STARRS {b}')
q = E[E.survey == 'DECam']
a0.errorbar(q.yr, q.delta, yerr=q.err, fmt='none', ecolor=VIOLET, elinewidth=1.0, alpha=0.8, zorder=2)
a0.scatter(q.yr, q.delta, s=95, marker='*', color=VIOLET, edgecolor='white', linewidth=0.7, zorder=5, label='DECam g, r, i')
q = E[E.survey == 'Gaia']
a0.errorbar(q.yr, q.delta, yerr=q.err, fmt='none', ecolor=BLUE, elinewidth=0.9, alpha=0.7, zorder=2)
a0.scatter(q.yr, q.delta, s=30, color=BLUE, edgecolor='white', linewidth=0.6, zorder=3, label='Gaia G, one point per visit')
a0.legend(loc='upper right', ncol=3, frameon=False, fontsize=9.5, handletextpad=0.3, columnspacing=1.2, borderaxespad=0.2)
a0.set_title('Pan-STARRS nights, DECam nights and Gaia visits', loc='left', fontsize=10.5, color=INK2, pad=5)
a0.annotate('11 March 2014 (UT): faint in Pan-STARRS (Hawaii)\nand in DECam (Chile), 7 hours apart', xy=(2014.19, 0.47), xytext=(2015.0, 0.50), fontsize=9.5, color=INK2, va='center',
            arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.9))
a0.annotate('steady for three years', xy=(2016.05, -0.075), fontsize=9.5, color=INK2, ha='center', va='bottom')
q = E[E.survey == 'ZTF']
for b, filled in (('g', True), ('r', False)):
    w = q[q.band == b]
    a1.errorbar(w.yr, w.delta, yerr=w.err, fmt='none', ecolor=AQUA, elinewidth=0.9, alpha=0.75, zorder=2)
    a1.scatter(w.yr, w.delta, s=34, facecolor=AQUA if filled else 'white', edgecolor='white' if filled else AQUA, linewidth=0.6 if filled else 1.4, zorder=3 if filled else 4, label=f'ZTF {b}')
a1.legend(loc='upper left', ncol=2, frameon=False, fontsize=9.5, handletextpad=0.3, borderaxespad=0.2)
a1.set_title('ZTF, 45-day medians against comparison stars, relative to its own 2019–22 median. Comparison stars treated the same way scatter by 0.06–0.07,\nso ZTF is too noisy at this brightness to confirm or rule out fades of 0.1–0.2', loc='left', fontsize=10.5, color=INK2, pad=5)
for b, mk in MK.items():
    w = C[C.band == b]
    a2.errorbar(w.yr, w.comp_med, yerr=w.comp_sd / np.sqrt(w.n_comp), fmt='none', ecolor=GREY, elinewidth=1.0, alpha=0.8, zorder=2)
    a2.scatter(w.yr, w.comp_med, s=40, marker=mk, color=GREY, edgecolor='white', linewidth=0.7, zorder=3)
a2.set_title('Pan-STARRS check: median offset of 13 to 64 nearby stars of similar brightness on the same nights (same symbols as the top panel)', loc='left', fontsize=10.5, color=INK2, pad=5)
a2.set_xlim(2009.6, 2026.2); a2.set_xticks(range(2010, 2027, 2)); a2.set_xticks(range(2010, 2027), minor=True); a2.spines['bottom'].set_color(AXIS)
a0.set_ylabel('mag fainter than quiet level', fontsize=9.5); a1.set_ylabel('mag fainter', fontsize=9.5); a2.set_ylabel('mag', fontsize=9.5)
fig.suptitle('WDJ1108−1547: a white dwarf candidate that faded several times, by 0.1 to 0.5 mag', x=0.065, y=0.985, ha='left', fontsize=15, color=INK, fontweight='bold')
fig.text(0.065, 0.945, 'Gaia DR4 3562532882197308288, G 19.65 when quiet, 257 pc. Faint in 2012 and from late 2013 to March 2014, steady from mid-2014 to mid-2017,\n'
         'then fainter again from late 2017 to the end of Gaia DR4 (January 2020). The fades are about the same size in g, r, i and z.\n'
         'Each point is magnitudes fainter than that band\u2019s quiet level; down is fainter; the three panels share one scale.',
         ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.835, bottom=0.045)
fig.savefig(f'{D}/wdj1108_fades.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj1108_fades.png')
