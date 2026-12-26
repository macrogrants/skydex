"""Draws the figure from gaia_visits.csv, predictions.csv and numbers.json (written by check.py --save). Usage: uv run --with numpy,matplotlib,pillow python make_figure.py figure.webp"""
import csv, io, json, sys, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
INK, DIM, BLUE, ORANGE, AQUA = '#191919', '#666666', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.size': 12, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': DIM, 'ytick.color': DIM, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#ececec', 'axes.axisbelow': True, 'legend.frameon': False})
R = list(csv.DictReader(open('gaia_visits.csv'))); num = lambda s: float(s) if s not in ('', 'nan') else np.nan; V = {k: np.array([num(r[k]) for r in R]) for k in R[0]}
J = json.load(open('numbers.json')); P = {r['step']: r for r in csv.DictReader(open('predictions.csv'))}; t = 2010 + V['time_bjd_tcb_minus_2455197.5'] / 365.25
fig, (a, b) = plt.subplots(2, 1, figsize=(10.4, 9.2), gridspec_kw=dict(height_ratios=[1, 1.15]))

visit = np.r_[0, np.cumsum(np.diff(t) > .5 / 365.25)]   # transits less than half a day apart are one visit
g = 10 ** (-.4 * (V['G_mag'] - np.median(V['G_mag'])))   # flux in G, 1 = median
for name, color, shift, label in (('BP', BLUE, -.6, 'blue light (BP), shifted up by 0.6'), (None, INK, 0, 'all light (G)'), ('RP', ORANGE, .6, 'red light (RP), shifted down by 0.6')):
    if name is None: f, e = g, g / V['G_snr']
    else:
        f, e = V[name].copy(), np.hypot(V[name + '_err'], float(P[name]['extra_scatter'])); n = np.nanmedian(f / g); f, e = f / n, e / n
        f[np.abs(f - g) > 3.5 * np.hypot(e, .02 * g)] = np.nan   # foreign light in the window (all are too bright), same limit as in check.py
        n = np.nansum(f * g / e ** 2) / np.sum((g ** 2 / e ** 2)[np.isfinite(f)]); f, e = f / n, e / n
    for q in np.unique(visit):
        k = (visit == q) & np.isfinite(f)
        if k.any(): w = 1 / e[k] ** 2; y, d = (w * f[k]).sum() / w.sum(), w.sum() ** -.5; a.errorbar(t[k].mean(), -2.5 * np.log10(y) + shift, [[2.5 * np.log10(1 + d / y)], [-2.5 * np.log10(1 - d / y)]], fmt='o', ms=5, lw=1.1, color=color, label=label); label = None
a.invert_yaxis(); a.set_ylim(2.08, -1.6); a.set_xlim(2014.45, 2020.15); a.set_ylabel('change from the median (mag)\nfainter downwards'); a.set_title('WD J0923+7326 seen by Gaia: the same curve in blue and red light', loc='left', fontsize=13.5, fontweight='bold'); a.legend(loc='upper left', ncol=3, fontsize=10.5, handletextpad=.3, columnspacing=1.2)

S = list(J['steps']); lam = np.array([np.mean([float(z) for z in k.split('-')]) for k in S]); half = np.array([np.diff([float(z) for z in k.split('-')])[0] / 2 for k in S]); c = lambda m: np.array([float(P[k][m]) for k in S]); o = np.argsort(lam)
dust = np.array([c(m) for m in ('dust_RV2.5', 'dust_RV3.1', 'dust_RV5.5', 'dustG23_RV5.5')])[:, o]; b.axhline(1, color=DIM, lw=1.6, zorder=1); b.fill_between(lam[o], dust.min(0), dust.max(0), color=ORANGE, alpha=.38, lw=0, label='dust like that between the stars (R$_V$ 2.5 to 5.5)')
b.fill_between(lam[o], c('cooler_surface_13710K')[o], c('cooler_surface_16700K')[o], color=AQUA, alpha=.45, lw=0, label='cooler surface (star at 13,710 or 16,700 K)')
b.errorbar(lam, [J['steps'][k][0] for k in S], [J['steps'][k][1] for k in S], xerr=half, fmt='o', ms=7, lw=1.6, color=INK, label='measured, Gaia spectra of 99 passages', zorder=3)
b.text(985, 1.03, 'grey', ha='right', va='bottom', fontsize=11.5); b.set_xlim(352, 990); b.set_ylim(.35, 1.75); b.set_xlabel('wavelength (nm)'); b.set_ylabel('fade at this wavelength / fade in G'); b.set_title('Depth of the fades by wavelength', loc='left', fontsize=13.5, fontweight='bold'); b.legend(loc='upper right', fontsize=11)
fig.tight_layout(h_pad=2); f = io.BytesIO(); fig.savefig(f, dpi=120, format='png'); Image.open(f).convert('RGB').save(sys.argv[1], quality=86, method=6)
