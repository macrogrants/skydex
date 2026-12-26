"""Draws figure.webp from folds.csv and periods.csv (listed stars only), and from longer_cycles_epochs.csv (last row)."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)) + '/'; T = pd.read_csv(H + 'periods.csv'); T = T[T.group == 'listed'].sort_values('period_min').reset_index(drop=True); F = pd.read_csv(H + 'folds.csv'); L = pd.read_csv(H + 'longer_cycles_epochs.csv', dtype={'set': str}, keep_default_na=False)
ink, mut, sf = '#0b0b0b', '#52514e', '#fcfcfb'; col = dict(G=mut, g='#2a78d6', r='#eb6834')
fig = plt.figure(figsize=(14.6, 9.4), facecolor=sf); gs = fig.add_gridspec(5, 28); axs = [fig.add_subplot(gs[i // 7, 4 * (i % 7):4 * (i % 7) + 4]) for i in range(28)]; low = [fig.add_subplot(gs[4, 7 * i:7 * i + 7]) for i in range(4)]
def dress(ax, lim, name, ticks):
    ax.set_ylim(lim, -lim); ax.set_xlim(0, ticks[-1]); ax.set_facecolor(sf); ax.set_xticks(ticks); ax.set_xticklabels([]); ax.set_yticks([-lim, 0, lim]); ax.set_yticklabels([f'+{lim:g}', '0', f'−{lim:g}'], fontsize=7, color=mut)
    ax.set_title(name, fontsize=8.6, color=ink, loc='left', pad=3); ax.axhline(0, color='#e5e4e0', lw=.6, zorder=0); ax.tick_params(length=2, colors=mut)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#c9c8c3')
def draw(ax, x, m, e, b): ax.errorbar(x, m, e, fmt='o-', ms=3.4, lw=1, color=col[b], mec=sf, mew=.4, elinewidth=.8, zorder=3 if b == 'G' else 2)
for ax, r in zip(axs, T.itertuples()):
    lim = 0
    for b in 'Ggr':
        q = F[(F.star == r.star) & (F.band == b)]
        if len(q) == 0: continue
        x, m, e = q.phase.to_numpy(), q.mag_minus_mean.to_numpy() * 100, q.error.to_numpy() * 100; draw(ax, np.r_[x, x + 1], np.r_[m, m], np.r_[e, e], b); lim = max(lim, (abs(m) + e).max())
    P = r.period_min; dress(ax, max(1.5, np.ceil(lim * 1.15 * 2) / 2), f'{r.star}   {P:.2f} min' if P < 1000 else f'{r.star}   {P / 60:.2f} h', [0, 1, 2])
for ax in axs[len(T):]: ax.axis('off')
axs[-1].legend([plt.Line2D([], [], marker='o', color=col[b], ms=5, lw=1.2) for b in 'Ggr'], ['Gaia G, 2014-2020', 'ZTF g, 2018-2025', 'ZTF r, 2018-2025'], loc='center', frameon=False, fontsize=9.5, labelcolor=ink)
for ax, (star, P, n) in zip(low, (('J0006+0755', 399.4665, 3), ('J2314-0642', 727.12, 3), ('J1446+2826', 87.7896, 2), ('J1133+7906', 4186.38, 2))):   # full cycles, 6 averages per wave
    d = L[L.star == star]; lim = 0; N = 6 * n
    for b in 'Ggr':
        q = d[d.band == b]; m = q.mag - q.groupby('set').mag.transform('mean'); k = (abs(m) < 5 * 1.4826 * np.median(abs(m))).to_numpy(); m = m.to_numpy()[k] * 100; i = np.floor((q.mjd_tdb.to_numpy()[k] - 58600) * 1440 / P % 1 * N).astype(int)
        c = np.bincount(i, minlength=N); y = np.bincount(i, m, N) / np.maximum(c, 1); e = m.std() / np.sqrt(np.maximum(c, 1)); g = c > 1; draw(ax, ((np.arange(N) + .5) / N * n)[g], y[g], e[g], b); lim = max(lim, (abs(y) + e)[g].max())
    dress(ax, np.ceil(lim * 1.1 * 2) / 2, f'{star}   full cycle {P:.2f} min' if P < 1000 else f'{star}   full cycle {P / 60:.2f} h', list(range(n + 1)))
    for v in range(1, n): ax.axvline(v, color='#dddcd7', lw=.8, zorder=0)
plt.tight_layout(rect=(0, 0, 1, .972), h_pad=.8, w_pad=.6); y = low[0].get_position().y0
for ax in low: p = ax.get_position(); ax.set_position([p.x0, p.y0, p.width, p.height * .93])
fig.text(.008, .99, "Brightness through each star's listed period (two periods shown; hundredths of a magnitude, brighter is up; one starting point per star for all three curves). Last row: four stars over one full cycle", fontsize=9.6, color=ink, va='top'); plt.savefig(H + 'figure.png', dpi=130, facecolor=sf)
Image.open(H + 'figure.png').convert('RGB').save(H + 'figure.webp', 'WEBP', quality=46, method=6); print(len(T), 'stars drawn, 4 of them again over the full cycle'); os.remove(H + 'figure.png')
