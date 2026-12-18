#!/usr/bin/env python
"""Figure: the stacked Gaia red-prism spectrum of WDJ0830-2453 against a line-free white dwarf of the same colour and two known
cataclysmic variables.   uv run -q --with pandas --with numpy --with matplotlib python -I runs/vanish2/xp/xp_fig.py"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = './'; T = pd.read_csv(R + 'wdj0830_vs_template.csv'); S = pd.read_csv(R + 'stacks.csv'); B = pd.read_csv(R + 'xp_bump.csv')
sf, ink, mut = '#fbfaf7', '#22201c', '#6f6b64'; k = (T['sample'] >= 8) & (T['sample'] <= 48)
fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 4.2), facecolor=sf, gridspec_kw=dict(width_ratios=[2.1, 1])); [x.set_facecolor(sf) for x in (a, b)]
a.axvspan(14.5, 17.5, color='#efe6cf', zorder=0); a.text(16, 1.93, 'H-alpha', ha='center', va='top', fontsize=8.5, color=mut)
a.fill_between(T['sample'][k], (T.line_free_template - T.template_spread)[k], (T.line_free_template + T.template_spread)[k], color='#c9c8c3', lw=0, zorder=1)
a.plot(T['sample'][k], T.line_free_template[k], color=mut, lw=1.4, label='ten bright white dwarfs of the same colour (mean and spread)', zorder=2)
for nm, c in (('WZ Sge', '#2f6f9f'), ('GW Lib', '#3d8b6e')):
    m = S[nm] / S[nm][20:36].mean(); a.plot(S['sample'][8:49], m[8:49], color=c, lw=1.1, ls=(0, (4, 2)), label=nm + ' (known cataclysmic variable)', zorder=3)
a.errorbar(T['sample'][k], T.target[k], T.target_err[k], fmt='o', ms=4.6, color='#b5442f', mec=sf, mew=0.6, lw=0.9, label='WDJ0830-2453, median of 52 visits', zorder=5)
a.set_xlim(8, 48); a.set_ylim(-0.1, 2.0); a.set_xlabel('sample along the red spectrum (wavelength increases to the right)', fontsize=8.5, color=mut); a.set_ylabel('flux, continuum (samples 20 to 35) = 1', fontsize=8.5, color=mut)
a.legend(frameon=False, fontsize=7.6, loc='upper right', labelcolor=ink)
f = B[B.kind == 'faint'].S.dropna(); b.hist(f, bins=np.arange(0.2, 1.5, 0.05), color='#c9c8c3'); b.set_ylim(0, 10.5); b.set_title('40 white dwarfs of the same\nbrightness and colour (grey)', fontsize=8.5, color=ink, loc='left'); t = B[B.name == 'WDJ0830-2453'].iloc[0]
b.axvline(t.S, color='#b5442f', lw=1.6); b.axvspan(t.S - t.S_err, t.S + t.S_err, color='#b5442f', alpha=0.15, lw=0); b.text(t.S - 0.14, 9.9, 'WDJ0830-2453', color='#b5442f', fontsize=8, ha='right', va='top')
bm = B[B.kind == 'bright'].S.median(); b.axvline(bm, color=mut, lw=1.1, ls=(0, (3, 3))); b.text(bm - 0.03, 9.9, 'ten bright\nstars', color=mut, fontsize=8, ha='right', va='top')
b.set_xlabel('flux at H-alpha over continuum', fontsize=8.5, color=mut); b.set_ylabel('stars', fontsize=8.5, color=mut)
for x in (a, b): x.grid(axis='y', color='#e5e4e0', lw=0.6); [x.spines[z].set_visible(False) for z in ('top', 'right')]; [x.spines[z].set_color('#c9c8c3') for z in ('left', 'bottom')]; x.tick_params(colors=mut, labelsize=8)
fig.suptitle("WDJ0830-2453: Gaia's stacked red spectrum has an excess at H-alpha that none of 40 comparison white dwarfs shows", fontsize=10.5, color=ink, x=0.01, ha='left')
fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(R + 'wdj0830_halpha.png', dpi=140, facecolor=sf)
