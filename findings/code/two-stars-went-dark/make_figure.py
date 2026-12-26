"""make_figure.py [out.webp] : draws the figure of the page from the tables in this folder (numpy, pandas, matplotlib, pillow)"""
import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
gaia, dec, nir, wise = (pd.read_csv(f + '.csv', dtype={'star': str}) for f in ('gaia', 'decam_i', 'near_infrared', 'wise')); vis = pd.read_csv('vista_ks.csv', dtype={'star': str}); neo, atl = pd.read_csv('neowise_star2.csv'), pd.read_csv('atlas_star1.csv'); P = json.load(open('stamps.json'))
INK, SOFT, GRID = '#191919', '#666666', '#e4e4e4'; G, I, K, W1, W2, A = '#257de0', '#f47230', '#00b894', '#6a4ce2', '#ee7fac', '#8a8378'
plt.rcParams.update({'font.size': 9.5, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.edgecolor': '#b5b5b5', 'axes.labelcolor': INK, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.linewidth': .8})
yr = lambda d: np.array([pd.Timestamp(x).year + (pd.Timestamp(x).day_of_year - .5)/365.25 for x in d]); mag = lambda f: -2.5*np.log10(f)
fig = plt.figure(figsize=(11, 7.7)); outer = fig.add_gridspec(1, 2, left=.062, right=.988, top=.922, bottom=.05, wspace=.13)
NAME = {'1': 'Star 1   Gaia DR4 5339891817928969728', '2': 'Star 2   Gaia DR4 5333664562011214208'}
for c, s in enumerate('12'):
    g = outer[c].subgridspec(3, 1, height_ratios=[1.2, 2.35, 1.3], hspace=.1); st = g[0].subgridspec(1, 4, wspace=.05); fig.text([.062, .547][c], .966, NAME[s], fontsize=11.5, weight='bold')
    first = np.array(next(iter(P[s].values()))); top = np.percentile(first, 99.3)
    for j, (d, im) in enumerate(P[s].items()):
        a = fig.add_subplot(st[j]); a.imshow(np.array(im), origin='lower', cmap='gray_r', vmin=-.04*top, vmax=.55*top); a.set_xticks([]); a.set_yticks([]); a.set_title(pd.Timestamp(d).strftime('%-d %b %Y'), fontsize=9, color=INK, pad=3)
        for p, q in (((41, 50), (30, 30)), ((30, 30), (41, 50))): a.plot(p, q, color='#d0342c', lw=1.5)
        if j == 0: a.plot([4, 4 + 5/.2623], [4, 4], color=INK, lw=2); a.text(4, 6, '5"', fontsize=8.5, color=INK, va='bottom', bbox=dict(fc='white', ec='none', pad=.6, alpha=.75))
    a = fig.add_subplot(g[1]); x = gaia[gaia.star == s]; r = x[x.recorded == 1]; m = x[(x.recorded == 0) & (x.t_days_since_2010 > r.t_days_since_2010.max()) & (x.field_stars_recorded > 0)]
    a.plot(yr(r.date), r.G_minus_median, 'o', ms=4.2, color=G, mec='white', mew=.4, label='Gaia, G', zorder=3)
    a.plot(yr(m.date), np.full(len(m), 5.25), '|', ms=8, mew=.9, color=G, alpha=.75); a.text([2017.75, 2016.4][c], 5.0, 'Gaia passed over the star and did not record it', fontsize=8.5, color=SOFT, va='bottom')
    d = dec[dec.star == s].copy(); f, e = d.flux_1.where(d.flux_1.notna(), d.flux_2 - d.empty_median_2), d.err_1.where(d.err_1.notna(), d.empty_scatter_2); t = yr(d.date); on = (f/e > 10).values
    a.plot(t[on], mag(f[on]), 's', ms=6.5, color=I, mec='white', mew=.6, label='DECam, i', zorder=4); lim = mag(np.clip(f[~on], 0, None) + 3*e[~on]); a.plot(t[~on], lim, 'v', ms=7, mfc='white', mec=I, mew=1.5, label='DECam, i: 3-sigma limit', zorder=4)
    v = vis[(vis.star == s) & (vis.err_2 < .1)]; f = (v.fraction_1 + v.fraction_2)/2; e = np.maximum(v.empty_scatter_1, v.err_2)
    a.errorbar(yr(v.date), mag(f), yerr=[mag(f) - mag(f + e), mag(f - e) - mag(f)], fmt='D', ms=5, color=K, mec='white', mew=.5, ecolor=K, elinewidth=1, label='VISTA, Ks (infrared)', zorder=5)
    if s == '1': q = atl[atl.good_exposures >= 10]; a.plot(yr(q.month + '-15'), mag(1 + (q.median_flux_uJy - q.median_flux_uJy.median())/327.), 'o', ms=4, mfc='none', mec=A, mew=1, label='ATLAS, o (monthly)', zorder=2)
    a.set_ylim(5.6, -.55); a.set_xlim(2013.85, 2027.1); a.grid(color=GRID, lw=.7); a.set_axisbelow(True); a.axhline(0, color='#9a9a9a', lw=.8, zorder=1); a.tick_params(labelbottom=False)
    if c == 0: a.set_ylabel('magnitudes fainter than normal')
    if c == 0: a.legend(loc='lower right', bbox_to_anchor=(1., .15), fontsize=8.7, frameon=True, facecolor='white', edgecolor='none', framealpha=.9, handletextpad=.3, borderpad=.3)
    b = fig.add_subplot(g[2], sharex=a)
    if s == '1':
        w = wise[wise.star == s].copy(); w['f'] = (w.fraction_1 + w.fraction_2)/2; w['e'] = np.maximum(w.err_1, w.err_2)   # mean of the two measurements, larger of the two errors
        for k, col, mk, lab in (('W1', W1, 'o', 'WISE 3.4 micron'), ('W2', W2, '^', 'WISE 4.6 micron')):
            q = w[w.band == k]; t = np.array([2023. if y == '2021-24' else float(y) + .5 for y in q.year]) + (-.06 if k == 'W1' else .06); bad = (np.arange(len(q)) == len(q) - 1) & (k == 'W1')
            b.errorbar(t[~bad], q.f[~bad], yerr=q.e[~bad], xerr=np.where(t[~bad] > 2022, 1.9, 0), fmt=mk, ms=6.5, color=col, mec='white', mew=.6, elinewidth=1.4, label=lab, zorder=3)
            if bad.any(): b.errorbar(t[bad], q.f[bad], yerr=q.e[bad], xerr=1.9, fmt=mk, ms=6.5, mfc='white', mec=col, color=col, mew=1.4, elinewidth=1.4, zorder=3)
    else:
        for k, col, mk in (('W1', W1, 'o'), ('W2', W2, '^')): b.errorbar(yr(neo['first']) + (-.03 if k == 'W1' else .03), neo['star2_fraction_' + k], yerr=neo['err_' + k], fmt='-' + mk, ms=6, lw=1, color=col, mec='white', mew=.6, elinewidth=1.3, zorder=3)
    b.axhline(1, color='#9a9a9a', lw=.8, zorder=1); b.set_ylim(0, 2.35); b.set_yticks([0, .5, 1, 1.5, 2]); b.grid(color=GRID, lw=.7); b.set_axisbelow(True); b.set_xticks(range(2015, 2028, 2)); c == 0 and b.legend(loc='upper left', fontsize=8.7, frameon=False, handletextpad=.3, borderpad=.2, ncol=2, columnspacing=1.)
    if c == 0: b.set_ylabel('light, 1 = normal')
out = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'; fig.savefig('fig_tmp.png', dpi=130, facecolor='white'); from PIL import Image; import os; Image.open('fig_tmp.png').convert('RGB').save(out, quality=84, method=6); os.remove('fig_tmp.png'); print(out, os.path.getsize(out)//1024, 'KB')
