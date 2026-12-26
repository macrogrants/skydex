"""Draws the figure from the four tables. Needs numpy, matplotlib and pillow."""
import datetime, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
from PIL import Image
from check import *
BLUE, ORANGE, AQUA, INK, GREY, HAIR = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#e4e4e4'
plt.rcParams.update({'font.size': 13, 'font.family': 'DejaVu Sans', 'axes.edgecolor': '#bbbbbb', 'text.color': INK, 'axes.labelcolor': GREY, 'xtick.color': GREY, 'ytick.color': GREY, 'axes.spines.top': False, 'axes.spines.right': False})
T0 = datetime.datetime(1858, 11, 17); D = lambda t: [T0+datetime.timedelta(float(x)) for x in np.atleast_1d(t)]
fig, ax = plt.subplots(4, 1, figsize=(12, 19)); fig.subplots_adjust(left=.075, right=.975, top=.95, bottom=.025, hspace=.37)
def title(a, t, s): a.text(0, 1.115, t, transform=a.transAxes, fontsize=15.5, weight='bold', va='bottom'); a.text(0, 1.03, s, transform=a.transAxes, fontsize=12.5, color=GREY, va='bottom')
def pts(a, t, m, e, c, lab, **k): a.errorbar(D(t), m, e, fmt='o', color=c, ms=7, mec='white', mew=1, elinewidth=1, ecolor=c, alpha=k.pop('alpha', 1), label=lab, **k)

# third panel: the test on image D
a = ax[2]; Dm = bins(OLD['D'], 30, 2); Dz = bins(ZTF['D', 'r'], 30, 2); Dz = Dz[:, Dz[0] > CUT]
g = np.arange(55700, CUT+CD, 6); d10 = bins(OLD['D'], 10); ov = d10[:, d10[0] > CUT-800]; off = np.nanmedian(ov[1]-smooth(OLD['C'], ov[0]-CD)); f = smooth(OLD['C'], g-CD)+off+ZP
a.plot(D(g), f, color=BLUE, lw=2.4, label='Prediction: image C, moved 6.7 years later', zorder=6)
pts(a, Dm[0], Dm[1]+ZP, Dm[2], ORANGE, 'Image D before July 2018 (Muñoz et al. 2022)', alpha=.4); pts(a, Dz[0], Dz[1], Dz[2], ORANGE, 'Image D in ZTF, not used for the prediction', zorder=4)
a.axvline(D(CUT)[0], color=GREY, lw=1.5, ls=(0, (6, 4))); a.text(D(CUT-45)[0], 19.38, 'last data used: June 2018', color=GREY, fontsize=12, va='top', ha='right')
title(a, 'Image D repeated what image C had done 6.7 years earlier', 'Red light (r), 30-day averages, fainter downwards'); a.set_ylim(21.15, 19.3); a.set_xlim(D(55500)[0], D(61150)[0]); a.legend(loc='lower right', frameon=False, fontsize=12)

# top panel: image C since 2003
a = ax[0]; o, z = OLD['C'], ZTF['C', 'r']; k = (z[0] > CUT) & (z[0] < 60940); q = months((np.r_[o[0], z[0][k]], np.r_[o[1]+ZP, z[1][k]], np.r_[o[2], z[2][k]]))
a.plot(D(q[0]), q[1], 'o', color=BLUE, ms=7, mec='white', mew=1, label='Monthly medians of catalogue magnitudes, 2003 to May 2025')
n, m, e, top, bottom, *_ = level('C', 'r', 60940, 61080)   # the bar covers a 5% error of the reference flux
a.errorbar(D(61005), [m], [[m-top], [bottom-m]], fmt='D', color=INK, ms=9, mec='white', mew=1, label='Forced photometry from the alerts, October 2025 to January 2026', zorder=5)
low = q[1].max(); a.axhline(low, color=GREY, lw=1.5, ls=(0, (6, 4))); a.text(D(56600)[0], low+.04, f'faintest earlier month: {low:.1f}', color=GREY, fontsize=12, va='top')
title(a, 'Image C, which shows each change first, fell to its faintest month since 2003', 'Red light (r), 2003 to January 2026, fainter downwards; months with at least 3 nights'); a.set_ylim(21.1, 19.1); a.legend(loc='lower left', frameon=False, fontsize=12)

# bottom panel: ATLAS
a = ax[3]; edges = [60600, 60640, 60680, 60730, 60760, 60790, 60815, 60850, 60945, 60980, 61010, 61040, 61070, 61100, 61130, 61160, 61180, 61215, 61330, 61362, 61385, 61400]
for i, c, l in (('C', BLUE, 'Image C'), ('A+B', AQUA, 'Images A and B together')):
    q = atlas(i, 'o'); o = []
    for lo, hi in zip(edges, edges[1:]):
        r = amean(q, lo, hi); t = q[0][(q[0] >= lo) & (q[0] < hi)]
        if r and r[2] >= 5: o.append((t.mean(), r[0], r[1]))
    pts(a, *np.array(o).T, c, l, zorder=5)
q = atlas('A+B', 'o'); q = q[:, q[0] > 61010]; p = BLEND*forecast_AB(q[0]); w = 1/(q[2]**2+36); o = ((q[1]-p)*w).sum()/w.sum(); g = np.arange(61010, 61404, 3)
a.plot(D(g), BLEND*forecast_AB(g)+o, color=AQUA, lw=2, alpha=.7, label='A and B as expected from image C two years earlier')
title(a, 'A second survey saw the fall of C, and A and B did what C had done before', 'ATLAS, orange light; change in brightness in microjansky, brighter upwards; averages of about a month'); a.set_ylim(-60, 32); a.legend(loc='upper left', frameon=False, fontsize=12, ncols=3, columnspacing=1.2, handletextpad=.5)

# second panel: what image B should do
a = ax[1]; U = bins(ZTF['B', 'g'], 10); c = ZTF['C', 'g']; off = offset('B', 'g')[0]
g = np.arange(60200, 60826+CB, 4); f = smooth(c, g-CB)+off; a.fill_between(D(g), f-.12, f+.12, color=BLUE, alpha=.12, lw=0); a.plot(D(g), f, color=BLUE, lw=2, label='Image C, moved 2.1 years later')
U = U[:, U[0] > 60200]; pts(a, *U, AQUA, 'Image B as measured (ZTF)', zorder=4)
x = D([60841+CB, 60951.5+CB, 61170+CB]); a.fill_between(x[:2], 20.3, 21.1, color=BLUE, alpha=.07, lw=0); a.fill_between(x[1:], 20.3, 21.1, color=BLUE, alpha=.18, lw=0); a.plot([x[1], x[2], x[2], x[1], x[1]], [20.3, 20.3, 21.1, 21.1, 20.3], color=BLUE, lw=1.5)
a.text(x[2]+datetime.timedelta(12), 20.7, 'by 24 November 2027\nto end of June 2028', ha='left', va='center', fontsize=12); a.text(x[1]-datetime.timedelta(25), 20.27, 'pale: may be low already\n(image C was not seen)', ha='right', va='bottom', fontsize=12, color=GREY); a.set_xlim(D(60150)[0], D(62390)[0])
t = datetime.datetime(2026, 12, 26); a.plot([t, t], [18.9, 19.95], color=GREY, lw=1.5, ls=(0, (6, 4))); a.text(t-datetime.timedelta(12), 19.06, 'written December 2026', color=GREY, fontsize=12, va='top', ha='right')
a.plot(x[1:], [20, 20], color=GREY, lw=2); a.text(x[2]+datetime.timedelta(12), 20.0, 'brighter than 20.0:\nmostly image C alone', ha='left', va='center', fontsize=12, color=GREY)
title(a, 'Image B should be in the box if the quasar itself faded', 'Green light (g), 10-day averages, fainter downwards'); a.set_ylim(21.25, 18.9); a.legend(loc='lower left', frameon=False, fontsize=12)
for a in ax: a.grid(axis='y', color=HAIR, lw=1); a.set_axisbelow(True); a.set_ylabel('microjansky' if a is ax[3] else 'magnitude'); a.xaxis.set_major_locator(md.YearLocator(2 if a in (ax[0], ax[2]) else 1)); a.xaxis.set_major_formatter(md.DateFormatter('%Y')); a.tick_params(length=0)
ax[3].xaxis.set_major_locator(md.MonthLocator((1, 7))); ax[3].xaxis.set_major_formatter(md.DateFormatter('%b %Y'))
fig.savefig('figure.png', dpi=110); Image.open('figure.png').convert('RGB').save('figure.webp', 'WEBP', quality=80, method=6)
