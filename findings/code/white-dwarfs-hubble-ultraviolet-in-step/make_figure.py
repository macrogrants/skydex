"""Draws the figure from the CSV files. Usage: uv run --with numpy,matplotlib,pillow python make_figure.py figure.webp   (after check.py, which writes numbers.json)"""
import io, json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from PIL import Image
from check import TAU, fit, hubble, optical, table
INK, DIM, BLUE, OR = '#191919', '#666666', '#257de0', '#f47230'
plt.rcParams.update({'font.size': 11, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': DIM, 'ytick.color': DIM, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#ececec', 'axes.axisbelow': True, 'legend.frameon': False})
fig, ax = plt.subplots(1, 3, figsize=(15.4, 5.2), gridspec_kw=dict(width_ratios=[1.15, 1.15, 1])); u = np.linspace(0, 2, 400); J = json.load(open('numbers.json'))

def fold(t, y, e, c, n):
    """averages in n parts of the cycle, centred on 0, 1/n, ..., repeated for a second cycle"""
    p = (c['f']*(t-c['tref'])-c['phase']) % 1; b = np.floor(p*n+.5).astype(int) % n; k = [i for i in range(n) if (b == i).any()]
    x = np.array(k)/n; m = np.array([np.average(y[b == i], weights=1/e[b == i]**2) for i in k]); s = np.array([(1/e[b == i]**2).sum()**-.5 for i in k]); return np.r_[x, x+1], np.r_[m, m], np.r_[s, s]

def two_waves(k):
    """curve of the fit with a second wave at twice the spin rate, in percent"""
    return lambda p: k[0]*np.cos(TAU*p)+k[1]*np.sin(TAU*p)+k[2]*np.cos(2*TAU*p)+k[3]*np.sin(2*TAU*p)

def panel(a, title, optical_file, hubble_file, band, period, tref, per_exposure, n, shapes=None):
    c = optical(optical_file, period, tref); g, t, y, e, *_ = hubble(hubble_file, band); grp = g if per_exposure else np.array(['all']*len(g)); r = fit(t, y, e, grp, c)
    b = c['bands']['zg']; off = b['phase']-c['phase']; uv, vis = (two_waves(shapes[k]['coefficients']) for k in ('ultraviolet', 'zg')) if shapes else (lambda p: r['percent']*np.cos(TAU*(p-r['offset'])), lambda p: b['percent']*np.cos(TAU*(p-off)))
    # levels from the fit with the curve in it, so that gaps in the cycle do not shift them
    m = np.zeros(len(y)); w = 1+uv(c['f']*(t-c['tref'])-c['phase'])/100
    for q in set(grp): k = grp == q; m[k] = (y[k]*w[k]/e[k]**2).sum()/(w[k]**2/e[k]**2).sum()
    R = [z for z in table(optical_file) if z['band'] == 'zg']; to, mo, eo = (np.array([float(z[k]) for z in R]) for k in ('mjd_tdb', 'mag_minus_median', 'error')); k = abs(mo) < .12; fo = 10**(-.4*mo[k]); fo = fo/(fo.mean()-vis(c['f']*(to[k]-tref)-c['phase']).mean()/100)
    x, v, s = fold(to[k], 100*(fo-1), 100*np.hypot(eo[k], .005), c, 20); a.errorbar(x, v, s, fmt='s', color=OR, ms=5, lw=1.2, label='visible light (ZTF g)'); a.plot(u, vis(u), color=OR, lw=2)
    x, v, s = fold(t, 100*(y/m-1), 100*e/m, c, n); a.errorbar(x, v, s, fmt='o', color=BLUE, ms=6, lw=1.2, label='ultraviolet (Hubble)'); a.plot(u, uv(u), color=BLUE, lw=2)
    a.plot(u, -uv(u), '--', color='#999999', lw=1.3, label='ultraviolet curve upside down (opposite phase, not seen)'); a.set_xlim(0, 2); a.set_xticks([0, .5, 1, 1.5, 2]); a.set_xlabel('spin cycles (0 = maximum of a sine fitted to visible light)'); a.set_ylabel('brightness, % from the mean'); a.set_title(title, loc='left', fontsize=12.5, fontweight='bold'); a.set_ylim(-8, 7); return c, r

c1, _ = panel(ax[0], 'WDJ0412+7549, spin 2.29 hours', 'optical_wdj0412.csv', 'hubble_wdj0412.csv', '1750-3100', 8240.8, 58500., False, 20)
c2, r2 = panel(ax[1], 'SDSS J1529+2928, spin 38.1 minutes', 'optical_j1529.csv', 'hubble_j1529.csv', 'stripe B', 2288.7943, 57950., True, 12, J['SDSS J1529+2928']['hubble']['shape'])
a = ax[2]; lam, size, err = [], [], []
for b in ('1750-2000', '2000-2300', '2300-2600', '2600-2900', '2900-3100'): q = hubble('hubble_wdj0412.csv', b); r = fit(q[1], q[2], q[3], np.array(['all']*len(q[1])), c1); lam.append(np.mean([float(z) for z in b.split('-')])); size.append(r['percent']); err.append(r['error'])
for b, l in (('zg', 4746), ('zr', 6366)): lam.append(l); size.append(c1['bands'][b]['percent']); err.append(c1['bands'][b]['error'])
a.errorbar(np.array(lam)/10, size, err, fmt='o', color=INK, ms=7, lw=1.5, label='WDJ0412+7549')
for side, line in (('cooler', '-'), ('hotter', ':')): a.plot(np.array(lam)/10, J['WDJ0412+7549']['region']['8546'][side]['model'], line, color='#888888', lw=1.6, label=f'one {side} region (model)', zorder=0)
a.errorbar([267.5], [r2['percent']], [r2['error']], xerr=[22], fmt='D', color='#6a4ce2', ms=7, lw=1.5, label='SDSS J1529+2928'); a.errorbar([474.6, 636.6], [c2['bands'][b]['percent'] for b in ('zg', 'zr')], [c2['bands'][b]['error'] for b in ('zg', 'zr')], fmt='D', color='#6a4ce2', ms=7, lw=1.5)
a.set_ylim(0, 9.5); a.set_xlim(150, 680); a.set_xlabel('wavelength (nm)'); a.set_ylabel('size of the wave, % to either side of the mean'); a.set_title('Size of the wave by wavelength', loc='left', fontsize=12.5, fontweight='bold'); a.legend(loc='upper right', fontsize=10, handletextpad=.4)
fig.tight_layout(w_pad=2.2, rect=(0, .07, 1, 1)); h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc='lower left', bbox_to_anchor=(.04, 0), ncol=3, fontsize=11, handletextpad=.4); b = io.BytesIO(); fig.savefig(b, dpi=110, format='png'); Image.open(b).convert('RGB').save(sys.argv[1], quality=84, method=6)
