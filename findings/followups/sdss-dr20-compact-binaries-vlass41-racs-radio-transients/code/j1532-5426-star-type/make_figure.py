"""draws the figure from the files in this folder.
usage: uv run --with numpy,scipy,matplotlib,pillow python make_figure.py [output.webp]"""
import io
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
P, ZERO = 0.28346122, 2460548.483641 - 0.0744 * 0.28346122   # fit of measure.py; phase 0 = a light maximum
PH, V, EV = (0.5032, 1.0744), (-253.3, 233.5), (3.8, 2.9)
K = (V[1] - V[0]) / (np.cos(2 * np.pi * PH[1]) - np.cos(2 * np.pi * PH[0]))
GAMMA = V[1] - K * np.cos(2 * np.pi * PH[1])
BLUE, ORANGE, INK, MUTED, GRID, AXIS = '#2a78d6', '#eb6834', '#191919', '#5f5e5a', '#ececea', '#c9c8c3'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': AXIS, 'text.color': INK})


def table(name):
    return np.genfromtxt(os.path.join(HERE, name), delimiter=',', names=True, dtype=None, encoding='utf-8')


def dress(ax, title, x, y):
    ax.set_title(title, loc='left', fontsize=10.5, fontweight='bold', color=INK, pad=7)
    ax.grid(axis='y', color=GRID, lw=.8)
    ax.set_axisbelow(True)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, length=3)
    ax.set_xlabel(x, color=MUTED)
    ax.set_ylabel(y, color=MUTED)


fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(11, 8), dpi=125, facecolor='white', gridspec_kw=dict(hspace=.36, wspace=.2, left=.075, right=.985, top=.95, bottom=.07))

L = table('lightcurve.csv')
for band, col, off in (('G', BLUE, 0), ('Ks', ORANGE, -.36)):
    m = L['band'] == band
    ph = ((L['bjd_tdb'][m] - ZERO) / P) % 1
    y = L['flux'][m] / np.median(L['flux'][m])
    x, y = np.r_[ph, ph + 1], np.r_[y, y] + off
    k = x < 1.5
    a.scatter(x[k], y[k], s=20, color=col, edgecolors='white', linewidths=.5, zorder=3)
q = np.linspace(0, 1.5, 400)
for band, off in (('G', 0), ('Ks', -.36)):
    m = L['band'] == band
    t, y = L['bjd_tdb'][m], L['flux'][m] / np.median(L['flux'][m])
    f = lambda z: np.column_stack([np.ones_like(z)] + [g(2 * np.pi * n * z) for n in (1, 2) for g in (np.cos, np.sin)])
    z = (t - ZERO) / P
    keep = np.ones(len(y), bool)
    for _ in range(4):
        r = y - f(z) @ np.linalg.lstsq(f(z)[keep], y[keep], rcond=None)[0]
        keep = abs(r) < 4 * 1.4826 * np.median(abs(r[keep]))
    a.plot(q, f(q) @ np.linalg.lstsq(f(z)[keep], y[keep], rcond=None)[0] + off, color=MUTED, lw=1.2, zorder=2)
a.set(xlim=(0, 1.5), ylim=(.36, 1.24), yticks=[.9, 1, 1.1], xticks=[0, .25, .5, .75, 1, 1.25, 1.5])
a.text(.02, 1.18, 'Gaia, visible light')
a.text(.02, .81, 'VIRAC2, infrared (moved down)')
dress(a, 'The star brightens twice in each orbit', 'Orbits of 6.803 hours', 'Brightness')

b.plot(q, GAMMA + K * np.cos(2 * np.pi * q), color=MUTED, lw=1.5, zorder=2)
b.axhline(0, color=AXIS, lw=1)
for x, v, e, col, lab in ((PH[0], V[0], EV[0], BLUE, '24 August 2024'), (PH[1], V[1], EV[1], ORANGE, '25 August 2024')):
    b.errorbar(x, v, e, fmt='o', ms=9, color=col, mec='white', mew=1, zorder=4)
    b.text(x + .05, v, lab, va='center')
b.text(.5, 240, 'line: circular orbit,\ntimed by the light curve', color=MUTED, va='center', ha='center')
b.set(xlim=(0, 1.5), ylim=(-320, 320), xticks=[0, .25, .5, .75, 1, 1.25, 1.5])
dress(b, 'Two SDSS spectra, near opposite ends of the orbit', 'Orbits of 6.803 hours', 'Velocity, km/s')

s = table('spectra.csv')
w = s['wavelength']
for n, col, off in ((1, BLUE, 0), (2, ORANGE, -.85)):
    f = gaussian_filter1d(s[f'flux{n}'], .8)
    m = (w > 3905) & (w < 4150)
    cont = np.polyval(np.polyfit(w[m] - 4030, f[m], 1), w - 4030)
    top = m & (f > cont)
    cont = np.polyval(np.polyfit(w[top] - 4030, f[top], 1), w - 4030)
    c.plot(w[m], f[m] / cont[m] + off, color=col, lw=1.3)
for x, lab, at in ((3934.8, 'calcium', 3926), (3971.2, 'hydrogen + calcium', 3990), (4102.9, 'hydrogen', 4102.9)):
    c.axvline(x, color=AXIS, lw=1, ls=(0, (4, 3)), zorder=0)
    c.text(at, 1.42, lab, ha='center', color=MUTED, bbox=dict(facecolor='white', edgecolor='none', pad=1))
c.text(4038, 1.27, '24 August: shifted to the blue', ha='center', fontsize=9.5)
c.text(4035, .40, '25 August: shifted to the red', ha='center', fontsize=9.5)
c.set(xlim=(3905, 4150), ylim=(-.55, 1.5), yticks=[])
dress(c, 'Part of the two spectra', 'Wavelength, angstroms (dashed: lines at rest)', 'Light (second spectrum moved down)')


def partner(fm, m1, tilt):
    lo, hi = 0., 50.
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (m * np.sin(np.radians(tilt))) ** 3 / (m1 + m) ** 2 < fm else (lo, m)
    return lo


m1 = np.linspace(.001, .5, 120)
fm = 1.036149e-7 * P * K**3
d.axvspan(.17, .33, color='#f1f0ed', lw=0, zorder=0)
for tilt, col in ((90, BLUE), (60, ORANGE)):
    z = [partner(fm, x, tilt) for x in m1]
    d.plot(m1, z, color=col, lw=2)
d.text(.345, .80, 'edge-on orbit:\nleast possible mass', va='top')
d.text(.015, 1.12, 'orbit tilted\nto 60 degrees', va='center')
d.text(.25, .12, 'range from\nthe size of\nthe star', ha='center', color=MUTED, fontsize=9)
d.set(xlim=(0, .5), ylim=(0, 1.6), xticks=[0, .1, .2, .3, .4, .5])
dress(d, 'Mass of the unseen partner', 'Mass of the visible star, solar masses', 'Partner, solar masses')

buf = io.BytesIO()
fig.savefig(buf, format='png')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../assets/j1532-5426-star-type/figure.webp')
im = Image.open(buf).convert('RGB')
quality = 90
while True:
    im.save(out, 'WEBP', quality=quality, method=6)
    if os.path.getsize(out) < 145_000 or quality < 50:
        break
    quality -= 6
print('K', round(K, 1), 'mass function', round(fm, 3), im.size, os.path.getsize(out), 'quality', quality)
