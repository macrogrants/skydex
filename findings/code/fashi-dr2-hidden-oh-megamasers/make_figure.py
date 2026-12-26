"""Draws the figure.  python make_figure.py <folder with one cut-out per source> <output.webp>
Cut-outs: https://www.legacysurvey.org/viewer/jpeg-cutout?ra=<host_ra>&dec=<host_dec>&layer=ls-dr9&pixscale=0.262&size=160, saved as J140528.jpg and so on."""
import sys
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
INK, INK2, GRID, BLUE, ORANGE = '#191919', '#666666', '#e4e4e4', '#257de0', '#f47230'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2})
c = pd.read_csv('candidates.csv'); g = pd.read_csv('gas_test.csv'); g['v'] = pd.to_numeric(g.gas_per_light.replace('none', np.inf))
fig = plt.figure(figsize=(14, 8.2), facecolor='white')
fig.text(.012, .955, 'The galaxy matched to each line', fontsize=14, weight='bold')
fig.text(.012, .922, 'Name and measured redshift. Each picture is 42 arcsec wide; the galaxy is at the centre.', color=INK2)
for i, r in enumerate(c.itertuples()):
    a = fig.add_axes([.012+.178*(i % 3), .625-.297*(i//3), .172, .285]); a.imshow(Image.open(f'{sys.argv[1]}/{r.name[:7]}.jpg').convert('RGB')); a.axis('off')
    a.text(4, 12, f'{r.name[:7]}  z {r.host_z:.3f}'+(' (unsure)' if r.name[:7] == 'J021201' else ''), color='white', fontsize=11, weight='bold', bbox=dict(fc='black', ec='none', alpha=.55, pad=2))
    if r.name[:7] == 'J131353': a.annotate('blue galaxy,\nno redshift', (78, 64), (58, 50), color='white', fontsize=9.5, ha='right', va='center', arrowprops=dict(arrowstyle='-', color='white', lw=1))
fig.text(.012, .008, 'Pictures: Legacy Surveys / D. Lang (Perimeter Institute)', color=INK2, fontsize=9)
b = fig.add_axes([.655, .115, .325, .69]); fig.text(.572, .955, 'Gas needed if the lines were hydrogen', fontsize=14, weight='bold')
fig.text(.572, .895, 'Hydrogen mass per red light, in solar units, for the brightest galaxy\nwithin 90 arcsec whose photometric redshift allows it', color=INK2)
top = 1000; rng = np.random.default_rng(1); y = {'ordinary A': 0, 'candidate': 1}
for s, col in (('ordinary A', BLUE), ('candidate', ORANGE)):
    q = g[g.set == s].sort_values('v'); v = q.v.clip(upper=top).values
    if s == 'candidate': yy = y[s]+np.linspace(-.27, .27, len(q))
    else: yy = y[s]+rng.uniform(-.27, .27, len(q))
    b.scatter(v, yy, s=75, color=col, edgecolor='white', lw=1.6, zorder=3)
    if s == 'candidate':
        for n, x, h in zip(q.name, v, yy): b.annotate(n[:7], (x, h), (-8, 0) if x > 100 else (8, 0), textcoords='offset points', ha='right' if x > 100 else 'left', va='center', fontsize=10)
b.axvline(9.5, color=INK2, lw=1.5, ls=(0, (6, 4)), zorder=1); b.text(9.5, 1.52, 'limit used: 9.5 (set afterwards)', ha='center', va='bottom', color=INK2, fontsize=10)
b.set_xscale('log'); b.set_xlim(.03, 1900); b.set_ylim(-.45, 1.5); b.set_xticks([.1, 1, 10, 100, top]); b.set_xticklabels(['0.1', '1', '10', '100', 'no such\ngalaxy']); b.minorticks_off()
b.set_yticks([0, 1]); b.set_yticklabels(['60 ordinary\nFASHI lines', 'the eight\nlines'], color=INK, fontsize=11); b.tick_params(length=0); b.grid(axis='x', color=GRID, lw=1); b.set_axisbelow(True)
for s in b.spines.values(): s.set_visible(False)
fig.savefig(sys.argv[2].replace('.webp', '.png'), dpi=100)
Image.open(sys.argv[2].replace('.webp', '.png')).convert('RGB').save(sys.argv[2], quality=84, method=6)
