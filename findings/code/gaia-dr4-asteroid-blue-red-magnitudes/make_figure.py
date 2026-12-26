"""Draws the figure from drift_loss.csv, row_offsets.csv, star_rows.csv and scatter.csv. usage: python make_figure.py [figure.webp]"""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

BLUE, ORANGE, INK, SOFT, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e4e4e4'
plt.rcParams.update({'font.size': 12.5, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': '#bbbbbb', 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 13.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
fig = plt.figure(figsize=(11, 9.6), dpi=120)
g = fig.add_gridspec(2, 2, height_ratios=[1.12, 1], hspace=.42, wspace=.27, left=.075, right=.985, top=.945, bottom=.075)

t = pd.read_csv('drift_loss.csv'); t = t[t['sample'] == 'G 8-17']; x = (t.drift_from + t.drift_to) / 2
ax0 = None
for i, (k, c, nm) in enumerate((('bp', BLUE, 'Blue band (BP)'), ('rp', ORANGE, 'Red band (RP)'))):
    ax = fig.add_subplot(g[0, i], sharey=ax0); ax0 = ax0 or ax
    ax.axvspan(-25, -10, color='#f1f1f1', lw=0); ax.axvspan(10, 25, color='#f1f1f1', lw=0); ax.axhline(0, color='#999999', lw=1)
    for f, st, fc, lab in ((0, '-', c, 'preceding telescope'), (1, '--', 'white', 'following telescope')):
        q = t.telescope == f
        ax.errorbar(x[q], t[k + '_loss'][q] / 1000, t[k + '_err'][q] / 1000, color=c, ls=st, lw=2, marker='o', ms=7, mfc=fc, mec=c, mew=1.8, elinewidth=1.5, label=lab)
        for j in t.index[q & (t[k + '_missing'] > .1)]:                # many magnitudes are missing: where the median would lie if every missing one were fainter
            u = x[j] + (.45 if f else -.45); ax.annotate('', (u, t[k + '_loss_if_missing_are_fainter'][j] / 1000 + .02), (u, t[k + '_loss'][j] / 1000), arrowprops=dict(arrowstyle='-|>', color=c, lw=1.4, shrinkA=4, shrinkB=0), zorder=1)
    ax.set_title(nm + ': light lost by drift'); ax.set_xlabel('Drift across the scan (mas/s)'); ax.set_xlim(-25, 25); ax.set_ylim(3.05, -.12); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True)
    ax.legend(loc='lower left', bbox_to_anchor=(.2, .08), frameon=False, handlelength=2.6)
    ax.text(-24.2, 2.92, 'shaded: drift above 10 mas/s', color=SOFT, fontsize=11, va='center')
    if i == 0: ax.set_ylabel('Too faint relative to G (mag)')

ax = fig.add_subplot(g[1, 0]); r = pd.read_csv('row_offsets.csv'); s = pd.read_csv('star_rows.csv'); ax.axhline(0, color='#999999', lw=1)
for j, z in s.iterrows(): y = z[[f'row{n}' for n in range(1, 8)]].values.astype(float); ax.plot(range(1, 8), y - y.mean(), color='#a8a8a8', lw=1.4, label='stars, BP and RP' if j == 0 else None)
ax.plot(r.ccd_row, r.bp_offset, color=BLUE, lw=2, marker='o', ms=8, label='asteroids, BP'); ax.plot(r.ccd_row, r.rp_offset, color=ORANGE, lw=2, marker='s', ms=7.5, label='asteroids, RP')
ax.set_title('Offset by detector row (slow asteroids)'); ax.set_xlabel('CCD row'); ax.set_ylabel('Offset (0.001 mag), fainter downwards'); ax.set_ylim(68, -68); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True); ax.legend(frameon=False, loc='upper right')

ax = fig.add_subplot(g[1, 1]); s = pd.read_csv('scatter.csv'); B = list(dict.fromkeys(s.brightness)); ST = [('as published', '#b9d4f5', 'o'), ('ESA flag 0', '#7db0ec', 's'), ('drift below 5', '#257de0', 'D'), ('drift below 5, row numbers', '#0f3d78', '^')]
for i, b in enumerate(B):
    q = s[s.brightness == b].set_index('transits used')['BP-G']; ax.plot([q.min(), q.max()], [i, i], color='#dddddd', lw=2, zorder=1)
    for lab, c, m in ST: ax.scatter(q[lab], i, s=95, color=c, marker=m, edgecolor='white', lw=1.2, zorder=3, label=lab if i == 0 else None)
    ax.text(q['as published'] + 7, i, f"{q['as published']}", va='center', color=INK, fontsize=11.5); ax.text(q['drift below 5, row numbers'] - 7, i, f"{q['drift below 5, row numbers']}", va='center', ha='right', color=INK, fontsize=11.5)
ax.set_yticks(range(len(B)), B); ax.set_ylim(len(B) - .4, -1.75); ax.set_xlim(-12, 235); ax.set_xlabel('Scatter of BP-G inside one asteroid (0.001 mag)'); ax.set_title('What cleaning brings'); ax.grid(axis='x', color=GRID, lw=.8); ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=2, loc='upper left', bbox_to_anchor=(-.02, 1.0), columnspacing=1, handletextpad=.3, fontsize=11.5)
o = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'
fig.savefig(o, pil_kwargs={'quality': 84, 'method': 6}); print(o)
