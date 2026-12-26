"""make_figure.py: draws the figure from results.csv (made by weigh.py) and visits.csv. Needs numpy, matplotlib, pillow."""
import csv, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from weigh import V, fit, weigh, columns
INK, SOFT, GRID, BLUE, ORANGE = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230'
plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': INK, 'axes.edgecolor': GRID})
R = [r for r in csv.DictReader(open('results.csv'))]; fig, (a, b) = plt.subplots(2, 1, figsize=(10, 11.6), height_ratios=[2.35, 1], gridspec_kw=dict(hspace=.27, left=.285, right=.965, top=.915, bottom=.055))
UNSURE = ('Gaia 113302684673481216', 'PM J18496+2731')      # light of the single stars uncertain, see README
y = 0; ys = []
for g in ('new', 'known', 'outlier'):
    for r in [x for x in R if x['group'] == g]:
        f = lambda k: float(r[k]); ys.append((y, r['name'].replace(' (one star of A 1092)', '')))
        one, two = sorted((f('one_star_G'), f('one_star_K'))), f('two_stars_own_light')
        a.plot(one, [y, y], color='#8a8a8a', lw=9, solid_capstyle='butt', zorder=2); a.plot([two, two], [y - .27, y + .27], color='#a8a8a8' if r['name'] in UNSURE else INK, lw=2.2, solid_capstyle='butt', zorder=3)
        a.plot([one[1], max(two, f('mass_heavy'))], [y, y], color=GRID, lw=1, zorder=1)
        a.errorbar(f('mass_heavy'), y, xerr=f('mass_heavy_err'), fmt='o', ms=9, color=BLUE, mfc=BLUE if g == 'new' else 'white', mew=1.8, elinewidth=2, zorder=4)
        y -= 1
    y -= .9
a.set_yticks([q for q, _ in ys], [n for _, n in ys]); a.set_ylim(y + 1.2, 2.9); a.set_xlim(.3, 2.62); a.tick_params(length=0); a.xaxis.grid(True, color=GRID, lw=1); a.set_axisbelow(True)
a.set_xlabel('Mass (Suns)'); [s.set_visible(False) for x in (a, b) for s in x.spines.values()]
for q, t in ((.85, 'No extra body known inside'), (-7.05, 'Already known to be two stars'), (-14.95, 'Published before, not explained')): a.text(-.012, q, t, transform=a.get_yaxis_transform(), ha='right', va='center', color=SOFT, fontsize=10, style='italic')
h = [plt.Line2D([], [], color='#8a8a8a', lw=9), plt.Line2D([], [], color=INK, marker='|', ms=13, mew=2.2, lw=0), plt.Line2D([], [], color=BLUE, marker='o', ms=9, lw=2)]
a.legend(h, ['one normal star giving all the light of the pair', "two equal normal stars sharing this star's visible light", 'least mass that explains the pull'], loc='upper right', bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=10, ncols=1, handlelength=1.6)
a.set_title('Each of these stars seems too heavy to be one normal star', loc='left', x=-.40, fontsize=14, fontweight='bold', pad=26)
a.text(-.40, 1.018, 'Grey bars run from visible light (Gaia G) to infrared light (2MASS K). Pale ticks: light uncertain', transform=a.transAxes, color=SOFT, fontsize=10.5)
N = 'BD+70 720 (one star of A 1092)'; A, B = np.array(V[N, 'heavy']), np.array(V[N, 'partner']); p, k, j = fit(A, B); m, rel = weigh(p, k); u = rel[:2] / np.hypot(*rel[:2]); t = np.linspace(-2.5, 2.35, 100)
for d, first, sg, col, lab, bend in ((A, True, 1, BLUE, 'heavier star', m[7]), (B, False, -1, ORANGE, 'its partner', m[8])):
    X = columns(d, sg, first, False, None); q = p.copy(); i0 = 1 + (0 if first else k); q[i0 + 4:i0 + 6] = 0; r = d[:, 3] - X @ q; s = np.hypot(d[:, 4], j[0 if first else 1])
    c = sg * (u[0] * np.sin(np.radians(d[:, 1])) + u[1] * np.cos(np.radians(d[:, 1]))); good = abs(d[:, 3] - X @ p) < 5 * s; e = np.linspace(-3, 2.8, 15); T, D, E = [], [], []
    for lo, hi in zip(e, e[1:]):
        w = good & (d[:, 0] >= lo) & (d[:, 0] < hi)
        if (c[w] ** 2 / s[w] ** 2).sum() ** -.5 > .12 or w.sum() < 3: continue
        W = 1 / s[w] ** 2; T.append((W * d[w, 0]).sum() / W.sum()); D.append((W * c[w] * r[w]).sum() / (W * c[w] ** 2).sum()); E.append((W * c[w] ** 2).sum() ** -.5)
    b.plot(2017.5 + t, bend * t * t / 2, color=col, lw=2, zorder=3); b.errorbar(2017.5 + np.array(T), D, yerr=E, fmt='o', ms=8, color=col, mec='white', mew=1.2, elinewidth=1.8, zorder=4)
    b.text(2017.5 + 2.42, bend * 2.35 ** 2 / 2, lab, va='center', fontsize=11, bbox=dict(fc='white', ec='none', pad=2))
b.set_xlim(2014.6, 2020.7); b.set_xticks(range(2015, 2021)); b.yaxis.grid(True, color=GRID, lw=1); b.set_axisbelow(True); b.tick_params(length=0); b.tick_params(axis='y', colors=SOFT)
b.set_ylabel('Shift toward the other star\n(thousandths of an arcsecond)'); b.set_title('How it is measured: BD+70 720, two stars of nearly equal brightness', loc='left', x=-.40, fontsize=14, fontweight='bold', pad=26)
b.text(-.40, 1.045, 'Gaia positions after taking out steady motion and parallax. The heavier star bends less.', transform=b.transAxes, color=SOFT, fontsize=10.5)
fig.savefig('figure.png', dpi=130, facecolor='white')
from PIL import Image; Image.open('figure.png').convert('RGB').save('../../assets/gaia-dr4-eight-overweight-stars/figure.webp', quality=88, method=6)
