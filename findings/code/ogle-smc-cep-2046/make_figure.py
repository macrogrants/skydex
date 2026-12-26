"""Draws the figure from the attached tables; run measure.py first (it writes seasons.csv). usage: python make_figure.py out.webp   (numpy, matplotlib, pillow)"""
import contextlib, csv, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import measure as M
INK, SOFT, GRID, BLUE, ORANGE, AQUA, GREY = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230', '#00b894', '#8a8a8a'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.linewidth': .8})
S = list(csv.DictReader(open(M.H+'/seasons.csv'))); get = lambda f: np.array([[float(r['year']), float(r['main_swing_mag']), float(r['error'] or 0)] for r in S if f(r['data'])]).T
fig = plt.figure(figsize=(10.4, 7.8), dpi=125); gs = fig.add_gridspec(2, 4, height_ratios=(1.5, 1), hspace=.42, wspace=.08, left=.075, right=.985, top=.94, bottom=.075); A = fig.add_subplot(gs[0, :])
bad = get(lambda d: 'as printed' in d); A.plot(bad[0], bad[1], 'o', ms=8, mfc='white', mec=GREY, mew=1.6, label='same nights in the OGLE-III file (rescaled)', zorder=2)
for f, c, mk, lab in ((lambda d: 'difference' in d or d in ('OGLE-III', 'OGLE-IV'), BLUE, 'o', 'OGLE, infrared light (I)'), (lambda d: d.startswith('Gaia'), ORANGE, 's', 'Gaia, divided by 1.43'), (lambda d: d.startswith('TESS'), AQUA, 'D', 'TESS, scaled by five steady Cepheids')):
    p = get(f); e = p[2] if mk != 'D' else .2*p[1]; A.errorbar(p[0], p[1], e, fmt=mk, ms=8, mfc=c, mec='white', mew=1.2, ecolor=c, elinewidth=1.4, label=lab, zorder=3)
A.set_xlim(1996.8, 2026.6); A.set_ylim(0, .66); A.set_ylabel('swing of the main pulsation (magnitudes)'); A.grid(axis='y', color=GRID, lw=.8); A.set_axisbelow(True); A.legend(loc='upper left', ncol=2, frameon=False, fontsize=10.5, labelcolor=INK, bbox_to_anchor=(0, 1.01))
A.set_title('The pulsation of OGLE-SMC-CEP-2046 faded, came back and faded again', loc='left', fontsize=12.5, fontweight='bold')
for x, y, t in ((1998.9, .27, '1997: 0.28'), (2006.7, .062, '2006: 0.02'), (2013.0, .285, '2015: 0.27'), (2024.5, .185, '2023-25: 0.12')): A.text(x, y, t, color=INK, ha='left' if x < 2000 else 'center', fontsize=10.5)
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(M.H+'/measure.py').read().replace("open(H+'/seasons.csv', 'w', newline='')", "open(os.devnull, 'w')"), 'measure', 'exec'), G := {'__name__': '__main__', '__file__': M.H+'/measure.py'})
def fold(t, y, k=1):                                                                   # brightness change along the cycle, second pulsation taken out, brightest at 0
    B = np.c_[np.ones(len(t)), M.waves(t, [1/M.P1, 2/M.P1, 1/M.P2])]; c = np.linalg.lstsq(B, y, rcond=None)[0]; ph = (t/M.P1) % 1; m = c[1:5]
    w = sum(m[2*j]*np.cos(2*np.pi*(j+1)*M.X)+m[2*j+1]*np.sin(2*np.pi*(j+1)*M.X) for j in range(2)); x0 = M.X[np.argmin(w)]; return (ph-x0) % 1, y-c[0]-B[:, 5:]@c[5:], w, x0
pan = [('1997-98, OGLE', M.DIA, 560, 850, BLUE), ('2006, OGLE', M.O3, 3820, 4180, BLUE), ('2015-16, OGLE', M.O4, 7120, 7500, BLUE), ('July 2025, TESS', None, 0, 0, AQUA)]; first = None
for i, (title, a, lo, hi, c) in enumerate(pan):
    B = fig.add_subplot(gs[1, i], sharey=first); first = first or B
    if a is not None: u = a[(a[:, 0] >= lo) & (a[:, 0] < hi)]; ph, y, w, x0 = fold(u[:, 0], u[:, 1])
    else:
        t, f = G['KEEP']['2046', 94]; ph, y, w, x0 = fold(t, -f/G['k0']/G['I0']/.921); b = np.floor(ph*20).astype(int); y = np.array([y[b == j].mean() for j in range(20)]); ph = (np.arange(20)+.5)/20
    B.plot(np.r_[ph, ph+1], np.r_[y, y], 'o' if a is not None else 'D', ms=4.2 if a is not None else 5.5, mfc=c, mec='white', mew=.5, alpha=.85 if a is not None else 1, zorder=2); g = np.linspace(0, 2, 400); B.plot(g, np.interp((g+x0) % 1, np.r_[M.X, 1], np.r_[w, w[0]]), color=INK, lw=1.4, zorder=3)
    B.set_title(title, loc='left', fontsize=11); B.set_xlim(0, 2); B.set_xticks((0, 1, 2)); B.grid(axis='y', color=GRID, lw=.8); B.set_axisbelow(True); B.tick_params(labelleft=i == 0)
    if i == 0: B.set_ylim(.23, -.23); B.set_ylabel('change (magnitudes)')
    B.set_xlabel('cycles of 17.6 hours')
b = io.BytesIO(); fig.savefig(b, format='png'); im = Image.open(b).convert('RGB'); im.save(sys.argv[1], quality=86, method=6); print(im.size, os.path.getsize(sys.argv[1]))
