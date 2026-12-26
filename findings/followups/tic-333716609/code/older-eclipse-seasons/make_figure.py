"""Draws the figure from the tables in this folder. Run: uv run --with numpy,matplotlib,pillow python make_figure.py OUT.webp"""
import sys, io, csv, contextlib, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
src = open('check.py').read().split("print('HARVARD PLATES")[0]; exec(src)      # same tables, eclipse shape and depth fit as check.py
INK, SUB, GRID_, BLUE, ORANGE, AQUA = '#191919', '#666666', '#e4e4e4', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.size': 10.5, 'font.family': 'DejaVu Sans', 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
pct = lambda m: 100 * (1 - 10**(-.4 * np.asarray(m, float))); t = np.arange(1896, 2072.01, .1); curve = lambda gap: pct(sum(season(t, 2012.4 + n * gap) for n in (-3, -2, -1, 0, 1, 2)))
fig = plt.figure(figsize=(10, 8), dpi=150); gs = fig.add_gridspec(2, 3, height_ratios=[1.35, 1], hspace=.36, wspace=.12, left=.095, right=.985, top=.95, bottom=.075)
ax = fig.add_subplot(gs[0, :]); ax.grid(axis='y', color=GRID_, lw=.8); ax.set_axisbelow(True)
E = np.array([curve(g) for g in np.arange(45, 52.01, .25)]); ax.fill_between(t, E.min(0), E.max(0), color='#d9d9d9', alpha=.6, lw=0); ax.plot(t, curve(43.), color=SUB, lw=1.5, ls=(0, (4, 3))); ax.plot(t, curve(49.), color=INK, lw=2)
r, s = num('a'), num('a_err')
for a, b in ((1899, 1903), (1903, 1908), (1908, 1912), (1912, 1916), (1916, 1919), (1919, 1922), (1922, 1928), (1928, 1932), (1932, 1935), (1935, 1938), (1938, 1945), (1945, 1954), (1980, 1990)):
    k = (year >= a) & (year < b); d, e, n = depth(r, s, wrap(hours - EARLY), k); w = dip(wrap(hours - EARLY)) * (k & np.isfinite(r)); e = np.hypot(e, .03) if n > 1 else e; ax.errorbar((w * year).sum() / w.sum(), pct(d), 92 * e * 10**(-.4 * d), fmt='o', color=BLUE, ms=7, mec='white', mew=.8, lw=1.4, zorder=4)
B = [x for x in csv.DictReader(open('bamberg.csv')) if x['gaia_id'] == '3029635712602299776']; by, bh = np.array([(float(x['year']), wrap(float(x['hours']) + .5)) for x in B]).T; bv = np.array([[float(x[c]) if x[c] else np.nan for c in ('first', 'second')] for x in B]); o = dip(bh) < .02; bv = bv - np.nanmedian(bv[o], axis=0); ok = np.isfinite(bv).all(1); bm = np.nanmean(np.where(np.isfinite(bv).any(1)[:, None], bv, 0), axis=1)      # ok: plates used in both measurements
k = ok & (by < 1971); w = dip(bh[k]); d = (w * bm[k]).sum() / (w * w).sum(); ax.errorbar((w * by[k]).sum() / w.sum(), pct(d), 92 * .066 * 10**(-.4 * d), fmt='s', color=ORANGE, ms=8, mec='white', mew=.8, lw=1.4, zorder=4)
M = np.array([(float(x['year']), float(x['depth_percent']), float(x['error'])) for x in csv.DictReader(open('seasons.csv')) if not x['source'].startswith('PRO1')]); ax.errorbar(M[:, 0], M[:, 1], M[:, 2], fmt='D', color=AQUA, ms=6.5, mec='white', mew=.8, lw=1.4, zorder=4)
for x, y, h in ((1904, 36.5, 'Harvard plates'), (1966.6, 30, 'Bamberg plates'), (2012.4, 30, 'ASAS-3, Gaia, TESS\n(Skydex tic-333716609)')): ax.text(x, y, h, ha='left' if x < 1920 else 'center', va='bottom', color=INK, fontsize=10)
ax.annotate('published cycle,\n43.0 years:\nback in 2042', (2042.4, 0), (2029.5, -12.5), ha='center', va='center', color=SUB, fontsize=9.5, arrowprops=dict(arrowstyle='-', color=SUB, lw=.8)); ax.annotate('49-year spacing:\nback around 2048\n(grey: 2044 to 2051)', (2048.3, 0), (2055, -12.5), ha='center', va='center', color=INK, fontsize=9.5, arrowprops=dict(arrowstyle='-', color=INK, lw=.8))
ax.set_xlim(1896, 2070); ax.set_ylim(-23, 44); ax.set_yticks(range(-10, 41, 10)); ax.set_ylabel('light lost in mid-eclipse (%)'); ax.set_title('Eclipse seasons of BD-13 2199 (TIC 333716609)'); ax.tick_params(length=0)
h = wrap(hours - EARLY); P_ = [('Harvard 1908-22: eclipses', h, r, (year >= 1908) & (year < 1922), BLUE, 'o'), ('Harvard 1921-32: none seen', h, r, (year >= 1921) & (year < 1932), BLUE, 'o'), ('Bamberg 1964-70: likely eclipses', bh, bm, k, ORANGE, 's')]
for j, (ti, hh, v, q, col, mk) in enumerate(P_):
    X = 30 if j == 2 else 13
    ax = fig.add_subplot(gs[1, j]); ax.grid(axis='y', color=GRID_, lw=.8); ax.set_axisbelow(True); q = q & np.isfinite(v) & (abs(hh) < X); ax.axvspan(-2.6, 2.6, color='#efefef', lw=0, zorder=0); ax.axhline(0, color=SUB, lw=1, ls=(0, (4, 3)))
    ax.plot(hh[q], v[q], mk, color=col, ms=6, mec='white', mew=.7, alpha=.9); ax.set_ylim(.79, -.5); ax.set_xlim(-X, X); ax.set_xticks([-24, -12, 0, 12, 24] if j == 2 else [-12, -6, 0, 6, 12]); ax.set_title(ti); ax.set_xlabel('hours from the middle of an eclipse'); ax.tick_params(length=0)
    if j: ax.set_yticklabels([])
    else: ax.set_ylabel('magnitudes fainter than usual\n(fainter is lower)')
    print(ti, 'points', q.sum(), 'outside the frame', (q & ((v > .79) | (v < -.5))).sum())
    ax.text(-X * .97, .75, 'clock shifted %s h' % ('0.5' if j == 2 else '1.2'), ha='left', va='bottom', color=SUB, fontsize=9)
    if j == 2: x = ~ok & np.isfinite(bv).any(1) & (by < 1971) & (abs(bh) < X); ax.plot(bh[x], bm[x], 's', mfc='white', mec=ORANGE, mew=1.3, ms=5.5); print('hollow (used in one measurement only):', x.sum())
b = io.BytesIO(); fig.savefig(b); im = Image.open(b).convert('RGB'); im.save(sys.argv[1], 'WEBP', quality=86, method=6); print(im.size)
