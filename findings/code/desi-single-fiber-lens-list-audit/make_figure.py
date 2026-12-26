"""Draws the figure from examples.csv and rows.csv. usage: uv run --with numpy,matplotlib,pillow python make_figure.py out.webp"""
import csv, io, os, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = np.genfromtxt(H + '/examples.csv', delimiter=',', skip_header=1); w = D[:, 0]
R = [r for r in csv.DictReader(open(H + '/rows.csv')) if r['sample'] == 'unseen' and float(r['p_lens']) > .9]; n = len(R)
INK, MUTE, BLUE, ORANGE = '#191919', '#666666', '#257de0', '#f47230'
plt.rcParams.update({'font.size': 11, 'text.color': INK, 'axes.labelcolor': MUTE, 'xtick.color': MUTE, 'ytick.color': MUTE, 'axes.edgecolor': '#cccccc', 'axes.spines.top': False, 'axes.spines.right': False})
fig = plt.figure(figsize=(11, 11.2)); gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, .95], hspace=.42, left=.075, right=.975, top=.955, bottom=.055)

def smooth(y, e, k):
    v = np.where(np.isfinite(e), 1 / e**2, 0); f = np.where(np.isfinite(y), y, 0); g = np.ones(k); return np.convolve(f * v, g, 'same') / np.maximum(np.convolve(v, g, 'same'), 1e-12)

def spec(ax, y, z, lines, claim, title, top, lo, k, x0, x1):
    m = (w > x0) & (w < x1); ax.plot(w[m], y[m], lw=.8, color='#444444'); ax.set_xlim(x0, x1); ax.set_ylim(lo, top); ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold', color=INK)
    for name, l, dx, ha in lines:
        L = l * (1 + z); p = np.nanmax(y[abs(w - L) < 10]) if name != claim[0] else np.nanmax(y[abs(w - L) < 10]); a = (top - lo)
        ax.plot([L, L], [p + .03 * a, p + .09 * a], color=BLUE, lw=1.6, solid_capstyle='round'); ax.text(L + dx, p + .11 * a, name + ('\n' + claim[1] if name == claim[0] else ''), ha=ha, va='bottom', fontsize=10, color=INK, fontweight='bold' if name == claim[0] else 'normal', linespacing=1.15)
    ax.set_ylabel('Flux (1e-17 erg/s/cm2/angstrom)', fontsize=9.5); ax.grid(axis='y', color='#eeeeee', lw=.8); ax.set_axisbelow(True)

a = fig.add_subplot(gs[0]); y = smooth(D[:, 1], D[:, 2], 3)
spec(a, y, .15440, [('[O II]', 3728.6, 0, 'center'), ('[O III]', 5008.2, 0, 'center'), ('H-alpha', 6564.6, -12, 'right'), ('[S II]', 6725.5, 10, 'left')], ('H-alpha', 'published as [O II]\nat redshift 1.032'), 'Another galaxy\'s line: DESI-110.0694+45.4716. Every blue mark fits redshift 0.154', 12.5, 1, 3, 4150, 8100)
for l, x, ha, h in ((4934.2, 0, 'center', 8.6), (6564.6, -14, 'right', 11.2)): a.text(l * 1.05317 + x, h, 'galaxy\nat 0.053', fontsize=9.5, color=MUTE, ha=ha, va='center', linespacing=1.1)
b = fig.add_subplot(gs[1]); y = smooth(D[:, 3], D[:, 4], 9)
spec(b, y, 1.0605, [('Mg II (broad)', 2799.5, 0, 'center'), ('[O II]', 3728.6, 0, 'center'), ('H-gamma (broad)', 4341.7, 0, 'center')], ('[O II]', 'published redshift 1.061'), 'One object: DESI-030.8554-10.3856, a quasar at the published source redshift', 5.0, 0, 9, 4300, 9500)
b.set_xlabel('Wavelength (angstroms)')

c = fig.add_subplot(gs[2]); q = c.get_position(); c.set_position([.215, q.y0, .76, q.height]); CL = [('Flagged, all classes', None), ('Another galaxy\'s line', 'other-galaxy-line'), ('One object, not two', 'one-object'), ('Foreground galaxy\'s line', 'foreground-line')]
RNG = {'rule': (18.1, 29.1), 'second': (19.2, 30.4)}     # from check_numbers.py
for i, (name, k) in enumerate(CL):
    for j, (t, col) in enumerate((('rule', BLUE), ('second', ORANGE))):
        q = sum((r[t] == k) if k else (r[t] != 'none') for r in R); yy = -i - .2 + (.4 if j == 0 else 0); s = 100 * q / n; c.barh(yy, s, height=.36, color=col, label={'rule': 'Our rule, fixed before these rows were opened', 'second': 'Second test, changed after its first results'}[t] if i == 0 else None)
        x = s
        if k is None: x = RNG[t][1]; c.plot(RNG[t], [yy, yy], color=INK, lw=1.3); [c.plot([v, v], [yy - .07, yy + .07], color=INK, lw=1.3) for v in RNG[t]]
        c.text(x + .5, yy, f'{q} ({s:.1f}%)', va='center', fontsize=10.5, color=INK)
c.set_yticks([-i for i in range(4)], [x[0] for x in CL], fontsize=11, color=INK); c.tick_params(axis='y', length=0); c.set_xlim(0, 40); c.set_xlabel(f'Share of the {n} rows (%), black lines: 95% counting range'); c.grid(axis='x', color='#eeeeee', lw=.8); c.set_axisbelow(True); c.spines['left'].set_visible(False)
c.set_title(f'The {n} rows with published lens probability above 0.9', loc='left', x=-.185, fontsize=11.5, fontweight='bold'); c.legend(loc='lower right', frameon=False, fontsize=10.5)
buf = io.BytesIO(); fig.savefig(buf, dpi=130, facecolor='white'); Image.open(buf).convert('RGB').save(sys.argv[1], quality=82, method=6); print(os.path.getsize(sys.argv[1]) // 1024, 'KB')
