"""Draws the figure from fluxes.csv, noise.csv and pictures.csv.   usage: python make_figure.py [figure.webp]   (needs numpy, matplotlib, pillow)"""
import sys, contextlib, io, os, numpy as np, csv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()): from check_numbers import one, ERR, SEVEN, D
INK, SUB, BLUE, ORANGE = '#0b0b0b', '#52514e', '#257de0', '#f47230'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK, 'xtick.color': SUB, 'ytick.color': INK})
fig = plt.figure(figsize=(10, 5.6), facecolor='white')

p = np.array([[float(v) for v in r] for r in list(csv.reader(open(D + 'pictures.csv')))[1:]]); h = 36.5 * .04
for k, (y0, t) in enumerate(((.52, 'Measured: mean of eight galaxies'), (.06, 'Same, published light added'))):
    ax = fig.add_axes([.02, y0, .21, .375]); ax.imshow(p[:, 2 + k].reshape(73, 73), origin='lower', extent=[-h, h, -h, h], cmap='gray', vmin=-4, vmax=10, interpolation='nearest')
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.2, 1.2); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    ax.add_patch(plt.Circle((0, 0), .3, fill=False, ec=ORANGE, lw=1.6)); ax.set_title(t, fontsize=9.5, loc='left', color=INK, pad=5)
    if k == 0: ax.plot([-1.05, -.05], [-1.05, -1.05], color='white', lw=2); ax.text(-.55, -.98, '1 arcsec', color='white', ha='center', va='bottom', fontsize=9)

ax = fig.add_axes([.485, .12, .495, .70])
rows = [('2026 images, F336W\n8 galaxies, r = 0.3 arcsec', '2026_F336W', '0.30', None), ('2026 images, F336W\n8 galaxies, r = 0.15 arcsec', '2026_F336W', '0.15', None),
        ('2012 images, F336W\n9 galaxies, r = 0.3 arcsec', '2012_F336W', '0.30', None), ('2012 images, F275W\n9 galaxies, r = 0.3 arcsec', '2012_F275W', '0.30', None),
        ('2012 images, F225W, 7 galaxies\nagainst AstroSat, r = 0.3 arcsec', '2012_F225W', '0.30', SEVEN)]
MK = (('first', 'o', 'first'), ('second', 's', 'second'), ('blind', '^', 'blind'))
for i, (t, img, r, nm) in enumerate(rows):
    y = len(rows) - 1 - i; e = ERR[img]
    ax.plot([1 - e, 1 + e], [y, y], color=ORANGE, lw=2, solid_capstyle='round'); ax.plot(1, y, 'D', ms=9, color=ORANGE, mec='white', mew=1.5)
    for j, (red, m, _) in enumerate(MK):
        v, s, n = one(red, img, r, nm); yy = y + .22 - .22 * j; ax.plot([v - s, v + s], [yy, yy], color=BLUE, lw=2, solid_capstyle='round'); ax.plot(v, yy, m, ms=9, color=BLUE, mec='white', mew=1)
ax.axvline(0, color='#c3c2b7', lw=1, zorder=0)
for y in np.arange(.5, 4): ax.axhline(y, color='#eeede8', lw=1, zorder=0)
ax.set_yticks(range(5)); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=9.5); ax.set_xlim(-.55, 1.3); ax.set_ylim(-.5, 4.5)
ax.set_xticks([0, .5, 1]); ax.set_xticklabels(['0\n(no light)', '0.5', '1\n(published light)']); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]; ax.spines['bottom'].set_color('#c3c2b7'); ax.tick_params(length=0)
H = [ax.plot([], [], m + '-', color=BLUE, ms=8, mec='white', label=l)[0] for _, m, l in (('', 'o', 'measured, first reduction'), ('', 's', 'second'), ('', '^', 'blind'))] + [ax.plot([], [], 'D-', color=ORANGE, ms=8, mec='white', label='published')[0]]
ax.legend(handles=H, loc='lower right', bbox_to_anchor=(1.02, 1.0), ncol=4, frameon=False, fontsize=9.5, labelcolor=INK, columnspacing=1.3, handletextpad=.5)
fig.text(.02, .955, 'The 336 nm light reported from redshift-6 galaxies is not seen in deeper Hubble images of eight of the ten', fontsize=11.5, weight='bold', color=INK)
out = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'; fig.savefig(out, dpi=130, **({'pil_kwargs': {'quality': 88}} if out.endswith('webp') else {}))
