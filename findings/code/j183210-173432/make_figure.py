"""make_figure.py: draws figure.webp from series.csv and prediction.csv (written by fit_period.py). Run: uv run --with numpy,pandas,matplotlib,pillow python make_figure.py [output.webp]"""
import io, os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image

T0, P, HALF, INGRESS = 2458382.27, 1517.71, 26.35, 18.4      # the quoted fit of fit_period.py
BLUE, ORANGE, GREY, INK, MUTED, GRID, AXIS = '#2a78d6', '#eb6834', '#a3a29c', '#191919', '#5f5e5a', '#ececea', '#c9c8c3'
D = pd.read_csv('series.csv'); year = lambda jd: 2000 + (jd - 2451544.5) / 365.25
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9.5, 'axes.edgecolor': AXIS, 'text.color': INK})
fig = plt.figure(figsize=(10, 11.4), dpi=120, facecolor='white')
gs = fig.add_gridspec(4, 2, height_ratios=[1.25, 1.05, 1.05, 1.05], hspace=.55, wspace=.16, left=.075, right=.985, top=.957, bottom=.04)


def dress(ax, title):
    ax.set_title(title, loc='left', fontsize=10.5, fontweight='bold', color=INK, pad=6); ax.grid(axis='y', color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, length=3); ax.set_ylabel('Magnitudes fainter', color=MUTED)


def dots(ax, x, y, c, s=20, z=3): ax.scatter(x, y, s=s, color=c, edgecolors='white', linewidths=.5, zorder=z)


pick = lambda s, b: D[(D.survey == s) & (D.band == b)]
ax = fig.add_subplot(gs[0, :])
for s, b, c in (('ASAS-3', 'V', BLUE), ('ASAS-SN', 'V', BLUE), ('ASAS-SN', 'g', BLUE), ('ZTF', 'g', ORANGE), ('SkyMapper', 'g', ORANGE)):
    d = pick(s, b); assert d.mag.between(-.40, .68).all(); dots(ax, year(d.jd), d.mag, c, 9 if s != 'SkyMapper' else 24, 4 if s == 'SkyMapper' else 3)
for n in range(-4, 3):
    m = year(T0 + n * P); ax.axvline(m, color=MUTED, lw=1.2, ls=(0, (5, 4)), zorder=1)
    ax.annotate(['Feb 2002', 'Apr 2006', 'May 2010', 'Jul 2014', 'Sep 2018', 'Nov 2022', 'Jan 2027'][n + 4], (m, -.42), xytext=(0, 2), textcoords='offset points', ha='center', va='bottom', color=INK if n in (-3, -1, 0) else MUTED, fontsize=9, annotation_clip=False)
ax.set(xlim=(2000.8, 2027.7), ylim=(.68, -.42), yticks=[-.4, -.2, 0, .2, .4, .6], xticks=range(2002, 2028, 2)); dress(ax, ''); ax.set_title('All nights, and the eclipse dates of a 1,517.7-day period (dashed)', loc='left', fontsize=10.5, fontweight='bold', pad=21)
ax.annotate('ASAS-3', (2003.6, .33), color=MUTED, ha='center'); ax.annotate('SkyMapper', (2014.25, .57), color=MUTED, ha='right', va='center'); ax.annotate('ASAS-SN and ZTF', (2020.75, .33), color=MUTED, ha='center')
ax.annotate('images with\nwarning flags', (2022.6, -.27), color=MUTED, ha='right', va='center'); ax.annotate('one image', (2023.95, .63), color=MUTED, va='center')

x = np.linspace(-75, 75, 601); model = np.clip((HALF - np.abs(x)) / INGRESS, 0, 1)
for k, (n, title) in enumerate(((-3, 'April 2006'), (-1, 'July 2014'), (0, 'September 2018: the published eclipse'), (1, 'October 2022: a hint'))):
    ax = fig.add_subplot(gs[1 + k // 2, k % 2]); dx = lambda d: d.jd - T0 - n * P; near = lambda d: d[dx(d).abs() < 75]
    if n == -3:
        d = near(pick('ASAS-3', 'V')); dots(ax, dx(d), d.comparison, GREY, 26, 2); dots(ax, dx(d), d.mag, BLUE, 34); ax.plot(x, .306 * model, color=BLUE, lw=1.6, alpha=.55, zorder=1)
        ax.annotate('blended with its\nneighbour (ASAS-3)', (-24, .36), color=INK, ha='right', va='center'); ax.annotate('comparison stars', (-2, -.075), color=MUTED, ha='center', va='center')
    if n == -1:
        d = near(pick('SkyMapper', 'g')); dots(ax, dx(d), d.comparison, GREY, 34, 2); dots(ax, dx(d), d.mag, ORANGE, 40); ax.plot(x, .559 * model, color=ORANGE, lw=1.6, alpha=.55, zorder=1)
        ax.annotate('the star alone\n(SkyMapper, green)', (24, .50), color=INK, va='center'); ax.annotate('its neighbour, 9 arcsec away', (4, -.075), color=MUTED, ha='center', va='center')
        ax.annotate('three nights,\n29 to 31 July', (-24, .50), color=INK, ha='right', va='center')
    if n == 0:
        for b in 'gV': d = near(pick('ASAS-SN', b)); dots(ax, dx(d), d.mag, BLUE, 26)
        d = near(pick('ZTF', 'g')); dots(ax, dx(d), d.mag, ORANGE, 40, 4); ax.plot(x, .306 * model, color=BLUE, lw=1.6, alpha=.55, zorder=1); ax.plot(x, .559 * model, color=ORANGE, lw=1.6, alpha=.55, zorder=1)
        ax.annotate('blended\n(ASAS-SN)', (27, .28), color=INK, va='center'); ax.annotate('the star alone\n(ZTF, green)', (-26, .40), color=INK, ha='right', va='center')
    if n == 1:
        d = near(pick('ASAS-SN', 'g')); dots(ax, dx(d), d.mag, BLUE, 26); z = near(pick('ZTF', 'g')); dots(ax, dx(z), z.mag, ORANGE, 40, 4); ax.plot(x, .306 * model, color=BLUE, lw=1.6, alpha=.55, zorder=1)
        ax.annotate('blended (ASAS-SN),\nlast nights before the Sun\ncame near; no comparison stars', (-72, .33), color=INK, va='center'); ax.annotate('no data', (46, .07), color=MUTED, ha='center', va='center')
    ax.set(xlim=(-75, 75), ylim=(.66, -.13), yticks=[0, .2, .4, .6], xticks=range(-60, 61, 30)); dress(ax, title)
    if k > 1: ax.set_xlabel('Days from the predicted middle', color=MUTED)
ax = fig.add_subplot(gs[3, :]); N = pd.read_csv('prediction.csv', parse_dates=['date']); day = pd.Timestamp
ax.axvspan(day('2026-12-06'), day('2027-01-23'), color='#f1f0ec', lw=0, zorder=0); ax.annotate('less than 25 degrees\nfrom the Sun', (day('2026-12-07'), .34), color=MUTED, va='center')
ax.fill_between(N.date, N.low, N.high, color=ORANGE, alpha=.22, lw=0, zorder=1); ax.plot(N.date, N.fade_green, color=ORANGE, lw=1.8, zorder=3); ax.plot(N.date, N.fade_blended, color=BLUE, lw=1.8, zorder=2)
ax.annotate('the star alone, green', (day('2027-02-01'), .50), color=INK, va='center'); ax.annotate('blended', (day('2027-01-10'), .25), color=INK, ha='center', va='center')
ax.set(xlim=(day('2026-12-01'), day('2027-02-28')), ylim=(.66, -.08), yticks=[0, .2, .4, .6]); ax.set_xticks(T := [day(d) for d in ('2026-12-01', '2026-12-15', '2027-01-01', '2027-01-12', '2027-01-23', '2027-02-04', '2027-02-15')], [f'{d.day} {d:%b}' for d in T])
dress(ax, 'December 2026 to February 2027: the prediction, not yet observed')
b = io.BytesIO(); fig.savefig(b, format='png'); out = sys.argv[1] if len(sys.argv) > 1 else '../../assets/j183210-173432/figure.webp'
im = Image.open(b).convert('RGB'); q = 88
while True:
    im.save(out, 'WEBP', quality=q, method=6);
    if os.path.getsize(out) < 148_000 or q < 50: break
    q -= 6
print(out, im.size, os.path.getsize(out), 'quality', q)
