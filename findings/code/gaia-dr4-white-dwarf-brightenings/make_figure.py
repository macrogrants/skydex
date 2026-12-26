"""Draws the figure from the attached tables. Run: uv run --with numpy,scipy,matplotlib,pillow python make_figure.py"""
import csv, io, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image; import fit_fade as ff
BL, OR, GR, T1, T2 = '#257de0', '#f47230', '#7d7d7d', '#191919', '#5f5f5f'
plt.rcParams.update({'font.size': 10.5, 'axes.edgecolor': '#bbbbbb', 'axes.linewidth': .8, 'xtick.color': T2, 'ytick.color': T2, 'axes.labelcolor': T2, 'text.color': T1, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 11.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
rd = lambda f: list(csv.DictReader(open(f)))
F, A = plt.subplots(2, 2, figsize=(9.4, 8)); F.subplots_adjust(left=.075, right=.985, top=.93, bottom=.07, hspace=.42, wspace=.22)
def interval(k, n, z=1.0):  # Wilson 68 per cent
    p = k/n; c = (p + z*z/2/n)/(1 + z*z/n); h = z*np.sqrt(p*(1 - p)/n + z*z/4/n/n)/(1 + z*z/n); return np.maximum(0, p - c + h), np.maximum(0, c + h - p)
def panel(a, lo, hi, n, k, col, mk, lab, dx):  # fainter: open squares behind, moved to the right; brighter: filled circles in front, to the left
    x = np.sqrt(lo*hi)*dx; e = interval(k, n); op = mk == 's'; a.errorbar(x/1000, 100*k/n, [100*e[0], 100*e[1]], fmt=mk, ms=5.5 if op else 6, color=col, mfc='white' if op else col, mec=col if op else 'white', mew=1.2 if op else .8, elinewidth=1.1, label=lab, zorder=3 if op else 4)
def dress(a, title, top):
    a.set_xscale('log'); a.set_xlim(6, 30); a.set_xticks([6, 8, 10, 12, 15, 20, 30], ['6', '8', '10', '12', '15', '20', '30']); a.minorticks_off(); a.set_ylim(-.02*top, top); a.set_xlabel('Temperature (thousand K)'); a.set_ylabel('Percent of stars'); a.set_title(title, pad=24); a.grid(axis='y', color='#eeeeee', lw=.8); a.set_axisbelow(True); a.axvspan(10, 11.6, color='#f1f1f1', lw=0, zorder=0); a.legend(frameon=False, loc='lower left', bbox_to_anchor=(-.02, .985), ncol=2, handletextpad=.1, columnspacing=1.2, borderpad=0, fontsize=9.6)
# Gaia, first count
S, V = rd('gaia_stars.csv'), rd('gaia_visits.csv'); lo0, hi0, n0 = [np.array([float(s[k]) for s in S]) for k in ('from_K', 'to_K', 'stars')]
E = np.array([6000, 8000, 9500, 10000, 10600, 11200, 11600, 12500, 14000, 16000, 20000, 30000.]); lo, hi = E[:-1], E[1:]; n = np.array([n0[(lo0 >= x) & (hi0 <= z)].sum() for x, z in zip(lo, hi)])  # wider steps than the table
V = [v for v in V if v['passes_colour_rule'] == v['passes_neighbour_rule'] == 'yes' and v['on_bad_dates'] == 'no']
def per(sign): return np.array([len({v['gaia_dr4_id'] for v in V if a < float(v['temperature_K']) <= b and sign*float(v['brightening_g']) > 0}) for a, b in zip(lo, hi)])
a = A[0, 0]; panel(a, lo, hi, n, per(1), BL, 'o', 'a brighter visit', .987); panel(a, lo, hi, n, per(-1), GR, 's', 'a fainter visit', 1.013); dress(a, 'Gaia, first count', 1.2)
# ZTF, second count
T = [t for t in rd('second_count.csv') if t['survey'] == 'ZTF']; lo, hi, n, b, f = [np.array([float(t[k]) for t in T]) for k in ('from_K', 'to_K', 'stars', 'bright', 'faint')]
a = A[0, 1]; panel(a, lo, hi, n, b, BL, 'o', 'a brighter night', .987); panel(a, lo, hi, n, f, GR, 's', 'a fainter night', 1.013); dress(a, 'ZTF, second count', 15)
# one Gaia event
a = A[1, 0]; R = rd('wdj0240_gaia.csv'); t, g, bp, rp = [np.array([float(r[k]) if r[k] else np.nan for r in R]) for k in ('time_bjd_tcb_minus_2455197_5', 'g', 'bp', 'rp')]
p = np.abs(t - 2542.686) < .4; yr = 2010 + t/365.25; y = 100*(10**(-.4*(g - np.nanmedian(g))) - 1)
a.axhline(0, color='#cccccc', lw=.8); a.plot(yr[~p], y[~p], 'o', ms=5, color=BL, mec='white', mew=.6); a.plot(yr[p], y[p], 'o', ms=7.5, color=BL, mec='white', mew=.7)
a.text(yr[p].mean() + .13, 21.7, 'three passes in six hours,\nDecember 2016', ha='left', va='center', color=T1); a.set_xlim(2014.4, 2020.3); a.set_ylim(-12, 33); a.set_ylabel('Brightness change (%)'); a.set_title('One Gaia event: WDJ0240+6636'); a.grid(axis='y', color='#eeeeee', lw=.8); a.set_axisbelow(True)
# the fade of WDJ1918+5839
a = A[1, 1]; d, gg, Y = ff.d, ff.g, ff.Y; n1 = (ff.t >= ff.T1) & (ff.t < ff.T1 + .3) & ff.ok; x1 = ff.t[n1] - ff.T1 + .24; f1 = ff.f[n1]
fit = ff.fits(); shift = fit['power law, start free within the gap'][1][3]; xx = np.linspace(1, 9.3, 200)
for sel, col, mk, lab in (('g', BL, 'o', 'green light'), ('r', OR, 's', 'red light')):
    m = (gg == (sel == 'g')) & (d < 9.5) & (Y > 0); er = 100*ff.err[1 if sel == 'g' else 0]; a.errorbar(d[m] + shift, 100*Y[m], er, fmt=mk, ms=6, color=col, mec='white', mew=.8, elinewidth=1, zorder=3, label=lab); j = f1 == sel; a.plot(x1[j] - .24 + shift, 100*ff.ex[n1][j], mk, ms=5, color=col, mec='white', mew=.6, zorder=3)
P = fit['power law, start free within the gap'][1]; Q = fit['one exponential'][1]; a.plot(xx + shift, 100*P[0]*(xx + P[3])**-P[2], color=T1, lw=1.3, zorder=2); a.plot(xx + shift, 100*Q[0]*np.exp(-(xx - 1)/Q[2]), color=T1, lw=1.2, ls=(0, (4, 3)), zorder=2)
a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(.2, 11); a.set_ylim(.8, 400); a.set_xticks([.3, 1, 3, 10], ['0.3', '1', '3', '10']); a.set_yticks([1, 10, 100], ['1', '10', '100']); a.minorticks_off(); a.set_xlabel('Days since the start (start uncertain by about 0.3)'); a.set_ylabel('Brighter than usual by (%)'); a.set_title('Fade of WDJ1918+5839, October 2019 (ZTF)'); a.legend(frameon=False, loc='upper right', handletextpad=.2)
a.text(1.25, 70, 'power law', color=T1, fontsize=9.8); a.annotate('one exponential', (7.6, 2.05), (3.2, 1.7), color=T1, fontsize=9.8, ha='center', va='center', arrowprops=dict(arrowstyle='-', color=T2, lw=.8)); a.grid(color='#eeeeee', lw=.8); a.set_axisbelow(True)
b = io.BytesIO(); F.savefig(b, dpi=150, facecolor='white'); im = Image.open(b).convert('RGB'); out = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'; im.save(out, quality=84, method=6); print(out, im.size)
