"""Draws the figure from exposures.csv. usage: make_figure.py out.webp   (needs numpy, scipy, matplotlib, pillow)"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from measure import *
INK, SOFT, GRID, BLUE, ORANGE = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230'
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': '#bdbdbd', 'axes.linewidth': .8, 'axes.titlesize': 10.5, 'axes.titlelocation': 'left', 'axes.titlecolor': INK})
fig = plt.figure(figsize=(9.6, 7.4), dpi=125); g = fig.add_gridspec(3, 2, height_ratios=(1, 1, .95), hspace=.5, wspace=.12, left=.065, right=.985, top=.93, bottom=.075); w, y, v = load(); m, s = stack3(y, v)
def norm(f, W, lo, hi, step):
    """light divided by a smooth curve (line regions left out), in steps"""
    q = (w > lo - 60) & (w < hi + 60) & (W > 0); u = (w - (lo + hi)/2)/((hi - lo)/2); k = q & ~np.any([np.abs(w - a*(1 + VHE/C)) < a*700/C for a in HE.values()], 0) & ~np.any([np.abs(w - a) < 2.5*t for a, t in STAR.values()], 0) & ~((w > SODIUM[0]) & (w < SODIUM[1])); c = np.polyfit(u[k], f[k], 5, w=np.sqrt(W[k])); m = np.polyval(c, u); e = np.arange(lo, hi + step/2, step); j = np.digitize(w, e) - 1; ok = q & (j >= 0) & (j < len(e) - 1); n = len(e) - 1; S = np.bincount(j[ok], (W*m**2)[ok], n); S = np.where(S > 0, S, np.nan); return (e[1:] + e[:-1])/2, np.bincount(j[ok], (f/m*W*m**2)[ok], n)/S
for (r, c), lo, hi in (((0, 0), 4400, 4560), ((0, 1), 5800, 5960), ((1, 0), 6480, 6720), ((1, 1), 7000, 7130)):
    a = fig.add_subplot(g[r, c]); st = 4.
    for f, W, col, lab in ((m, s, BLUE, 'exposures 1 to 3'), (y[3], v[3], ORANGE, 'exposure 4')): x, t = norm(f, W, lo, hi, st); a.step(x, t, where='mid', color=col, lw=1.6, label=lab)
    for n, l in HE.items():
        if lo < l < hi: a.plot([l, l], [1.58, 1.65], color=INK, lw=1.4); a.text(l + (hi - lo)*.012, 1.615, 'helium ' + n[-4:], va='center', fontsize=8.5)
    if lo < 6564 < hi: a.plot([6564.6]*2, [1.58, 1.65], color=SOFT, lw=1.4); a.text(6567.5, 1.615, 'hydrogen', va='center', fontsize=8.5, color=SOFT)
    if lo < 5890 < hi: [a.plot([z, z], [.75, .82], color=SOFT, lw=1.4) for z in (5891.6, 5897.6)]; a.text(5900, .785, 'sodium', va='center', fontsize=8.5, color=SOFT)
    a.axhline(1, color='#bdbdbd', lw=.8, zorder=0); a.set_xlim(lo, hi); a.set_xticks(np.arange(lo, hi, 40)); a.set_ylim(.72, 1.7); a.set_yticks((.75, 1, 1.25, 1.5)); a.spines[['top', 'right']].set_visible(False)
    if c: a.set_yticklabels([])
    if r: a.set_xlabel('Wavelength (angstrom, vacuum)')
    if (r, c) == (0, 0): a.set_title('Light divided by its smooth part'); fig.legend(*a.get_legend_handles_labels(), frameon=False, fontsize=9, loc='upper right', ncol=2, bbox_to_anchor=(.99, .985), handlelength=1.6)
a = fig.add_subplot(g[2, :]); names = list(HE) + ['G band', 'Mg b', 'Fe 5271', 'Ca II 8544', 'Ca II 8664']
for i, n in enumerate(names):
    c = (HE[n] if n in HE else STAR[n][0]); mu, sg = (c*(1 + VHE/C), c*SHE/C) if n in HE else (c*(1 + VSTAR/C), STAR[n][1]); r, e = ratio(np.array([strength(w, y[k], v[k], c, mu, sg) for k in range(4)])); a.errorbar(i + .4*(n not in HE), r, e, fmt='o' if n in HE else 's', ms=7, color=INK if n in HE else '#8a8a8a', lw=1.6)
a.axhline(1, color='#8a8a8a', lw=1); a.set_xlim(-.6, 10.9); a.set_ylim(0, 2.15); a.set_yticks((0, .5, 1, 1.5, 2)); a.set_xticks([i + .4*(i > 5) for i in range(11)], [n.replace('He I ', '') for n in names]); a.grid(axis='y', color=GRID, lw=.8); a.set_axisbelow(True); a.spines[['top', 'right']].set_visible(False)
a.text(2.5, 1.72, 'helium emission: weaker', ha='center', fontsize=9.5); a.text(8.4, .32, 'absorption lines of the bright star: not weaker', ha='center', fontsize=9.5); a.set_title('Line strength in exposure 4 divided by exposures 1 to 3 (1 = no change)')
fig.savefig(sys.argv[1], pil_kwargs=dict(quality=88, method=6))
