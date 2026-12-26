"""The figure of the page, from the tables in this folder. Run: uv run --with numpy,matplotlib,pillow python make_figure.py figure.webp   (one to two minutes)"""
import csv, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import check_orbit as K

BLUE, ORANGE, AQUA, INK, GREY, LIGHT = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#c4c4c4'
plt.rcParams.update({'font.size': 11, 'axes.edgecolor': GREY, 'axes.labelcolor': INK, 'xtick.color': GREY, 'ytick.color': GREY, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlelocation': 'left', 'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.grid': True, 'grid.color': '#ececec', 'grid.linewidth': .8, 'axes.axisbelow': True})
fig, ax = plt.subplots(2, 2, figsize=(12.5, 8.2), gridspec_kw=dict(hspace=.42, wspace=.2)); (a, b), (c, d) = ax

# pulse in ATLAS orange light
A = K.table('atlas.csv', (0, 1)); o = K.band == 'o'; t, y = A[o].T; p = K.pulse(t)/2/np.pi % 1; top = .32; p = (p - top) % 1
a.plot(np.r_[p, p + 1], np.r_[y, y], '.', ms=2.5, color=LIGHT, rasterized=True); n = (p*12).astype(int); m = np.array([np.median(y[n == k]) for k in range(12)])
a.plot((np.arange(24) + .5)/12, np.r_[m, m], 'o', ms=8, color=BLUE, mec='white', mew=1); a.set(xlim=(0, 2), ylim=(-150, 225), xlabel='Cycles of 13.78 minutes', ylabel='Change in flux (microjansky)', title='The pulse: ATLAS orange light, 2015–2026')
a.text(1, 205, 'grey: single measurements   blue: medians', ha='center', va='center', fontsize=9.5, color=INK, bbox=dict(fc='white', ec='none', pad=3))

# arrival times
c2, _, extra, _, (T, P, S) = K.bend(lambda n: True); E = np.array([r[3] for r in K.TIMES]); names = np.array([r[0] for r in K.TIMES]); g = K.steady(T, P, S); mins = 1440/K.FP; year = lambda t: 2018.2231 + (t - K.T0)/365.25
flat = lambda t: .5*K.FD*(t - K.T0)**2 + g[0] + g[1]*(t - K.T0)/1000; tt = np.linspace(55900, 61450, 300); x = (tt - K.T0)/1000
b.axhline(0, color=GREY, lw=1.4, ls=(0, (5, 4)), label='constant period'); b.plot(year(tt), (c2[0] + c2[1]*x + c2[2]*x*x - flat(tt))*mins, color=INK, lw=2, label='lengthening period')
for name, mark, col in (('Pan-STARRS1', 'v', '#8e44ad'), ('ATLAS', '^', GREY), ('ZTF', 'o', BLUE), ('Gaia', 'D', AQUA), ('TESS', 's', ORANGE)):
    k = names == name; b.errorbar(year(T[k]), (P[k] - flat(T[k]))*mins, E[k]*mins, fmt=mark, ms=8, color=col, mec='white', mew=1, lw=1.6, label=name)
b.set(xlabel='Year', ylabel='Late (+) or early (−), minutes', title='The pulse slows down', ylim=(-2.1, 6.2)); b.legend(frameon=False, fontsize=9.5, ncol=2, loc='upper right')

# TESS sector 111, trial orbits
f = np.arange(2, 24, .01); t, r, w, _ = K.D['TESS 111']; x = K.power(t, r, w, f, False) + K.power(t, r, w, f, True)
c.plot(f, x, color=BLUE, lw=1.4); c.axhline(K.flips.max(), color=GREY, lw=1.4, ls=(0, (5, 4))); c.text(23.9, K.flips.max() + 1.5, 'highest of 1,000 controls', ha='right', fontsize=9.5, color=GREY)
i = x.argmax(); c.annotate(f'{24/f[i]:.2f} hours', (f[i], x[i]), xytext=(8, -4), textcoords='offset points', color=INK); c.annotate('8.58 hours:\nnothing', (K.F/2, 12), xytext=(K.F/2, 44), ha='center', fontsize=9.5, color=GREY, arrowprops=dict(arrowstyle='-', color=GREY))
c.set(xlabel='Trial orbits per day', ylabel='Strength', title='The orbit in light: TESS, Nov–Dec 2026', xlim=(0, 24), ylim=(0, 78)); print('dates of sector 111: MJD %.1f to %.1f' % (t.min(), t.max()))

# velocities, first reduction
R = [r for r in K.rows if r['reduction'] == '1']; G = np.linspace(0, 1, 200); al = {}
for lines, mark, col, name in (('H-beta to H-delta', 'o', BLUE, 'hydrogen beta to delta'), ('H-alpha', 's', ORANGE, 'hydrogen alpha')):
    z = np.array([(float(r['bjd_tdb_minus_2400000.5']), float(r['velocity_km_s']), float(r['error_km_s'])) for r in R if r['lines'] == lines]); al[lines] = z = z[(np.abs(z[:, 1]) < 450) & (z[:, 2] < 150)]
z = np.vstack(list(al.values())); e = np.hypot(z[:, 2], 18); X = np.c_[np.ones(len(z)), K.waves(2*np.pi*K.F*(z[:, 0] - 60500), K.pulse(z[:, 0]))]; h = np.linalg.lstsq(X/e[:, None], z[:, 1]/e, rcond=None)[0]; zero = -np.arctan2(h[1], h[2])/2/np.pi
left = 0; phase = lambda t: (K.F*(t - 60500) - zero) % 1
d.plot(G, h[0] + np.hypot(h[1], h[2])*np.sin(2*np.pi*G), color=INK, lw=2)
for lines, mark, col, name in (('H-beta to H-delta', 'o', BLUE, 'hydrogen beta to delta'), ('H-alpha', 's', ORANGE, 'hydrogen alpha')):
    z = al[lines]; night = np.floor(z[:, 0]); first = True
    for v in np.unique(night):
        k = night == v; ph = phase(z[k, 0]); bins = np.floor(ph/.05)
        for u in np.unique(bins):
            m = bins == u; w = 1/(z[k, 2][m]**2 + 18**2); er = w.sum()**-.5
            if er > 50: left += 1; continue
            d.errorbar(np.average(ph[m], weights=w), np.average(z[k, 1][m], weights=w), er, fmt=mark, ms=8, color=col, mec='white', mew=1, lw=1.6, label=name if first else None); first = False
d.set(xlabel='Orbits of 4.2913 hours', ylabel='Velocity (km/s)', title='The orbit in velocity: Keck, five nights', xlim=(0, 1)); d.text(.9, -45, 'no spectra', ha='center', fontsize=9.5, color=GREY); d.legend(frameon=False, fontsize=9.5, loc='upper right')
print(left, 'averages with errors above 50 km/s not drawn'); print('velocity curve: half range %.0f, middle %.0f km/s' % (np.hypot(h[1], h[2]), h[0]))
plt.savefig('fig.png', dpi=110, bbox_inches='tight', facecolor='white')
from PIL import Image; import os
im = Image.open('fig.png').convert('RGB'); im.save(sys.argv[1], 'WEBP', quality=82, method=6); print(im.size, os.path.getsize(sys.argv[1])); os.remove('fig.png')
