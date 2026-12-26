"""Draws the figure from the attached tables. usage: python make_figure.py out.webp (needs numpy, scipy, matplotlib, pillow)"""
import os, csv, sys, io
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from timing import *
import two_clocks

here = os.path.dirname(os.path.abspath(__file__)); J17 = 'ZTF J171235.89+304204.9'
O = {r['name']: r for r in csv.DictReader(open(os.path.join(here, 'orbits.csv')))}; G = list(csv.DictReader(open(os.path.join(here, 'gaia_check.csv'))))
INK, SOFT, GRID, BLUE, ORANGE, AQUA = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.linewidth': .8})


def binned(X, js, group, where, x, edges, least=12):
    """repeating delay in each bin: how far the leftovers follow the slope of the wave, on top of the fitted repeating delay (a steady drift is taken out)"""
    s = sum(X.slope(j) for j in js); d = X.swing(group); out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        k = X.ok & where & (x >= lo) & (x < hi)
        if k.sum() < least: continue
        w = 1/X.e[k]**2; h = (w*s[k]**2).sum(); y = (w*s[k]*(X.r[k]+d[k]*s[k])).sum()/h; out.append((np.median(x[k]), y, h**-.5))
    return np.array(out).T


def dots(ax, p, color, label):
    ax.errorbar(p[0], p[1], p[2], fmt='o', ms=7.5, mfc=color, mec='white', mew=1.2, ecolor=color, elinewidth=1.4, label=label, zorder=3)


fig = plt.figure(figsize=(10.4, 9.2), dpi=125); gs = fig.add_gridspec(2, 2, height_ratios=(1, 1), width_ratios=(1.55, 1), hspace=.36, wspace=.24, left=.085, right=.975, top=.965, bottom=.065)
A, B, C = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

X, q = two_clocks.model(); ph = (X.t/X.orbit) % 1; every = np.ones(len(ph), bool); g = np.linspace(0, 2, 400)
for js, group, color, label, n in (((0,), 'a pulsation', BLUE, 'pulsating star (61.8-minute beat)', 12), ((1,), 'b binary', ORANGE, 'close binary (6.33-hour orbit)', 8)):
    p = binned(X, js, group, every, ph, np.linspace(0, 1, n+1)); z = X.delay[X.groups.index(group)]
    A.plot(g, z[0]*np.cos(2*np.pi*g)+z[1]*np.sin(2*np.pi*g), color=color, lw=2, zorder=2); dots(A, np.hstack([p, p+np.array([[1], [0], [0]])]), color, label)
A.set_xlim(0, 2); A.set_xticks((0, .5, 1, 1.5, 2)); A.set_ylim(-350, 470); A.set_xlabel(f'time in units of the {X.orbit:.0f}-day outer orbit (shown twice)'); A.set_ylabel('late by (seconds)')
A.set_title('ZTF J161109.33+554051.9: when one clock runs late, the other runs early', loc='left', fontsize=12.5, fontweight='bold'); A.legend(loc='upper right', ncol=2, frameon=False, bbox_to_anchor=(1, 1.02))

o = O[J17]; z = load(os.path.join(here, 'j1712_ztf.csv')); v = load(os.path.join(here, 'gaia_visits.csv'), J17); D = tuple(np.concatenate([a, b]) for a, b in zip(z, v)); D[4][len(z[4]):] = 999
X = Star(D, [(86400/float(o['pulse_s']), (1, 2, 3), 'star')]); X.orbit = float(o['orbit_d']); X.delay = np.array([[float(o['cos_s']), float(o['sin_s'])]])
for _ in range(4): X.tune(3); X.take(X.fit(X.orbit, X.delay))
X.solve(3); year = 2021+(X.t+284.5)/365.25; print('both together: orbit %.1f d, size %.0f s' % (X.orbit, np.hypot(*X.delay[0])))
t = np.linspace(2014.4, 2025.9, 1200); s = (t-2021)*365.25-284.5; d = X.delay[0]; B.plot(t, d[0]*np.cos(2*np.pi*s/X.orbit)+d[1]*np.sin(2*np.pi*s/X.orbit), color='#9a9a9a', lw=1.6, zorder=1)
dots(B, binned(X, (0,), 'star', X.band == 'G', year, np.arange(2014.4, 2020.6, .2), 3), AQUA, 'Gaia'); dots(B, binned(X, (0,), 'star', X.band != 'G', year, np.arange(2018, 2026, .125)), BLUE, 'ZTF')
B.set_xlim(2014.3, 2025.95); B.set_ylim(-340, 560); B.set_xticks(range(2015, 2026, 2)); B.set_ylabel('late by (seconds)'); B.set_title('ZTF J171235.89+304204.9, every %.0f days' % float(o['orbit_d']), loc='left', fontsize=12.5, fontweight='bold'); B.legend(loc='upper right', ncol=2, frameon=False, bbox_to_anchor=(1, 1.02))

a = np.array([[float(r[k]) for k in ('ztf_s', 'e_ztf_s', 'gaia_along_s', 'e_along_s')] for r in G]).T; C.plot([0, 260], [0, 260], color=SOFT, lw=1.5, dashes=(6, 4), zorder=1); C.text(243, 219, 'equal', ha='right', va='top', color=SOFT, fontsize=10)
C.errorbar(a[0], a[2], a[3], a[1], fmt='none', ecolor='#a9c8ee', elinewidth=1.1, zorder=2); C.plot(a[0], a[2], 'o', ms=7.5, mfc=BLUE, mec='white', mew=1.2, zorder=3); C.axhline(0, color='#bbbbbb', lw=.8, zorder=0)
C.set_xlim(40, 250); C.set_ylim(-60, 260); C.set_xlabel('delay in ZTF (seconds)'); C.set_ylabel('delay in Gaia (seconds)', labelpad=2); C.set_title('All 40 stars', loc='left', fontsize=12.5, fontweight='bold')
for ax in (A, B, C):
    ax.grid(color=GRID, lw=.8, zorder=0); ax.set_axisbelow(True); [ax.spines[k].set_visible(False) for k in ('top', 'right')]
m = io.BytesIO(); fig.savefig(m, facecolor='white'); Image.open(m).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'figure.webp', quality=88, method=6)
