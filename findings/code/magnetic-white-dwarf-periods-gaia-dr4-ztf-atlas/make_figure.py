"""Draws figure.webp from folds.csv and periods.csv (listed stars only)."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)) + '/'; T = pd.read_csv(H + 'periods.csv'); T = T[T.group == 'listed'].sort_values('period_min').reset_index(drop=True); F = pd.read_csv(H + 'folds.csv')
ink, mut, sf = '#0b0b0b', '#52514e', '#fcfcfb'; col = dict(G=mut, g='#2a78d6', r='#eb6834')
fig, axs = plt.subplots(4, 7, figsize=(14.6, 7.2), facecolor=sf); axs = axs.ravel()
for ax, r in zip(axs, T.itertuples()):
    lim = 0
    for b in 'Ggr':
        q = F[(F.star == r.star) & (F.band == b)]
        if len(q) == 0: continue
        x, m, e = q.phase.to_numpy(), q.mag_minus_mean.to_numpy() * 100, q.error.to_numpy() * 100; ax.errorbar(np.r_[x, x + 1], np.r_[m, m], np.r_[e, e], fmt='o-', ms=3.4, lw=1, color=col[b], mec=sf, mew=.4, elinewidth=.8, zorder=3 if b == 'G' else 2); lim = max(lim, (abs(m) + e).max())
    lim = max(1.5, np.ceil(lim * 1.15 * 2) / 2); ax.set_ylim(lim, -lim); ax.set_xlim(0, 2); ax.set_facecolor(sf); ax.set_xticks([0, 1, 2]); ax.set_xticklabels([]); ax.set_yticks([-lim, 0, lim]); ax.set_yticklabels([f'+{lim:g}', '0', f'−{lim:g}'], fontsize=7, color=mut)
    P = r.period_min; ax.set_title(f'{r.star}   {P:.2f} min' if P < 1000 else f'{r.star}   {P / 60:.2f} h', fontsize=8.6, color=ink, loc='left', pad=3); ax.axhline(0, color='#e5e4e0', lw=.6, zorder=0); ax.tick_params(length=2, colors=mut)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#c9c8c3')
for ax in axs[len(T):]: ax.axis('off')
axs[-1].legend([plt.Line2D([], [], marker='o', color=col[b], ms=5, lw=1.2) for b in 'Ggr'], ['Gaia G, 2014-2020', 'ZTF g, 2018-2025', 'ZTF r, 2018-2025'], loc='center', frameon=False, fontsize=9.5, labelcolor=ink)
fig.text(.008, .987, "Brightness through each star's own cycle (two cycles shown; hundredths of a magnitude, brighter is up; one starting point per star for all three curves)", fontsize=10, color=ink, va='top'); plt.tight_layout(rect=(0, 0, 1, .968), h_pad=.8, w_pad=.6); plt.savefig(H + 'figure.png', dpi=130, facecolor=sf)
Image.open(H + 'figure.png').convert('RGB').save(H + 'figure.webp', 'WEBP', quality=62, method=6); os.remove(H + 'figure.png'); print(len(T), 'stars drawn')
