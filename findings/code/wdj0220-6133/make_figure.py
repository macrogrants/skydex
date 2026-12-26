"""Draws the figure of the entry from the three data files. usage: make_figure.py out.webp"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from measure import *
INK, SOFT, GRID, BLUE, PALE, ORANGE, AQUA = '#191919', '#666666', '#e6e6e6', '#257de0', '#84b9f3', '#f47230', '#00b894'
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': '#bdbdbd', 'axes.linewidth': .8, 'axes.titlesize': 10.5, 'axes.titlelocation': 'left'})
fig = plt.figure(figsize=(9.2, 7.6), dpi=130); g = fig.add_gridspec(2, 2, height_ratios=(1.75, 1), hspace=.34, wspace=.2, left=.07, right=.98, top=.95, bottom=.07); a, b, c = fig.add_subplot(g[0, :]), fig.add_subplot(g[1, 0]), fig.add_subplot(g[1, 1])
for x in (a, b, c): x.spines[['top', 'right']].set_visible(False)
w, y, i = mean(S, ('60227', '60229')); F = Fit(w, y, i); v0 = 1175; bins = np.exp(np.arange(np.log(3850), np.log(5950), 600/C)); mid = np.sqrt(bins[1:]*bins[:-1])
def binned(x, f, W): k = np.digitize(x, bins) - 1; ok = (k >= 0) & (k < len(mid)); s = np.bincount(k[ok], W[ok], len(mid)); n = np.bincount(k[ok], minlength=len(mid)); s = np.where(n > .6*np.median(n), s, np.nan); return np.bincount(k[ok], (f*W)[ok], len(mid))/s, s**-.5   # bins lost to sky lines stay empty
t, e = binned(F.w/(1 + v0/C), F.y/F.cont, F.c**2); R = np.exp(LT); one = np.ones(len(R))
a.fill_between(mid, t - e, t + e, color=BLUE, alpha=.18, lw=0)
for f, off, col, name in ((t, 0, BLUE, 'WDJ0220-6133, moved back by 1,175 km/s'), (binned(R, 1 - T[SURV[0]], one)[0], -.78, ORANGE, 'J1235-3752, identified as a survivor by El-Badry et al. (2023)'), (binned(R, 1 - T['J0818+0102'], one)[0], -1.42, AQUA, 'J0818+0102, a hot DQ (hot white dwarf with carbon)')):
    a.plot(mid, f + off, color=col, lw=1.7, solid_joinstyle='round'); a.text(5945, (1.27 if off == 0 else 1.14) + off, name, ha='right', va='bottom', fontsize=9.5)
for l in (3921, 4268, 4375, 4413, 4621, 5035, 5147, 5340, 5655): a.plot([l, l], [1.47, 1.53], color=SOFT, lw=1.2)
a.text(4828, 1.5, 'ticks: ionised carbon', ha='center', va='center', fontsize=8.5, color=SOFT)
a.plot([5985, 5985], [.55, 1.05], color=INK, lw=1.6, solid_capstyle='butt'); a.text(5994, .8, '50% of the light', rotation=90, va='center', fontsize=8.5)
a.set_xlim(3850, 6030); a.set_ylim(-.85, 1.56); a.set_yticks([]); a.set_xlabel('Wavelength at rest (angstrom, vacuum)'); a.set_title('Spectrum divided by its smooth part, stars offset downwards'); a.spines['left'].set_visible(False)
for n, col, lab in (('60227', BLUE, '10 October 2023'), ('60229', PALE, '12 October 2023')): b.plot(V, Fit(*mean(S, (n,))).scan(SURV[1]), color=col, lw=1.7, label=lab)
b.axhline(0, color='#bdbdbd', lw=.8); b.set_xlim(-3000, 3000); b.set_xlabel('Assumed velocity (km/s, positive = receding)'); b.set_title('Match with the survivor model (sigma)'); b.legend(frameon=False, fontsize=9, loc='upper left', handlelength=1.6); b.grid(axis='y', color=GRID, lw=.8); b.set_axisbelow(True)
G = np.array([[-.0548755604, -.8734370902, -.4838350155], [.4941094279, -.4448296300, .7469822445], [-.8676661490, -.1980763734, .4559837762]]); p, q = np.radians([35.20994, -61.56228]); u = np.array([np.cos(q)*np.cos(p), np.cos(q)*np.sin(p), np.sin(q)])
pm = 40.697*np.array([-np.sin(p), np.cos(p), 0]) + 68.685*np.array([-np.sin(q)*np.cos(p), -np.sin(q)*np.sin(p), np.cos(q)]); D = np.linspace(.05, 4, 200); sp = lambda rv: [np.linalg.norm(G@(rv*u + 4.74047*d*pm) + [12.9, 245.6, 7.78]) for d in D]
c.fill_between(D, sp(1100), sp(1300), color=BLUE, alpha=.18, lw=0); c.plot(D, sp(1200), color=BLUE, lw=1.8); c.fill_between([0, 4], 500, 610, color='#cfcfcf', lw=0); c.text(3.95, 555, 'speed needed to leave the Galaxy', ha='right', va='center', fontsize=9); c.text(1.75, 1560, 'WDJ0220-6133', ha='right', fontsize=9)
c.set_xlim(0, 4); c.set_ylim(0, 2000); c.set_yticks([0, 500, 1000, 1500, 2000], ['0', '500', '1,000', '1,500', '2,000']); c.grid(axis='y', color=GRID, lw=.8); c.set_axisbelow(True); c.set_xlabel('Assumed distance (kpc; not measured)'); c.set_title('Speed through the Galaxy (km/s)')
fig.savefig('/dev/stdout' if len(sys.argv) < 2 else sys.argv[1], pil_kwargs=dict(quality=88, method=6))
