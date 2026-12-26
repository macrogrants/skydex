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
F, T0 = 1440 / N['period_min'][0], 59280.0
T = pd.read_csv('splitting.csv')
S = pd.read_csv('spectra_target.csv')
lam = S.wavelength_A.to_numpy()
fig, ax = plt.subplots(2, 2, figsize=(10, 7.4))
fig.subplots_adjust(left=.075, right=.985, top=.95, bottom=.075, hspace=.42, wspace=.2)
desi = T.survey == 'DESI'
wide = desi & T.phase.between(.44, .66)
narrow = desi & ((T.phase > .84) | (T.phase < .24))
for a, l, out, half, nm in ((ax[0, 0], 4862.7, 170, 110, 'H beta'), (ax[0, 1], 4341.7, 120, 80, 'H gamma')):
    for sel, col, lab in ((narrow, BLUE, f'phase 0.85 to 0.23 ({narrow.sum()} exposures)'), (wide, ORANGE, f'phase 0.46 to 0.64 ({wide.sum()} exposures)')):
        x, num, den = lam - l, 0, 0
        for n in T.exposure[sel]:
            f, e = S['flux_' + n].to_numpy(), S['err_' + n].to_numpy()
            k = (np.abs(x) < out) & (np.abs(x) >= half) & (e > 0)
            m = np.polyval(np.polyfit(x[k], f[k], 1, w=1 / e[k]), x)
            w = np.where(e > 0, (m / np.where(e > 0, e, 1)) ** 2, 0)
            num, den = num + w * f / m, den + w
        k = np.abs(x) < 112 if l > 4500 else np.abs(x) < 82
        a.plot(x[k], num[k] / den[k], color=col, lw=1.8, drawstyle='steps-mid', label=lab)
    a.set(ylim=(.42, 1.18), title=f'{nm} in DESI (light divided by the continuum)', xlabel='distance from the centre of the line (Å)')
    a.legend(loc='upper left', frameon=False, fontsize=8, labelcolor=INK, borderaxespad=.1)
a = ax[1, 0]
x = np.linspace(0, 2, 500)
c = N['splitting_coef_desi_only']
y = c[0] + sum(c[2 * h - 1] * np.cos(2 * np.pi * h * x) + c[2 * h] * np.sin(2 * np.pi * h * x) for h in (1, 2))
a.plot(x, y, color=INK, lw=1.2, label='fit to the DESI points only')
for sv, m, mfc, lab in (('DESI', 'o', BLUE, 'DESI, 2021'), ('BOSS', 'D', 'white', 'BOSS, 2011'), ('SDSS', 's', ORANGE, 'SDSS, 2002')):
    q = T[T.survey == sv]
    for s in (0, 1):
        a.errorbar(q.phase + s, q.splitting_MG, q.err_MG, fmt=m, ms=6, color=mfc, ecolor=INK if sv != 'DESI' else BLUE, mec=INK if sv != 'DESI' else 'white', mew=1.1 if sv != 'DESI' else .6, elinewidth=1, label=lab if s == 0 else None)
a.set(xlim=(0, 2), ylim=(1, 6.9), title='Splitting of both lines, as a field (million gauss)', xlabel='phase of the 109.632-minute cycle (two cycles shown)')
a.legend(loc='upper left', ncol=2, frameon=False, fontsize=8, labelcolor=INK)
a = ax[1, 1]
d = pd.read_csv('light.csv')
nb = 12
for b, col, m, lab in (('g', BLUE, 'o', 'ZTF g'), ('r', ORANGE, 's', 'ZTF r')):
    q = d[d.band == b]
    q = q[np.abs(q.dmag - q.dmag.median()) < .12]
    ph = ((q.mjd_tdb - T0) * F % 1).to_numpy()
    k, w = (ph * nb).astype(int), 1 / q.err.to_numpy() ** 2
    y = 1000 * np.array([np.average(q.dmag[k == j], weights=w[k == j]) for j in range(nb)])
    e = 1000 * np.array([np.std(q.dmag[k == j]) / np.sqrt((k == j).sum()) for j in range(nb)])
    z, p = N['light_' + b][0], N['light_' + b][2]
    a.plot(x, z * np.cos(2 * np.pi * (x - p)), color=col, lw=1.2)
    for s in (0, 1):
        a.errorbar((np.arange(nb) + (.4 if b == 'g' else .6)) / nb + s, y - y.mean(), e, fmt=m, ms=5.5, color=col, mec='white', mew=.6, elinewidth=1, label=lab if s == 0 else None)
a.set(xlim=(0, 2), ylim=(13, -17), title='Light, thousandths of a magnitude (brighter upwards)', xlabel='phase of the 109.632-minute cycle (two cycles shown)')
a.legend(loc='upper left', ncol=2, frameon=False, fontsize=8, labelcolor=INK)
for a in ax.flat:
    a.grid(axis='y', color=GRID, lw=.7)
    a.set_axisbelow(True)
fig.savefig('figure.png', dpi=160, facecolor='white')
im = Image.open('figure.png').convert('RGB')
im.save('../../assets/wdj1647-3709/figure.webp', quality=80, method=6)
print(im.size)
