"""make_figure.py: the figure of the entry, from the tables in this folder.
Top: the star on Harvard plates in 1909 and 1939, as a fraction of the 9th-magnitude star 59 arcsec south of it.
Middle: Gaia DR4 G at every visit and ZTF g season medians. Bottom: ASAS-SN monthly medians (its aperture also holds neighbours).
Run: uv run --with numpy --with pandas --with matplotlib --with pillow python make_figure.py"""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as md
ink, mut, sf, blue, org, teal, rule = '#0b0b0b', '#52514e', '#fcfcfb', '#2a78d6', '#eb6834', '#1b7f79', '#c9c8c3'
p = pd.read_csv('plates.csv'); p['t'] = pd.to_datetime(p.date_utc)
p = p[~p.wide_field & ~p.garbage]; st = p.status.fillna('')
p['open'] = (((p.snr-p.snr3).abs() > 5) & (st == '')) | st.str.startswith('not counted') | st.str.contains('doubled|trailed')   # uncertain plates: open symbols
G = pd.read_csv('gaia_visits.csv'); Z = pd.read_csv('ztf_seasons.csv'); A = pd.read_csv('asassn_monthly.csv')
fig = plt.figure(figsize=(10.6, 10.2), facecolor=sf); gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.05, 0.8], hspace=0.30, wspace=0.05)
a1, a2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]); a3 = fig.add_subplot(gs[1, :]); a4 = fig.add_subplot(gs[2, :], sharex=a3)
for a in (a1, a2, a3, a4):
    a.set_facecolor(sf); a.grid(True, color='#e4e3df', lw=0.6); a.tick_params(colors=mut, labelsize=8.5)
    for s in a.spines.values(): s.set_color(rule)
for a, (t0, t1, ttl) in zip((a1, a2), (('1909-10-01', '1910-01-29', '1909: bright from 1 to 20 December'), ('1939-08-24', '1939-10-12', '1939: bright on 1 and 15 September'))):
    q = p[(p.t > t0) & (p.t < t1)]; g, o = q[~q.open], q[q.open]; a.axhline(0, color=rule, lw=0.8)
    a.errorbar(g.t, g.ratio_to_nb, g.ratio_err, fmt='o', ms=6, color=blue, mec=sf, mew=0.7, lw=1.0, zorder=4, label='one plate')
    a.errorbar(o.t, o.ratio_to_nb, o.ratio_err, fmt='o', ms=6, mfc=sf, mec=blue, mew=1.3, ecolor=blue, lw=1.0, zorder=4, label='trailed, doubled or otherwise uncertain plate')
    a.set_title(ttl, loc='left', fontsize=10, color=ink); a.set_xlim(pd.Timestamp(t0), pd.Timestamp(t1)); a.set_ylim(-0.3, 1.3)
    a.xaxis.set_major_formatter(md.DateFormatter('%-d %b')); a.xaxis.set_major_locator(md.DayLocator(bymonthday=[1, 15]) if '1909' in t0 else md.DayLocator(bymonthday=[1, 8, 15, 22]))
a2.tick_params(labelleft=False); a1.legend(loc='center left', fontsize=8, frameon=False, labelcolor=ink)
a1.set_ylabel("image at the star's position, as a fraction of\nthe 9th-magnitude star 59 arcsec south", color=mut, fontsize=8.8)
for a in (a3, a4): a.axvspan(2017.21, 2017.56, color='#efeeea', zorder=0)
a3.errorbar(G.year, G.g_mag, G.g_mag_err, fmt='o', ms=4.6, color=mut, mec=sf, mew=0.6, lw=0.9, label='Gaia DR4, G, each visit', zorder=4)
a3.errorbar(Z.year, Z.g_median, Z.g_median_err, fmt='o', ms=7.2, mfc=sf, mec=blue, mew=1.6, ecolor=blue, lw=1.2, label='ZTF g, season median', zorder=5)
a3.set_ylim(16.85, 15.45); a3.set_ylabel('magnitude (fainter is lower)', color=mut, fontsize=8.8); a3.legend(loc='upper right', fontsize=8.5, frameon=False, labelcolor=ink)
a3.annotate('not observed:\n17 Mar to 23 Jul 2017', xy=(2017.15, 15.56), ha='right', va='top', fontsize=8, color=mut)
a3.set_title('2014 to 2026: 0.9 mag brighter after the 2017 gap, then years of fading', loc='left', fontsize=10, color=ink); a3.tick_params(labelbottom=False)
for b, c, mk in (('V', org, 's'), ('g', teal, '^')):
    x = A[A.band == b]; a4.errorbar(x.year, x.flux_mjy, x.err, fmt=mk, ms=5, color=c, mec=sf, mew=0.6, lw=0.9, label=f'ASAS-SN {b}, monthly median', zorder=4)
a4.set_ylabel('ASAS-SN flux in its aperture\n(mJy; includes neighbours)', color=mut, fontsize=8.8); a4.legend(loc='upper right', fontsize=8.5, frameon=False, labelcolor=ink)
a4.set_xlim(2014.4, 2027.1); a4.set_xticks(range(2015, 2028)); a4.set_xlabel('year', color=mut, fontsize=9)
fig.suptitle('WDJ0416+4002 (Gaia DR4 227766037015779200): outbursts in 1909 and 1939, a brightening in 2017', x=0.125, ha='left', fontsize=11.5, color=ink, y=0.925)
fig.savefig('figure.png', dpi=150, bbox_inches='tight', facecolor=sf)
from PIL import Image
Image.open('figure.png').save('../../assets/wdj0416-4002/figure.webp', quality=90); print('figure written')
