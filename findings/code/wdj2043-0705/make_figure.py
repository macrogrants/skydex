"""Draws figure.webp from epochs.csv, spectrum.csv, hydrogen_lines.csv and field_fit.json (run fit_field.py first).
uv run --with numpy,pandas,matplotlib,pillow python make_figure.py"""
import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
import fit_field as F
INK, SOFT, GRID = '#191919', '#666666', '#e6e6e6'; BLUE, ORANGE, AQUA, GREY = '#257de0', '#f47230', '#00b894', '#9a9a9a'
plt.rcParams.update({'font.size': 9, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': '#bbbbbb', 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 9.5, 'axes.titlelocation': 'left', 'axes.titlecolor': INK})
fig = plt.figure(figsize=(10, 10)); G = fig.add_gridspec(3, 6, height_ratios=[1, 1.35, 1], hspace=.5, wspace=.75, left=.09, right=.985, top=.965, bottom=.055)
E = pd.read_csv('epochs.csv'); E = E[E.band != 'y']; A = json.load(open('numbers.json'))['joint']['amplitude']['Gaia G'][0]; x = np.linspace(0, 2, 300); ax0 = None
for i, (s, lab) in enumerate((('Gaia', 'Gaia, 2014 to 2019'), ('ZTF', 'ZTF, 2018 to 2025'), ('Pan-STARRS', 'Pan-STARRS, 2009 to 2014'))):
    ax = fig.add_subplot(G[0, 2 * i:2 * i + 2], sharey=ax0); ax0 = ax0 or ax; q = E[E.survey == s]
    for k in (0, 1): ax.errorbar(q.phase + k, q.dm, q.err, fmt='o', ms=3.6, color=BLUE, mec='white', mew=.4, elinewidth=.6, ecolor='#a9cbf3')
    ax.plot(x, A * np.cos(2 * np.pi * x), color=INK, lw=1); ax.set(xlim=(0, 2), ylim=(.42, -.42), title=lab, xticks=[0, .5, 1, 1.5, 2]); ax.grid(axis='y', color=GRID, lw=.7); ax.set_axisbelow(True)
    if i == 0: ax.set_ylabel('magnitude from mean\n(brighter upwards)')
    if i == 1: ax.set_xlabel('phase of the 170.54-minute cycle (two cycles shown)')
    if i: ax.tick_params(labelleft=False)
M, P = F.models(); y, v = F.spectrum(); c0, c, a, n, b = F.fit(M, y, v); R = json.load(open('field_fit.json')); C = F.C
ax = fig.add_subplot(G[1, :]); ok = (v > 0) & (C > 3830) & (C < 9000); r = np.where(ok, y / b, np.nan); iv = np.where(ok, v * b * b, 0)
m = len(C) // 3 * 3; W = iv[:m].reshape(-1, 3).sum(1); D = np.nansum(np.where(ok, r * iv, 0)[:m].reshape(-1, 3), 1) / np.where(W > 0, W, np.nan); X = C[:m].reshape(-1, 3).mean(1)
ax.fill_between(X, D - 1 / np.sqrt(np.where(W > 0, W, np.nan)), D + 1 / np.sqrt(np.where(W > 0, W, np.nan)), color='#e3e3e3', lw=0, step='mid'); ax.plot(X, D, color=GREY, lw=1, drawstyle='steps-mid'); ax.axhline(1, color='#bbbbbb', lw=.8)
near = lambda B, off: [i for i in np.argsort(c) if abs(np.log(P[i, 0] / B)) < .1 and (abs(P[i, 2]) > .1) == off][0]
V = np.polynomial.chebyshev.chebvander((C - 6415) / 2585, 5); s = np.sqrt(np.where(ok, v, 0)); Q = np.linalg.qr(V * s[:, None])[1]; Q = V @ np.linalg.inv(Q)      # the same smooth curve as in the fit
ax.plot([], [], color=GREY, lw=1, label='SDSS, 28 June 2023, 45 Å steps (band: error)')
for (B, off, col) in ((194, False, ORANGE), (337, True, BLUE), (466, True, AQUA)):
    i = near(B, off); t = a[i] * M[i] * b; t = t - Q @ (Q.T @ (t * v * ok)); t = np.where((C > 3830) & (C < 9000), 1 + t / b, np.nan)      # model lines plus the change they make to the smooth curve
    d = c[i] - c.min(); ax.plot(C, t, color=col, lw=1.8, label='%s dipole of %.0f MG (%s)' % ('off-centre' if off else 'centred', P[i, 0], 'best in this grid' if d < .1 else 'chi-square %.0f worse' % d))
ax.legend(loc='lower left', bbox_to_anchor=(-.01, 1.0), ncol=2, frameon=False, fontsize=8.5, labelcolor=INK, borderaxespad=.1)
ax.set(xlim=(3800, 9020), ylim=(.72, 1.2), xlabel='wavelength in vacuum (Å)', ylabel='light divided by smooth curve'); ax.set_title('The one public SDSS spectrum and three models: hydrogen in strong magnetic fields (MG: million gauss)', pad=36); ax.grid(axis='y', color=GRID, lw=.7); ax.set_axisbelow(True)
ax = fig.add_subplot(G[2, :3]); e = np.exp(np.arange(np.log(60), np.log(700), .05)); k = np.digitize(P[:, 4], e) - 1; X = np.sqrt(e[1:] * e[:-1]); gain = c0 - c
for sel, col, lab, pos in ((P[:, 2] != 0, BLUE, 'off-centre dipole', (.63, .9)), (P[:, 2] == 0, ORANGE, 'centred dipole', (.63, .3))):
    ax.plot(X, [gain[sel & (k == j)].max() if (sel & (k == j)).any() else np.nan for j in range(len(X))], color=col, lw=1.8, label=lab)
ax.set(xscale='log', xlim=(60, 700), ylim=(0, 120), xlabel='field averaged over the visible face (MG)', ylabel='gain in chi-square', title='How well each field fits'); ax.set_xticks([60, 100, 200, 300, 500], ['60', '100', '200', '300', '500']); ax.minorticks_off(); ax.grid(axis='y', color=GRID, lw=.7); ax.set_axisbelow(True); ax.legend(frameon=False, fontsize=8, loc='upper left', labelcolor=INK)
ax = fig.add_subplot(G[2, 3:]); q = R['control']; ax.hist(q['gains'], np.arange(0, 121, 5), color=GREY, rwidth=.88); ax.axvline(q['star'], color=BLUE, lw=2); ax.set(xlim=(0, 120), xlabel='gain in chi-square', ylabel='number of copies', title='The same fit to %d shifted or mirrored copies' % q['copies']); ax.text(q['star'] - 2, ax.get_ylim()[1] * .85, 'the star itself', ha='right', color=INK); ax.grid(axis='y', color=GRID, lw=.7); ax.set_axisbelow(True)
fig.savefig('figure.png', dpi=160, facecolor='white'); im = Image.open('figure.png').convert('RGB'); im.save('../../assets/wdj2043-0705/figure.webp', quality=78, method=6); print(im.size)
