"""The figure of the page, from the tables in this folder. Run: uv run --with numpy,matplotlib,pillow python make_figure.py figure.webp"""
import os, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import check as K

BLUE, ORANGE, PURPLE, INK, GREY, LIGHT = '#257de0', '#f47230', '#7a3db8', '#191919', '#666666', '#c4c4c4'
plt.rcParams.update({'font.size': 11.5, 'axes.edgecolor': GREY, 'axes.labelcolor': INK, 'xtick.color': GREY, 'ytick.color': GREY, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlelocation': 'left', 'axes.titlesize': 12.5, 'axes.titleweight': 'bold', 'axes.grid': True, 'grid.color': '#ececec', 'grid.linewidth': .8, 'axes.axisbelow': True})
P0, Tmin, bands, sky, asas = K.main()
fig, ((a, d), (b, c)) = plt.subplots(2, 2, figsize=(12.5, 8.4), gridspec_kw=dict(hspace=.36, wspace=.24)); x = np.linspace(-.5, 1.5, 400); u = lambda t: ((t - Tmin)/P0 + .5) % 1 - .5


def two(ax, p, v, e=None, **k):                            # every point twice, over two turns
    for s in (0, 1): ax.errorbar(p + s, v, e, **{**k, 'label': k.get('label') if s == 0 else None})


t, y = K.G; m = K.fit(t, y, np.ones(len(y)), P0, 2)[1]; p = u(t); two(a, p, 1e3*y, fmt='o', ms=4, color=LIGHT, label='Gaia, single passes'); q = np.floor((p + .5)*12); g = np.unique(q)
two(a, (g + .5)/12 - .5, 1e3*np.array([np.median(y[q == i]) for i in g]), fmt='o', ms=8, color=BLUE, mec='white', mew=1, label='Gaia, medians')
ta, ya, w, Q, z, g = asas; r = z/w; i = np.floor((u(ta) + .5)*12).astype(int); infl = np.sqrt((z@z)/(len(ta) - Q.shape[1]))
two(a, (np.arange(12) + .5)/12 - .5, 1e3*np.array([np.average(r[i == j], weights=w[i == j]**2) + m[0] for j in range(12)]), 1e3*infl*np.array([(w[i == j]**2).sum()**-.5 for j in range(12)]), fmt='D', ms=6, color=PURPLE, mec='white', mew=.8, lw=1.5, label='ASAS-SN, means'); a.plot(x, 1e3*K.design(Tmin + x*P0, P0, 2)@m, color=INK, lw=2)
a.set(title='Brightness: Gaia and ASAS-SN, 2014–2026', ylabel='Change in brightness\n(thousandths of a magnitude)', xlabel='Cycles of 8.903 days (0 = faintest)', xlim=(-.5, 1.5), ylim=(41, -20)); a.legend(frameon=False, fontsize=9.5, loc='lower center', ncol=3, columnspacing=1, handletextpad=.2)
for ax, v, e, ttl, yl in ((b, K.B, K.eB, 'Magnetic field: published, 2007–2023', 'Field along the line of sight\n(kilogauss)'), (c, K.W, K.eW, 'Iron lines: same seven spectra', 'Line strength (angstroms)')):
    h = K.fit(K.T, v, e, P0)[1]; ax.plot(x, K.design(Tmin + x*P0, P0)@h, color=INK, lw=2); two(ax, u(K.T), v, e, fmt='o', ms=8.5, color=ORANGE, mec='white', mew=1, lw=1.8); ax.set(title=ttl, ylabel=yl, xlabel='Cycles of 8.903 days (0 = faintest)', xlim=(-.5, 1.5))
b.axhline(0, color=GREY, lw=1, ls=(0, (5, 4)))
z = np.array(bands); mid = z[:, :2].mean(1); d.errorbar(mid, z[:, 2], z[:, 3], (z[:, 1] - z[:, 0])/2, fmt='o', ms=8, color=BLUE, mec='white', mew=1, lw=1.6, label='Gaia, spectra of each pass')
wl = dict(u=349, v=384, g=510, r=617, i=779, z=916); s = np.array([(wl[f], *sky[f]) for f in 'uvgriz']); d.errorbar(s[:, 0], s[:, 1], s[:, 2], fmt='s', ms=8, color=ORANGE, mec='white', mew=1, lw=1.6, label='SkyMapper images')
d.set(title='The variation is strongest in blue light', xlabel='Wavelength (nanometres)', ylabel='Half-height of the wave\n(magnitudes)', ylim=(0, None)); d.legend(frameon=False, fontsize=10.5)
for ax in (a, b, c): ax.set_xticks([-.5, 0, .5, 1, 1.5])
plt.savefig('fig.png', dpi=105, bbox_inches='tight', facecolor='white')
from PIL import Image
im = Image.open('fig.png').convert('RGB'); im.save(sys.argv[1], 'WEBP', quality=84, method=6); print(im.size, os.path.getsize(sys.argv[1])); os.remove('fig.png')
