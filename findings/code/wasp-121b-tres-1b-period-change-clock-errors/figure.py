"""Draws the three-panel figure from the csv files next to this script."""
import csv, os, sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = os.path.dirname(os.path.abspath(__file__)) + '/'; DAY = 86400.
rd = lambda f: list(csv.DictReader(open(D + f)))
INK, INK2, GRID, BLUE, ORANGE, GREY = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230', '#a9a9a9'
def off(jd): return (32 if jd < 2453736.5 else 33 if jd < 2454832.5 else 34) + 32.184
def qfit(E, y, s, d):
    A = np.vander(E / 1000, d + 1, increasing=True); w = 1 / s ** 2; return np.linalg.solve((A * w[:, None]).T @ A, (A * w[:, None]).T @ y)
yr = lambda jd: 2000 + (jd - 2451544.5) / 365.25
fig, ax = plt.subplots(3, 1, figsize=(8.4, 9.6), dpi=130); plt.rcParams['font.family'] = 'DejaVu Sans'
def panel(a, E, y, s, bad, y_fix, P, T0, title, note, ylim):
    ref = qfit(E, y_fix, s, 1); L = lambda e: ref[0] + ref[1] * e / 1000; X = yr(T0 + P * E); g = ~bad
    a.axhline(0, color=INK2, lw=.8)
    a.errorbar(X[g], y[g] - L(E[g]), s[g], fmt='o', ms=3.6, color=GREY, ecolor='#d4d4d4', elinewidth=.8, mec='white', mew=.4, zorder=2, label='Other published times')
    e = np.linspace(E.min(), E.max(), 300); c = np.vander(e / 1000, 3, increasing=True)
    a.plot(yr(T0 + P * e), c @ qfit(E, y, s, 2) - L(e), color=ORANGE, lw=2, zorder=3); a.plot(yr(T0 + P * e), c @ qfit(E, y_fix, s, 2) - L(e), color=BLUE, lw=2, zorder=3)
    a.errorbar(X[bad], y[bad] - L(E[bad]), s[bad], fmt='o', ms=7, color=ORANGE, mec='white', mew=1, elinewidth=1.4, zorder=5, label='Suspect time, as used')
    a.errorbar(X[bad], y_fix[bad] - L(E[bad]), s[bad], fmt='s', ms=6.5, color=BLUE, mec='white', mew=1, elinewidth=1.4, zorder=6, label='Same time, clock corrected')
    a.set_ylim(*ylim); a.set_title(title, loc='left', fontsize=11.5, color=INK, fontweight='bold', pad=20); a.text(0, 1.025, note, transform=a.transAxes, fontsize=9.6, color=INK2)
    a.set_ylabel('Transit early (−) or late (+), seconds', fontsize=8.8, color=INK2); a.grid(axis='y', color=GRID, lw=.8); a.set_axisbelow(True); a.tick_params(colors=INK2, labelsize=9)
    for k in ('top', 'right'): a.spines[k].set_visible(False)
    for k in ('left', 'bottom'): a.spines[k].set_color('#cfcfcf')
r = [q for q in rd('adams2024_table5_rows.csv') if q['planet'] == 'WASP-121b']; P, T0 = 1.27492474, 2459223.80556
E = np.array([int(q['epoch']) for q in r]) * 1.; y = (np.array([float(q['t_mid']) for q in r]) - T0 - P * E) * DAY; s = np.array([float(q['err_d']) for q in r]) * DAY
bad = E == E.min(); f = y.copy(); f[bad] += (2456635.70832 - 2456635.70909) * DAY
panel(ax[0], E, y, s, bad, f, P, T0, 'WASP-121 b, times used by Adams et al. 2024', 'Period change +13.9 ± 3.3 ms/yr as used, +3.7 ± 3.1 with the 2013 time as first printed', (-190, 190))
k = rd('kutluay2026_fig7_wasp121_digitised.csv'); P, T0 = 1.274924994, 2458119.720610
E = np.array([int(q['epoch']) for q in k]) * 1.; y = np.array([float(q['o_minus_c_s']) for q in k]); s = np.array([float(q['err_s']) for q in k]); bad = np.array([q['kind'] == 'literature' for q in k]) & (E == 1667); f = y.copy(); f[bad] -= 89.7
panel(ax[1], E, y, s, bad, f, P, T0, 'WASP-121 b, times plotted by Kutluay et al. 2026', 'Period change +18.3 ± 4.1 ms/yr as plotted (15.1 printed), +4.3 ± 1.6 with two JWST times as first printed', (-125, 145))
r = [q for q in rd('adams2024_table5_rows.csv') if q['planet'] == 'TrES-1b']; P, T0 = 3.03006986, 2457868.26528
E = np.array([int(q['epoch']) for q in r]) * 1.; T = np.array([float(q['t_mid']) for q in r]); y = (T - T0 - P * E) * DAY; s = np.array([float(q['err_d']) for q in r]) * DAY
bad = np.array([any(z in q['source'] for z in ('2004ApJ', '2005ApJ', '2007ApJ...657', '2007PASJ')) for q in r]); f = y.copy(); f[bad] += np.array([off(t) for t in T[bad]])
panel(ax[2], E, y, s, bad, f, P, T0, 'TrES-1 b, times used by Adams et al. 2024', 'Period change −16.5 ± 4.9 ms/yr as used, −8.0 ± 4.5 with 21 early times moved from UTC to TDB', (-330, 330))
ax[2].set_xticks(range(2004, 2024, 3)); h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc='upper center', ncol=3, frameon=False, fontsize=10, labelcolor=INK, bbox_to_anchor=(.5, .995))
fig.text(.5, .008, 'Zero line: constant period fitted to the corrected times. Curves: best-fitting changing period, orange as used, blue corrected.', ha='center', fontsize=8.8, color=INK2)
fig.tight_layout(rect=(0, .02, 1, .965), h_pad=1.6); fig.savefig(sys.argv[1] if len(sys.argv) > 1 else 'figure.png')
