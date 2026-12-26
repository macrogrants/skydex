"""figure.py: draws figure 1 of the note from the tables in the folder data.

Run it in the folder of the package:  python code/figure.py      (needs numpy, pandas, matplotlib)   ->  figure1_plain.png
figure1.png of the record was drawn by the same lines with another font.
"""
import pathlib, numpy as np, pandas as pd
import matplotlib
if __name__ == '__main__': matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent.parent; D = HERE / 'data'
INK, MUTED, BLUE, BROWN = '#1B1F2A', '#5B5F6B', '#1F5FA8', '#C06A00'
BORDER = (73.3, 78.6)      # Jupiters: 0.070 to 0.075 suns, where brown dwarfs end and stars begin (it moves with the metals)


def panel_a(ax, title):
    s = pd.read_csv(D / 'speeds.csv', dtype={'night_ut': str}); s = s[(s.pair == 'ZTFJ1350+2555') & (s.role == 'swing') & (s.used == 1)].copy(); s['v'] = s.speed_slit_out_kms.fillna(s.speed_kms); x = np.linspace(-.02, 1.02, 400)
    ax.plot(x, -52.7 * np.sin(2 * np.pi * x), color=INK, lw=1, zorder=2); ax.plot(x, -60.2 * np.sin(2 * np.pi * x), color=MUTED, lw=.7, ls=(0, (4, 3)), zorder=1)
    for label, night, arm, marker, colour, size in (('Keck LRIS, 15 February 2021', '20210215', 'blue', 'o', BLUE, 4.2), ('Keck ESI, 6 February 2022', '20220206', 'all', 's', BROWN, 4)):
        q = s[(s.night_ut == night) & (s.arm == arm)]; e = np.hypot(q.error_kms, 3 if arm == 'blue' else 0); w = 1 / e ** 2; zero = ((q.v + 52.7 * np.sin(2 * np.pi * q.phase) * np.sinc(2 * q.half_exposure_phase)) * w).sum() / w.sum()      # the night's own zero
        ax.errorbar(q.phase, q.v - zero, e, fmt=marker, color=colour, ms=size, mew=0, elinewidth=.7, label=label, zorder=3)
    ax.set_xlim(-.03, 1.03); ax.set_ylim(-118, 86); ax.set_yticks([-50, 0, 50]); ax.set_xlabel('place on the orbit (0 = companion in front)'); ax.set_ylabel('speed of the white dwarf (km/s)'); ax.legend(loc='lower right', fontsize=7, handletextpad=.3, borderaxespad=.2, frameon=False)
    ax.text(.60, -62, 'dashed: swing that the\nlightest star would cause', fontsize=7, color=MUTED, va='center'); title(ax, 'a', 'Swing of the white dwarf ZTF J1350+2555')


def panel_b(ax, title):
    p = pd.read_csv(D / 'pairs.csv'); p = p[p.outcome.isin(['weighed', 'limit only'])].copy(); p['limit'] = p.outcome == 'limit only'; p = p.sort_values(['limit', 'orbit_min']); o = pd.read_csv(D / 'published_pairs.csv').fillna('')
    o = o[o.name.isin(['SDSS J1205-0242 (WD 1202-024)', 'SDSS J1411+2009', 'WD 1032+011', 'ZTF J1828+2308', 'J0404+1112', 'ZTF J0038+2030'])].drop_duplicates('name'); names, y = [], 0
    ax.axvspan(*BORDER, color='#DDDDDD', lw=0, zorder=0)
    for r in p.itertuples():
        if r.limit: ax.plot([0, r.high_95], [y, y], color=BLUE, lw=.8, ls=(0, (1, 2)), zorder=2); ax.plot(r.high_95, y, '<', mfc='white', mec=BLUE, ms=5, mew=1, zorder=4)
        else: v = float(r.companion_jupiters); ax.errorbar(v, y, xerr=[[v - r.low_68], [r.high_68 - v]], fmt='o', color=BLUE, ms=5, mew=0, elinewidth=1.2, zorder=4)
        names.append('%s, %.1f min' % (r.pair[3:], r.orbit_min)); y -= 1
    ax.axhline(y + .5, color=MUTED, lw=.5)
    for r in o.itertuples(): ax.errorbar(float(r.companion_jupiters), y, xerr=float(r.companion_err) * 1047.57, fmt='o', mfc='white', mec=MUTED, ecolor=MUTED, ms=4.2, mew=.9, elinewidth=.8, zorder=3); names.append('%s, %.1f min' % (r.name.split(' (')[0].replace('SDSS ', '').replace('ZTF ', ''), r.orbit_min)); y -= 1
    ax.set_yticks(-np.arange(len(names))); ax.set_yticklabels(names, fontsize=7); ax.tick_params(axis='y', length=0); ax.set_ylim(y + .3, 1.5); ax.set_xlim(0, 118); ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.set_xlabel('weight of the companion (Jupiters)')
    ax.text(BORDER[0] - 1.5, .85, 'brown dwarfs', fontsize=7, color=MUTED, ha='right', va='center'); ax.text(BORDER[1] + 1.5, .85, 'stars', fontsize=7, color=MUTED, ha='left', va='center')
    ax.text(116, -3, 'weighed\nhere', fontsize=7, color=BLUE, ha='right', va='center'); ax.text(116, -7, 'limits, 95 %', fontsize=7, color=BLUE, ha='right', va='center'); ax.text(116, -13, 'published\nby others', fontsize=7, color=MUTED, ha='right', va='center'); title(ax, 'b', 'Weights of the dark companions', -84)


def panel_c(ax, title):
    t = pd.read_csv(D / 'tests.csv'); r = t.ours_kms / t.published_kms; e = r * np.hypot(t.published_error / t.published_kms, t.our_error / t.ours_kms); ax.axvline(1, color=MUTED, lw=.7)
    names = ['ZTF J2212+5347\n(a small star), LRIS', 'ZTF J2212+5347, ESI', 'SDSS J1411+2009', 'J0404+1112', 'ZTF J1828+2308,\nwhole orbit', 'ZTF J1828+2308,\ntwo short visits', 'ZTF J0218+0711,\ncompanion line']
    for i in range(len(t)): good = t.agrees[i] == 'yes'; ax.errorbar(r[i], len(t) - 1 - i, xerr=e[i], fmt='o' if good else 'X', color=BLUE if good else BROWN, ms=5 if good else 6, mew=0, elinewidth=1)
    ax.set_yticks(range(len(t))); ax.set_yticklabels(names[::-1], fontsize=7); ax.set_ylim(-.7, 6.7); ax.set_xlim(.3, 4.7); ax.set_xlabel('ours / published (1 = the same)'); ax.tick_params(axis='y', length=0); ax.text(4.6, 5.0, 'circles: agree\ncrosses: failed', fontsize=7, color=MUTED, ha='right', va='center'); title(ax, 'c', 'Test: our speed divided by the published one', -75)


def panel_d(ax, title):
    c = pd.read_csv(D / 'count_results.csv').set_index('count'); ax.plot(c.loc['known today', 'pairs_within_100_pc'], 6, 'D', color=MUTED, ms=5.5, mew=0); m = c.loc['population model']; ax.plot([m.low_68, m.high_68], [5, 5], color=MUTED, lw=5, solid_capstyle='butt')
    for n, y, fill in (('published weights alone', 4, 'white'), ('published weights and ours', 3, BLUE)): q = c.loc[n]; v = q.pairs_within_100_pc; ax.errorbar(v, y, xerr=[[v - q.low_68], [q.high_68 - v]], fmt='o', mfc=fill, mec=BLUE, ecolor=BLUE, ms=6, elinewidth=1.3, mew=1)
    for n, y in zip([n for n in c.index if 'way:' in n], (1.6, 1, .4)): q = c.loc[n]; v = q.pairs_within_100_pc; ax.errorbar(v, y, xerr=[[v - q.low_68], [q.high_68 - v]], fmt='o', mfc='white', mec=MUTED, ecolor=MUTED, ms=4, elinewidth=.8, mew=1)
    ax.set_xscale('log'); ax.set_xlim(.8, 100); ax.set_xticks([1, 3, 10, 30, 100]); ax.set_xticklabels(['1', '3', '10', '30', '100']); ax.xaxis.set_minor_locator(plt.NullLocator()); ax.set_ylim(-.2, 6.7); ax.set_yticks([6, 5, 4, 3, 1]); ax.tick_params(axis='y', length=0)
    ax.set_yticklabels(['known today', 'model of 2026', 'counted from\npublished pairs', 'counted with ours\n(separate AI run)', 'our own\nthree counts'], fontsize=7); ax.set_xlabel('number of pairs with orbits of 1 to 12 hours'); title(ax, 'd', 'Close pairs within 100 parsecs of the Sun', -64)


def draw(fig, title):
    box = lambda x0, y0, x1, y1: fig.add_axes([x0, y0, x1 - x0, y1 - y0]); panel_a(box(.075, .575, .465, .945), title); panel_b(box(.690, .575, .985, .945), title); panel_c(box(.175, .085, .465, .43), title); panel_d(box(.665, .085, .985, .43), title); return fig


if __name__ == '__main__':
    plt.rcParams.update({'font.size': 8, 'axes.labelsize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7, 'xtick.major.width': .7, 'ytick.major.width': .7})
    def title(ax, letter, text, dx=0): ax.annotate(letter, (0, 1), xytext=(dx, 6), xycoords='axes fraction', textcoords='offset points', fontsize=9.5, fontweight='bold'); ax.annotate(text, (0, 1), xytext=(dx + 11, 6), xycoords='axes fraction', textcoords='offset points', fontsize=8.5)
    f = draw(plt.figure(figsize=(7.2, 5.9)), title); f.savefig(HERE / 'figure1_plain.png', dpi=300); print('saved figure1_plain.png')
