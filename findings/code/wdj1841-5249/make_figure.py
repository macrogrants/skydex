"""make_figure.py: draws figure.webp from the files in this folder (run check_cycle.py first).
Run: uv run --with numpy,pandas,matplotlib,pillow python make_figure.py"""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

INK, SOFT, GRID, BLUE, ORANGE = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230'
plt.rcParams.update({'font.size': 9.5, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': '#bbbbbb', 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10, 'axes.titlelocation': 'left', 'axes.titlecolor': INK})
N = json.load(open('numbers.json'))
F, T0 = 1440 / N['full_cycle_min'][0], 59380.0
fig, ax = plt.subplots(2, 2, figsize=(10, 7.4))
fig.subplots_adjust(left=.075, right=.985, top=.95, bottom=.075, hspace=.42, wspace=.2)
x = np.linspace(0, 2, 400)

d = pd.read_csv('light.csv', dtype={'set': str})
nb = 16
for a, b, col, name in ((ax[0, 0], 'g', BLUE, 'Green light (ZTF g)'), (ax[0, 1], 'r', ORANGE, 'Red light (ZTF r)')):
    q = d[d.band == b].copy()
    q['m'] = q.mag - q.groupby('set').mag.transform('median')
    q = q[np.abs(q.m) < .3]
    ph = ((q.mjd_tdb - T0) * F % 1).to_numpy()
    k = (ph * nb).astype(int)
    w = 1 / q.err.to_numpy() ** 2
    y = np.array([np.average(q.m[k == j], weights=w[k == j]) for j in range(nb)])
    e = np.array([np.std(q.m[k == j]) / np.sqrt((k == j).sum()) for j in range(nb)])
    z = N['light_' + b]
    f = lambda v, hs: sum(z[h - 1][0] * np.cos(2 * np.pi * (h * v - z[h - 1][2])) for h in hs)
    y = 1000 * (y - y.mean())
    c = (np.arange(nb) + .5) / nb
    a.plot(x, 1000 * f(x, (1,)), color='#9a9a9a', lw=1.6, ls=(0, (5, 2)), label='its once-per-cycle part')
    a.plot(x, 1000 * f(x, (1, 2, 3)), color=INK, lw=1.2, label='fit: three waves')
    for s in (0, 1):
        a.errorbar(c + s, y, 1000 * e, fmt='o', ms=5.5, color=col, mec='white', mew=.6, elinewidth=1, label='average of the data' if s == 0 else None)
    a.set(xlim=(0, 2), ylim=(60, -75), title=name, xlabel='phase of the 80.666-minute cycle (two cycles shown)', ylabel='thousandths of a magnitude\n(brighter upwards)' if b == 'g' else '')
    a.legend(loc='upper left', ncol=2, frameon=False, fontsize=8, labelcolor=INK, handlelength=2.2, columnspacing=1.5)

a = ax[1, 0]
kp, klo, khi = N['keck']['phase'], min(N['keck']['seen'].values()), max(N['keck']['seen'].values())   # bar: range of the four ways to measure
L = pd.read_csv('line_areas.csv')
z = N['lines']
E = pd.read_csv('exposures.csv')
t, te = L.mjd_tdb_mid.to_numpy(), E.exptime_s.to_numpy() / 86400
new = (L.use == 'unseen').to_numpy()
W = lambda f, h, t, te=0: np.column_stack([np.sinc(h * f * te) * np.cos(2 * np.pi * h * f * (t - T0)), np.sinc(h * f * te) * np.sin(2 * np.pi * h * f * (t - T0))])
X = np.column_stack([np.ones(17), W(F, 1, t[~new], te[~new])[:, :], W(F, 2, t[~new], te[~new])]) / L.err.to_numpy()[~new][:, None]
c = np.linalg.lstsq(X, (L.strength / L.err).to_numpy()[~new], rcond=None)[0]
a.plot(x, np.column_stack([np.ones(400), W(F, 1, T0 + x / F, 0), W(F, 2, T0 + x / F, 0)]) @ c, color=INK, lw=1.2, label='fit to the 17')
for s in (0, 1):
    a.errorbar(L.phase[~new] + s, L.strength[~new], L.err[~new], fmt='o', ms=5.5, color=BLUE, mec='white', mew=.6, elinewidth=1, label='17 exposures, June to July 2021' if s == 0 else None)
    a.errorbar(L.phase[new] + s, L.strength[new], L.err[new], fmt='D', ms=6.5, color='white', ecolor=INK, mec=INK, mew=1.3, elinewidth=1, clip_on=False, zorder=5, label='2 exposures from May 2021, not used in the fit' if s == 0 else None)
    a.errorbar(kp + s, (klo + khi) / 2, (khi - klo) / 2, fmt='s', ms=6, color='white', ecolor=SOFT, mec=SOFT, mew=1.3, elinewidth=1, label='1 Keck exposure, October 2021, not used in the fit' if s == 0 else None)
a.set(xlim=(0, 2), ylim=(.45, 1.82), title='Area of the hydrogen lines, relative to its mean in DESI', xlabel='phase of the 80.666-minute cycle (two cycles shown)')
a.legend(loc='upper left', frameon=False, fontsize=8, labelcolor=INK)

a = ax[1, 1]
S = pd.read_csv('spectra_target.csv')
lam = S.wavelength_A.to_numpy()
far = np.abs((L.phase - z['strongest_phase'][0] + .5) % 1 - .5).to_numpy()
for l, h, c1, c2, off, nm in ((4862.7, 90, 100, 170, 0, 'H beta'), (6564.6, 100, 110, 220, 230, 'H alpha')):
    for sel, col, lab in ((far < .2, BLUE, f'near the strongest phase ({(far < .2).sum()} exposures)'), (far > .3, ORANGE, f'half a cycle later ({(far > .3).sum()} exposures)')):
        v = lam - l
        num, den = 0, 0
        for i in L.expid[sel]:
            f, e = S[f'flux_{i}'].to_numpy(), S[f'err_{i}'].to_numpy()
            side = (np.abs(v) >= c1) & (np.abs(v) < c2) & (e > 0)
            m = np.polyval(np.polyfit(v[side], f[side], 1, w=1 / e[side]), v)
            wt = np.where(e > 0, (m / np.where(e > 0, e, 1)) ** 2, 0)
            num, den = num + wt * f / m, den + wt
        k = np.abs(v) < 105
        a.plot(v[k] + off, num[k] / den[k], color=col, lw=1.6, drawstyle='steps-mid', label=lab if off == 0 else None)
    a.text(off, 1.045, nm, ha='center', color=INK)
a.set(ylim=(.42, 1.24), title='Average spectra (light divided by the continuum)', xlabel='distance from the centre of each line (Å)')
a.set_xticks([-80, -40, 0, 40, 80, 150, 190, 230, 270, 310], ['-80', '-40', '0', '40', '80', '-80', '-40', '0', '40', '80'])
a.legend(loc='upper left', frameon=False, fontsize=8, labelcolor=INK, ncol=1, borderaxespad=.1)
for a in ax.flat:
    a.grid(axis='y', color=GRID, lw=.7)
    a.set_axisbelow(True)
fig.savefig('figure.png', dpi=160, facecolor='white')
im = Image.open('figure.png').convert('RGB')
im.save('../../assets/wdj1841-5249/figure.webp', quality=80, method=6)
print(im.size)
