"""Draws the figure from stars.csv.   uv run --with numpy,pandas,matplotlib,pillow python make_figure.py [figure.webp]"""
import sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, '.')
from verify import w, L, per_kms, A
BLUE, ORANGE, INK, SOFT, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e4e4e4'
plt.rcParams.update({'font.size': 12.5, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': '#bbbbbb', 'xtick.color': SOFT, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 13.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
fig, (a, b) = plt.subplots(2, 1, figsize=(10, 9.6), dpi=120, height_ratios=[13, 3.1]); fig.subplots_adjust(left=.225, right=.975, top=.955, bottom=.075, hspace=.42)
q = w.sort_values('accel_tan_snr').reset_index(drop=True); y = np.arange(len(q))
a.axvspan(-2, 2, color='#f1f1f1', lw=0); a.axvline(0, color='#999999', lw=1)
a.scatter(q.s_across, y, s=80, marker='s', color=ORANGE, ec='white', lw=1.2, label='across its motion', zorder=3)
a.scatter(q.s_along, y, s=110, color=BLUE, ec='white', lw=1.2, label='along its motion', zorder=4)
k = 2 * np.hypot(q.pmra, q.pmdec) * q.parallax / A; x = -(q.line_velocity - q.grav_shift) * k / q.e_along
u = k * q.line_velocity_error / q.e_along; a.errorbar(x, y, xerr=u.where(u > .4), fmt='none', ecolor=INK, elinewidth=1.5, capsize=4, zorder=2)
a.scatter(x, y, s=210, marker='D', facecolor='none', ec=INK, lw=1.5, label='expected from the published spectrum\n(four stars have one we could use)', zorder=5)
a.set_yticks(y, q.name.str.replace("van Maanen's Star", 'van Maanen 2')); a.set_ylim(-.7, len(q) - .3); a.set_xlim(-16.5, 6.5); a.grid(axis='x', color=GRID, lw=.8); a.set_axisbelow(True)
a.set_xlabel('Listed acceleration divided by its error (grey: within 2)\nleft of zero: motion slows, star recedes; right: motion speeds up, star approaches'); a.set_title('13 single white dwarfs without a velocity in the archive copy'); a.legend(frameon=False, loc='lower left', fontsize=11.5, labelspacing=.8)
t = 2 * np.hypot(L.pmra, L.pmdec) * L.parallax / A; v = [L.zenodo_accel_tan, t * abs(L.rv_spect), L.accel_tan]
b.barh([0, 1, 2], v, height=.55, color=[SOFT, ORANGE, BLUE]); b.set_yticks([0, 1, 2], ['listed, authors\' newer\ncopy (-1.5 km/s)', 'effect of a velocity\nof -1,486 km/s', 'listed, archive copy\n(-1,486 km/s)'], fontsize=11.5)
for i, z in enumerate(v): b.text(z + .005, i, f'{z:.3f}', va='center')
b.set_xlim(0, .385); b.set_xlabel('Acceleration (mas per year per year)'); b.set_title('Red dwarf L 788-34'); b.grid(axis='x', color=GRID, lw=.8); b.set_axisbelow(True)
o = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'; fig.savefig(o, pil_kwargs={'quality': 84, 'method': 6}); print(o)
