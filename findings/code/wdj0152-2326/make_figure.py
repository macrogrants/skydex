"""Light curve figure from epochs.csv. usage: make_figure.py STAR_FOLDER "TITLE" [--skip=SURVEY:BAND ...] [--vline=YEAR:TEXT ...]   (writes fade.png and fade.webp there)
Colour = band (Gaia G grey, g blue, r orange); marker shape = survey. Fainter is lower. Ticks along the bottom: Gaia looked and recorded nothing."""
import sys, os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = sys.argv[1].rstrip('/') + '/'; title = sys.argv[2]; E = pd.read_csv(D + 'epochs.csv')
for sk in [x.split('=')[1] for x in sys.argv[3:] if x.startswith('--skip=')]:   # e.g. --skip=ZTF:g leaves that survey and band out
    E = E[~((E.survey == sk.split(':')[0]) & (E.band == sk.split(':')[1]))]
ink, mut, sf = '#0b0b0b', '#52514e', '#fcfcfb'; col = dict(G=mut, g='#2a78d6', r='#eb6834', o='#8a5a00', c='#1b7f79')
fig, ax = plt.subplots(figsize=(10.4, 4.9), facecolor=sf); ax.set_facecolor(sf)
m = E[E.mag.notna() & E.band.isin(['G', 'g', 'r', 'o', 'c'])]; lo, hi = m.mag.min() - 0.35, m.mag.max() + 0.75
q = E[(E.survey == 'Gaia') & (E.kind == 'measured')]; ax.errorbar(q.year, q.mag, q.err, fmt='o', ms=4.6, color=mut, mec=sf, mew=0.6, lw=0.9, label='Gaia G', zorder=4)
q = E[(E.survey == 'Gaia') & (E.kind != 'measured')]; ax.plot(q.year, np.full(len(q), hi - 0.12), '|', ms=9, color=mut, mew=1.3, label='Gaia visit, star not recorded', zorder=3)
for b, mk, nm in (('g', 's', 'DECam g'), ('r', 'D', 'DECam r')):
    q = E[(E.survey == 'DECam') & (E.band == b)]
    if len(q): ax.errorbar(q.year, q.mag, q.err, fmt=mk, ms=6.2, color=col[b], mec=sf, mew=0.8, lw=1.1, label=nm, zorder=5)
for b, nm in (('g', 'Pan-STARRS g'), ('r', 'Pan-STARRS r')):
    q = E[(E.survey == 'Pan-STARRS') & (E.band == b)]
    if len(q): ax.errorbar(q.year, q.mag, q.err, fmt='h', ms=6.4, color=col[b], mec=sf, mew=0.8, lw=1.0, alpha=0.9, label=nm, zorder=4)
for b, nm in (('g', 'SkyMapper g, run mean (this work)'), ('r', 'SkyMapper r, run mean (this work)')):
    q = E[(E.survey == 'SkyMapper') & (E.band == b)]
    if len(q): ax.errorbar(q.year, q.mag, q.err, fmt='P', ms=7.2, color=col[b], mec=sf, mew=0.8, lw=1.1, label=nm, zorder=5)
for b in ('g', 'r'):
    q = E[(E.survey == 'ZTF') & (E.band == b) & (E.kind == 'season mean')]
    if len(q): ax.errorbar(q.year, q.mag, q.err, fmt='o', ms=7.5, mfc=sf, mec=col[b], mew=1.6, ecolor=col[b], lw=1.2, label=f'ZTF {b}, season mean (this work)', zorder=6)
    q = E[(E.survey == 'ZTF') & (E.band == b) & (E.kind == 'season mean, fainter than')]
    if len(q): ax.plot(q.year, q.mag, 'v', ms=7.5, mfc=sf, mec=col[b], mew=1.6, label=f'ZTF {b}, fainter than this (2 sigma)', zorder=6)
    q = E[(E.survey == 'ZTF') & (E.band == b) & (E.kind == 'reference image')]
    if len(q): ax.errorbar(q.year, q.mag, q.err, fmt='*', ms=12, mfc=col[b], mec=sf, mew=0.8, ecolor=col[b], lw=1.2, label=f'ZTF {b}, reference image', zorder=7)
for b, nm in (('o', 'ATLAS orange, season mean'), ('c', 'ATLAS cyan, season mean')):
    q = E[(E.survey == 'ATLAS') & (E.band == b) & E.mag.notna() & E.kind.eq('season mean')]
    if len(q): ax.errorbar(q.year, q.mag, q.err, fmt='^', ms=6.5, mfc=sf, mec=col[b], mew=1.4, ecolor=col[b], lw=1.1, label=nm, zorder=5)
    q = E[(E.survey == 'ATLAS') & (E.band == b) & E.kind.ne('season mean')]
    if len(q): ax.plot(q.year, q.mag, 'v', ms=5.5, mfc=col[b], mec=sf, mew=0.6, label=nm.replace('season mean', 'fainter than this (2 sigma)'), zorder=4)
ax.set_ylim(hi, lo); x0 = np.floor(E.year.min() - 0.3); ax.set_xlim(x0, 2027.2); ax.set_ylabel("magnitude in each survey's own band (fainter is lower)", color=mut, fontsize=9); ax.set_xticks(range(int(x0) + 1, 2028))
ax.grid(axis='y', color='#e5e4e0', lw=0.6); [ax.spines[z].set_visible(False) for z in ('top', 'right')]; [ax.spines[z].set_color('#c9c8c3') for z in ('left', 'bottom')]; ax.tick_params(colors=mut, labelsize=8)
ax.legend(frameon=False, fontsize=7.6, loc='upper center', bbox_to_anchor=(0.5, -0.09), ncol=4, labelcolor=ink, handletextpad=0.4, columnspacing=1.3)
for vl in [x.split('=', 1)[1] for x in sys.argv[3:] if x.startswith('--vline=')]:   # --vline=YEAR:TEXT marks a date found outside this table
    xv, txt = vl.split(':', 1); ax.axvline(float(xv), color=mut, lw=0.9, ls=(0, (3, 3)), zorder=2); ax.text(float(xv) + 0.08, lo + 0.06, txt, fontsize=7.6, color=mut, va='top', ha='left')
ax.set_title(title, fontsize=10.5, color=ink, loc='left', pad=8)
fig.savefig(D + 'fade.png', dpi=140, facecolor=sf, bbox_inches='tight')
from PIL import Image
im = Image.open(D + 'fade.png').convert('RGB')
for qv in (85, 75, 65, 55, 45):
    im.save(D + 'fade.webp', 'WEBP', quality=qv, method=6)
    if os.path.getsize(D + 'fade.webp') <= 150_000: break
print('saved', D + 'fade.png', os.path.getsize(D + 'fade.webp'), 'bytes webp')
