"""Draws the figure from measurements.csv, atlas.csv and decam.csv. usage: python make_figure.py figure.webp"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
P, T0, OFF = 72.2855 / 1440, 2456800.0, 2458029.0        # T0: a time of maximum light to within 0.02 cycle
INK, SOFT, BLUE, ORANGE, GREY = '#191919', '#666666', '#257de0', '#f47230', '#a8a8a8'
plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.edgecolor': '#c8c8c8', 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False})
d = pd.read_csv('measurements.csv'); fig, ax = plt.subplots(4, 1, figsize=(8.4, 11.6), height_ratios=[1, 1, 1.1, 1.2], constrained_layout=True)
def fold(a, q, y, color, size=26):
    p = ((q.bjd_tdb - T0) / P) % 1
    for k in (0, 1): a.scatter(p + k, y, s=size, color=color, edgecolor='white', linewidth=.6, zorder=3)
def dress(a, title, ylabel):
    a.set_title(title, loc='left', fontsize=11.5, color=INK); a.set_ylabel(ylabel); a.grid(axis='y', color='#ececec', lw=.8); a.set_axisbelow(True)

q = d[d.survey == 'Gaia']; fold(ax[0], q, q.flux / q.flux.mean(), BLUE); dress(ax[0], 'Gaia, 2014 to 2017: the star alone', 'light / average'); ax[0].set_ylim(0, None)
q = d[d.survey == 'WISE pair']; fold(ax[1], q[q.bjd_tdb > OFF], q[q.bjd_tdb > OFF].flux, GREY, 18); fold(ax[1], q[q.bjd_tdb < OFF], q[q.bjd_tdb < OFF].flux, BLUE)
dress(ax[1], 'WISE 3.4 micron: both stars together', 'WISE counts'); ax[1].set_ylim(0, 640)
ax[1].scatter([], [], s=26, color=BLUE, label='2010 to September 2017'); ax[1].scatter([], [], s=18, color=GREY, label='February 2018 to 2024'); ax[1].legend(loc='upper center', ncol=2, frameon=False, fontsize=10, labelcolor=SOFT)
for a in ax[:2]: a.set_xlim(0, 2); a.set_xlabel('cycles of 72.2855 minutes (two shown)')

a = ax[2]; s = pd.read_csv('atlas.csv'); on = s[s.mjd_start_utc < 58024].groupby('band').flux_uJy.mean(); s = s[s.mjd_start_utc.between(57999, 58072)]; day0 = pd.Timestamp('1858-11-17')
a.axvspan(pd.Timestamp('2017-09-27 14:08'), pd.Timestamp('2017-10-05 12:02'), color='#e3e3e3', zorder=0); a.axhline(1, color='#c8c8c8', lw=1, ls=(0, (4, 3)), zorder=1)
for b, col, name in (('c', BLUE, 'blue-green filter'), ('o', ORANGE, 'orange filter')):
    q = s[s.band == b]; k = on[b]; a.errorbar(day0 + pd.to_timedelta(q.mjd_start_utc, unit='D'), q.flux_uJy / k, q.flux_err_uJy / k, fmt='o', ms=5.5, color=col, mec='white', mew=.6, lw=1, zorder=3, label=name)
a.set_xlim(pd.Timestamp('2017-09-03'), pd.Timestamp('2017-11-13')); a.set_ylim(-.9, 3.8); a.xaxis.set_major_locator(mdates.DayLocator(bymonthday=(1, 15))); a.xaxis.set_major_formatter(mdates.DateFormatter('%-d %b')); dress(a, 'ATLAS, autumn 2017: the switch-off, single exposures', 'light / old average')
a.text(pd.Timestamp('2017-10-06 12:00'), 2.35, 'went dark between\n27 September and 5 October', va='center', color=SOFT, fontsize=10); a.legend(loc='upper right', ncol=2, frameon=False, fontsize=10, labelcolor=SOFT)

a = ax[3]; yr = lambda m: 2017 + (m - 57754) / 365.25; g = d[d.survey == 'Gaia']
a.scatter(yr(g.bjd_tdb - 2400000.5), 25.6237 - 2.5 * np.log10(g.flux), s=14, color=GREY, label='Gaia G', zorder=2)
c = pd.read_csv('decam.csv')
for b, col in (('g', BLUE), ('r', ORANGE)):
    q = c[c.band == b]; on = q[q.mjd_utc < 58050]; off = q[(q.mjd_utc > 58050) & q.second_star_uJy.notna()]
    a.scatter(yr(on.mjd_utc), 23.9 - 2.5 * np.log10(on.star_uJy), s=34, color=col, edgecolor='white', linewidth=.6, label=f'DECam {b}', zorder=3)
    e = 1.0857 * off.second_scatter_other_angles_uJy / off.second_star_uJy; a.errorbar(yr(off.mjd_utc), 23.9 - 2.5 * np.log10(off.second_star_uJy), e, fmt='o', ms=6, color=col, mec='white', mew=.6, lw=1.2, zorder=3)
a.axvline(yr(58027.5), color='#c8c8c8', lw=2, zorder=0); a.text(yr(58095), 17.5, 'went dark', va='top', color=SOFT, fontsize=10); a.text(2022.3, 23.1, 'faint blue source at its place\n(none measured 2019 to mid-2025)', ha='center', va='center', color=SOFT, fontsize=10)
a.set_ylim(24.7, 16.8); a.set_xlim(2014.2, 2026.9); dress(a, 'The star alone, year by year (DECam i and z frames not drawn)', 'magnitude (fainter downwards)'); a.legend(loc='center right', frameon=False, fontsize=10, labelcolor=SOFT)
fig.savefig(sys.argv[1], dpi=110, pil_kwargs=dict(quality=88))
