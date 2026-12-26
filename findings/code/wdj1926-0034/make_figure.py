"""Draws the figure of the spectra (spectrum.webp).  Run in this folder:  uv run --with numpy,matplotlib,pillow python make_figure.py spectrum.webp
Reads the tables of check_spectrum.py, chi2_map.csv and velocities.csv."""
import sys, csv, io, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from check_spectrum import *
INK, DIM, BLUE, OR, AQ = '#191919', '#666666', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.size': 10.5, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': DIM, 'ytick.color': DIM, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#ececec', 'axes.axisbelow': True, 'legend.frameon': False})
fig, ax = plt.subplots(1, 3, figsize=(15, 5)); two = lambda x: np.r_[x, np.array(x) + 1]; same = lambda y: np.r_[y, y]; title = lambda a, s: a.set_title(s, loc='left', fontsize=12, fontweight='bold')
# 1 hydrogen lines
a = ax[0]; g, f, e = coadd(F, E, range(N)); 
for n, (nm, l0, w_) in enumerate((('H-beta', 4861.33, 85), ('H-gamma', 4340.46, 78), ('H-delta', 4101.73, 72))):
    m = abs(g - l0) < w_; off = (2 - n) * .42; xx = g[m] - l0
    for nn, col, st in (('T30000_logg8.0', OR, '--'), ('T30000_logg5.5', BLUE, '-')):
        y = np.interp(g[m], mw * (1 + 20 / C), M[nn]); A = np.vander(xx / w_, 3) * y[:, None]; q = np.linalg.lstsq(A / e[m][:, None], f[m] / e[m], rcond=None)[0]; fit = A @ q
        if col == OR: base = np.median(fit[abs(xx) > w_ - 25]); a.plot(xx, fit / base + off, st, color=col, lw=2, label='model, log g 8 (white dwarf)' if n == 0 else None)
        else: a.plot(xx, f[m] / base + off, '-', color=INK, lw=.9, label='star, mean of 20 exposures' if n == 0 else None); a.plot(xx, fit / base + off, st, color=col, lw=2, label='model, log g 5.5' if n == 0 else None)
    a.text(-88, 1.13 + off, nm, fontsize=10, ha='left')
a.set_ylim(.48, 2.42); a.set_xlim(-90, 90); a.set_yticks([]); a.set_xlabel('distance from the line centre (Å)'); a.set_ylabel('brightness, shifted for clarity'); a.legend(loc='upper right', fontsize=9, ncol=1); title(a, 'Hydrogen lines, models at 30,000 K')
# 2 gravity
a = ax[1]; R = np.genfromtxt('chi2_map.csv', delimiter=',', names=True); names = [n for n in R.dtype.names if n.startswith('logg')]; best_ = np.array([R[n].min() for n in names]); lg = np.linspace(4.5, 9, len(names)); a.axvspan(6.2, 9, color='#fbe3d6', lw=0); a.plot(lg, best_ - best_.min(), 'o-', color=BLUE, lw=2, ms=6); a.set_ylim(-12, 400); a.set_xlim(4.4, 9); a.text(7.0, 40, 'needed to spin or\norbit in 298 s: over 6.2', fontsize=9.5, va='center'); a.annotate('best fit, 5.4', (5.4, 2), (4.7, 110), fontsize=9.5, arrowprops=dict(arrowstyle='-', color=DIM)); a.set_xlabel('surface gravity, log g'); a.set_ylabel('chi-square, worse than the best fit by'); title(a, 'Misfit of the lines at each gravity')
# 3 velocity
a = ax[2]; v = np.genfromtxt('velocities.csv', delimiter=',', names=True); h, vs, es, vn, en = (v[k] for k in v.dtype.names); A = np.c_[np.ones(N), np.cos(2 * np.pi * h), np.sin(2 * np.pi * h)]; q = np.linalg.lstsq(A / es[:, None], vs / es, rcond=None)[0]; u = np.linspace(0, 2, 200); a.errorbar(two(h), same(vs - q[0]), same(es), fmt='o', color=BLUE, ms=6, lw=.8, alpha=.75, label='star, each exposure'); a.plot(u, np.cos(2 * np.pi * u) * q[1] + np.sin(2 * np.pi * u) * q[2], color=BLUE, lw=2); a.plot(two(h), same(vn - np.average(vn, weights=1 / en ** 2)), 's', color=OR, ms=5, label='another star on the slit')
a.set_ylim(-250, 330); a.set_xlabel('cycles of 298.31 s after light maximum'); a.set_ylabel('velocity (km/s, up = away from us)'); a.legend(loc='upper right', fontsize=9, ncol=2, handletextpad=.3, columnspacing=1); title(a, 'Line velocity (probable, one night)')
fig.tight_layout(w_pad=2.5); b = io.BytesIO(); fig.savefig(b, dpi=110, format='png'); from PIL import Image; Image.open(b).convert('RGB').save(sys.argv[1], quality=85, method=6)
