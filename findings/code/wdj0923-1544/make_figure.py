"""Draws the figure from epochs.csv, atlas.csv, exposures.csv, spectra.csv, cycle.json, lines.json, comparison_stars.csv (run fit_cycle.py and measure_lines.py first).
usage: uv run --with numpy,matplotlib,pillow python make_figure.py [figure.webp]"""
import csv, json, sys, io, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p; from PIL import Image
INK, SEC, GRID, BLUE, RED, GREY = '#191919', '#666666', '#e6e6e6', '#257de0', '#ec4647', '#8c8c8c'
p.rcParams.update({'font.size': 13, 'text.color': INK, 'axes.labelcolor': SEC, 'xtick.color': SEC, 'ytick.color': SEC, 'axes.edgecolor': GRID, 'axes.spines.top': False, 'axes.spines.right': False, 'font.family': 'DejaVu Sans'})
C = json.load(open('cycle.json')); L = json.load(open('lines.json')); f = C['joint']['per_day']; p0 = C['joint']['brightest_at']
fig = p.figure(figsize=(12, 13.4), facecolor='white'); g = fig.add_gridspec(3, 1, height_ratios=[1, 1.75, 1.25], hspace=.36, left=.075, right=.975, top=.955, bottom=.055)
# 1 light curves
E = {}
for r in csv.DictReader(open('epochs.csv')):
    n = {'Gaia_G': 'Gaia G', 'ZTF_r': 'ZTF r', 'ZTF_g': 'ZTF g'}.get(r['band'] if r['band'][:4] == 'Gaia' else r['band'][:5])
    if n: E.setdefault((n, r['band']), []).append((float(r['bmjd_tdb']), float(r['mag']), float(r['err'])))
FLUX = dict(o=106.7, c=143.7)   # as in fit_cycle.py
for r in csv.DictReader(open('atlas.csv')): t = float(r['bmjd_tdb']); E.setdefault(('ATLAS', f"{r['band']}{int((t - 57230)//365.25)}"), []).append((t, -1.0857*float(r['ujy'])/FLUX[r['band']], 1.0857*float(r['err'])/FLUX[r['band']]))
D = {}
for (n, b), v in E.items():
    if len(v) < 10: continue
    t, m, e = np.array(v).T; k = abs(m - np.median(m)) < 4.5*np.maximum(e, 1.4826*np.median(abs(m - np.median(m)))); D.setdefault(n, []).append((t[k], m[k] - np.average(m[k], weights=1/e[k]**2), np.maximum(e[k], 0) + 1e-9))
s = g[0].subgridspec(1, 4, wspace=.08)
for i, (n, key) in enumerate((('Gaia G', 'Gaia G'), ('ZTF red', 'ZTF r'), ('ZTF green', 'ZTF g'), ('ATLAS', 'ATLAS'))):
    a = fig.add_subplot(s[i]); t, m, e = (np.concatenate(x) for x in zip(*D[key])); ph = (f*(t - 58600) - p0) % 1; nb = 7 if i == 0 else 10; j = (ph*nb).astype(int); W = 1/e**2
    q = np.array([[np.average(ph[j == k]), np.average(m[j == k], weights=W[j == k]), np.sqrt((W[j == k]**2*(m[j == k] - np.average(m[j == k], weights=W[j == k]))**2).sum())/W[j == k].sum()*np.sqrt((j == k).sum()/((j == k).sum() - 1))] for k in range(nb)])
    w = C['bands'][key]; x = np.linspace(-.1, 2.1, 400); a.plot(x, -w['half_size_mmag']*np.cos(2*np.pi*(x + p0 - w['brightest_at'])), color=GREY, lw=2, zorder=1)
    for o in (0, 1): a.errorbar(q[:, 0] + o, 1000*q[:, 1], 1000*q[:, 2], fmt='o', color=BLUE, ms=8, mec='white', mew=1.2, elinewidth=1.6, zorder=2)
    a.set_ylim(58, -58); a.set_xlim(0, 2); a.set_xticks([0, .5, 1, 1.5]); a.set_xticklabels(['0', '0.5', '1', '1.5']); a.grid(axis='y', color=GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); a.text(.03, .97, f"{n}: ±{w['half_size_mmag']:.0f}", transform=a.transAxes, va='top', fontsize=13)
    if i == 0: a.set_ylabel('brightness, millimagnitudes'); a.set_title('The cycle of 51.80 minutes, in three surveys', loc='left', fontsize=16, fontweight='bold', pad=10)
    else: a.set_yticklabels([])
    a.set_xlabel('phase (0 = brightest)')
# 2 spectra
S = {}
for r in csv.DictReader(open('spectra.csv')): S.setdefault((r['exposure'], r['camera']), []).append((float(r['wave']), float(r['flux']), float(r['ivar'])))
s = g[1].subgridspec(1, 2, width_ratios=[2.6, 1], wspace=.06); X = [('2012-1', 'exposure 1'), ('2012-2', 'exposure 2'), ('2012-3', 'exposure 3'), ('2012-4', 'exposure 4'), ('2024', '2024')]; LN = [(3971.2, 28, 'Hε'), (4102.9, 60, 'Hδ'), (4341.7, 85, 'Hγ'), (4862.7, 110, 'Hβ'), (6564.6, 110, 'Hα')]
for i, (cam, lo, hi, dw, deg) in enumerate((('blue', 3930, 5150, 8., 5), ('red', 6380, 6760, 10., 2))):
    a = fig.add_subplot(s[i]); G = np.arange(lo, hi + dw/2, dw); x = (G[1:] + G[:-1])/2; free = np.all([abs(x - l) > w for l, w, _ in LN], 0)
    for l, _, n in LN:
        if lo < l < hi: a.axvline(l, color=GRID, lw=1.5, zorder=0); a.text(l, 1.17, n, ha='center', fontsize=14)
    for k, (e, lab) in enumerate(X):
        w, y, iv = np.array(S[e, cam]).T; b = np.digitize(w, G) - 1; ok = (b >= 0) & (b < len(x)) & (iv > 0); W = np.bincount(b[ok], iv[ok], len(x)); v = np.bincount(b[ok], (y*iv)[ok], len(x))/np.maximum(W, 1e-9); u = (x - x.mean())/np.ptp(x); m = free & (W > 0); v = v/np.polyval(np.polyfit(u[m], v[m], deg, w=W[m]**.5), u); c = RED if e == '2012-2' else INK
        a.plot(x, v - .24*k, color=c, lw=2 if c == RED else 1.4); 
        if i == 0: a.text(3918, .97 - .24*k, lab, fontsize=13, color=INK, fontweight='bold' if c == RED else 'normal', va='center', ha='right')
    a.set_xlim(lo - (125 if i == 0 else 0), hi); a.set_ylim(-.22, 1.25); a.set_yticks([]); a.tick_params(length=0); a.spines['left'].set_visible(False); a.set_xlabel('wavelength, angstrom')
    if i == 0: a.set_title('The spectra, one 15-minute exposure each (shifted downwards for clarity)', loc='left', fontsize=16, fontweight='bold', pad=12)
# 3 line strength against phase
a = fig.add_subplot(g[2]); V = L['A Hb+Hg+Hd']['values']; h = C['spectra']; co = next(r for r in csv.DictReader(open('comparison_stars.csv')) if r['fibre'] == '920')
for k, (e, lab) in enumerate(X):
    x, (y, d) = h[e]['phase'], V[k]; c = RED if e == '2012-2' else BLUE; z = h[e]['covers']/2
    for o in ((-1, 0) if x + z > 1 else (0,)): a.errorbar(x + o, y, d, z, fmt='o', color=c, ms=11, mfc='white' if e == '2024' else c, mec=c if e == '2024' else 'white', mew=2 if e == '2024' else 1.5, elinewidth=2)
    if k < 4: [a.errorbar(x + o + .03, float(co[f'blue{k+1}']), float(co[f'e{k+1}']), fmt='s', color=GREY, ms=7, elinewidth=1.3, zorder=1) for o in ((-1, 0) if x + z > 1 else (0,))]
    a.text(x - .02 if e != '2024' else x - .025, y + d + .035, lab, ha='right' if e in ('2024', '2012-2') else 'center', fontsize=13)
a.set_xlim(-.2, 1.12); a.set_ylim(.4, 1.5); a.grid(axis='y', color=GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); a.set_xticks([0, .25, .5, .75, 1]); a.set_xlabel('phase (0 = brightest)'); a.set_ylabel('strength of Hβ + Hγ + Hδ')
a.set_title('How strong the hydrogen lines were, and when', loc='left', fontsize=16, fontweight='bold', pad=10)
H = [p.Line2D([], [], marker='o', color=BLUE, ms=10, lw=0, mec='white'), p.Line2D([], [], marker='o', color=BLUE, ms=10, lw=0, mfc='white', mew=2), p.Line2D([], [], marker='s', color=GREY, ms=7, lw=0)]
a.legend(H, ['this star, 2012 (bar: time covered)', 'this star, 2024', 'another hot white dwarf in the same 2012 exposures'], loc='upper right', ncol=3, frameon=False, fontsize=12, handletextpad=.3, columnspacing=1.2, bbox_to_anchor=(1.0, 1.03))
b = io.BytesIO(); fig.savefig(b, dpi=110); Image.open(b).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'figure.webp', quality=88, method=6)
