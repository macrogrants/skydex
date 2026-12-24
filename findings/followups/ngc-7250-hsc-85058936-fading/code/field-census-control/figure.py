"""Redraw the figure from the attached tables: python3 figure.py [output]. Needs numpy and matplotlib (webp output also needs Pillow)."""
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__)); P = lambda f: os.path.join(H, f)
rd = lambda f: list(csv.DictReader(open(P(f))))
plt.rcParams.update({'font.size': 8, 'axes.labelsize': 9, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'axes.spines.top': False, 'axes.spines.right': False})
RED, INK, GREY = '#c2410c', '#111827', '#b8bcc4'
FLOOR = 20.     # nJy: fluxes below this are drawn at this level


def stamps():
    out = {}
    for r in csv.reader(open(P('stamps.csv'))):
        out[tuple(r[0].split('/'))] = np.array(r[1:], float).reshape(61, 61)
    return out


def census(ax, mark, xl, extra=None):
    V = {r['id']: r for r in rd('inspected.csv')}; X, Y = [], []
    for r in rd('sources.csv'):
        if r['id'] in V:
            continue
        e, l = max(float(r['early']), FLOOR), max(float(r['late']), FLOOR); s = r['selected'] == 'early'
        if (s and l > e) or (not s and e >= l):       # each star counts once, at its brighter epoch
            continue
        X.append(31.4 - 2.5 * np.log10(e if s else l)); Y.append(2.5 * np.log10(e / l))
    ax.plot(X, Y, '.', ms=2.2, color=GREY, mec='none', zorder=1)
    for r in V.values():
        if r['verdict'] not in ('variable', 'target') or r['id'] == extra:
            continue
        s = r['selected'] == 'early'; T = r['verdict'] == 'target'; blue = s and r['color'] and float(r['color']) < 0.8
        x = 31.4 - 2.5 * np.log10(float(r['early'] if s else r['late'])); y = 2.5 * np.log10(max(float(r['early']), FLOOR) / max(float(r['late']), FLOOR))
        ax.plot(x, y, '*' if T else ('o' if s else 's'), ms=12 if T else 5.5, mfc=RED if T else ('#93c5fd' if blue else 'white'), mec=RED if T else INK, mew=1.1, zorder=4 if T else 3)
        if r['id'] in mark:
            lab, dx, dy, ha = mark[r['id']]
            ax.annotate(lab, (x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va='center', fontsize=8, color=RED if T else INK)
    if extra:                                          # one star seen at several late dates
        r = V[extra]; x = 31.4 - 2.5 * np.log10(float(r['early'])); y = [2.5 * np.log10(float(r['early']) / float(r[k])) for k in ('late', 'may2023', 'jan2025')]
        ax.plot([x] * 3, y, '-', color='#1d4ed8', lw=1.2, zorder=2); ax.plot([x] * 3, y, 'o', ms=5.5, mfc='#dbeafe', mec='#1d4ed8', mew=1.2, zorder=5)
        for a, t in zip(y, ('Dec 2023', 'May 2023', 'Jan 2025')):
            ax.annotate(('Star A, ' if t == 'Jan 2025' else '') + t, (x, a), xytext=(8, 7 if t == 'Dec 2023' else 0), textcoords='offset points', va='center', fontsize=7.5, color='#1d4ed8')
    ax.axhline(0, lw=.6, color='#6b7280', zorder=0); ax.set_xlim(*xl); ax.set_ylim(-4.6, 4.6)
    ax.set_yticks([-4, -2, 0, 2, 4]); ax.set_yticklabels(['4', '2', '0', '2', '4'])
    ax.text(.03, .97, 'faded', transform=ax.transAxes, va='top', color='#4b5563'); ax.text(.03, .03, 'brightened', transform=ax.transAxes, va='bottom', color='#4b5563')


def limits(s):
    m = np.nanmedian(s); d = np.nanmax(s[20:41, 20:41]) - m
    return m - .12 * d, m + .75 * d


def tile(ax, s, lo, hi, title=None, row=None, bar=False):
    E = (.75, -.75, -.75, .75); ax.set_xticks([]); ax.set_yticks([])
    if s is None:
        ax.imshow(np.full((2, 2), .95), cmap='gray', vmin=0, vmax=1, extent=E); ax.text(.5, .5, 'not\ncovered', ha='center', va='center', transform=ax.transAxes, fontsize=7.5, color='#4b5563')
    else:
        ax.imshow(s, origin='lower', cmap='gray', vmin=lo, vmax=hi, extent=E)
        for a, b in ((.16, .36), (-.16, -.36)):
            ax.plot([a, b], [0, 0], color='#ffb954', lw=1.3)
    for k in ax.spines.values():
        k.set_visible(s is not None); k.set_linewidth(.5)
    if title:
        ax.set_title(title, fontsize=8, pad=3)
    if row:
        ax.set_ylabel(row, fontsize=8, labelpad=3)
    if bar:
        ax.plot([.65, .15], [-.63, -.63], color='w', lw=1.6); ax.text(.4, -.52, '0.5″', color='w', ha='center', fontsize=7.5)


def ngc3621(out):
    S = stamps(); fig = plt.figure(figsize=(7.2, 6.3))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.55, 1], hspace=.33, left=.095, right=.985, top=.955, bottom=.075); g0 = gs[0].subgridspec(1, 2, width_ratios=[1, .92], wspace=.13)
    ax = fig.add_subplot(g0[0])
    census(ax, {'43427': ('HSC 44261340', 9, 2, 'left'), '28286': ('SN 2024ggi\nprogenitor', -8, 0, 'right')}, (24.15, 22.35), '115653')
    ax.set_xlabel('F814W at the brighter epoch (AB, 0.10″ aperture)'); ax.set_ylabel('Change, 2003 to 2023 (mag)')
    gt = g0[1].subgridspec(3, 3, wspace=.05, hspace=.17); q = limits(S[('T', '2003')]), limits(S[('A', '2003')]), limits(S[('A', 'jwst')])
    for i, c, n, k, t, l in ((0, 0, 'T', '2003', '2003', 0), (0, 1, 'T', 'dec2023', 'Dec 2023', 0), (1, 0, 'A', '2003', '2003', 1), (1, 1, 'A', 'may2023', 'May 2023', 1),
                             (1, 2, 'A', 'dec2023', 'Dec 2023', 1), (2, 0, 'A', 'jan2025', 'Jan 2025', 1), (2, 1, 'A', 'jwst', 'Webb, May 2025', 2)):
        tile(fig.add_subplot(gt[i, c]), S[(n, k)], *q[l], t, {(0, 0): 'HSC 44261340', (1, 0): 'Star A', (2, 0): 'Star A'}.get((i, c)), i == 2 and c == 0)
    ab = fig.add_subplot(gs[1]); yy = {'optical': 2, 'nir': 1, 'mir': 0}
    ab.axvspan(1999.29, 2004.44, color='#fde8d9', zorder=0, lw=0); ab.axvspan(2009.31, 2025.19, color='#eef0f3', zorder=0, lw=0)
    for r in rd('epochs.csv'):
        x = 2000 + (float(r['mjd']) - 51544.5) / 365.25; st = r['state']
        ab.plot(x, yy[r['group']], 'D' if st == 'unclear' else 'o', ms=5 if st == 'unclear' else 6.5, mfc=RED if st == 'bright' else 'white', mec={'bright': RED, 'faint': INK}.get(st, '#6b7280'), mew=1.1)
    ab.set_yticks([2, 1, 0]); ab.set_yticklabels(['Optical', 'Near-IR', '3.6, 4.5 µm']); ab.set_ylim(-.6, 3.); ab.set_xlim(1998.3, 2026); ab.set_xlabel('Year'); ab.set_xticks(range(2000, 2026, 5))
    ab.text(2001.86, 2.62, 'bright, 5.2 yr', ha='center', color='#b45309'); ab.text(2017.2, 2.62, 'faint, 15.9 yr', ha='center', color='#374151'); ab.text(2008.12, 1.62, 'marginal', ha='center', fontsize=7.5, color='#4b5563')
    for x, y, t in ((.035, .962, 'a'), (.565, .962, 'b'), (.035, .382, 'c')):
        fig.text(x, y, t, fontweight='bold', fontsize=10)
    fig.savefig(out, dpi=165)
    return fig


def ngc7250(out):
    S = stamps(); fig = plt.figure(figsize=(7.2, 4.3)); g0 = fig.add_gridspec(1, 2, width_ratios=[1, .72], wspace=.16, left=.075, right=.985, top=.93, bottom=.115)
    ax = fig.add_subplot(g0[0])
    census(ax, {'949': ('HSC 85058936', 9, 4, 'left'), '6876': ('A', -9, 0, 'right'), '4624': ('B, 2.2 mag\nfainter in 2015', -8, 20, 'right'), '19847': ('C', 9, 0, 'left'), '10081': ('blue star', 9, 0, 'left')}, (25.75, 23.9))
    ax.set_xlabel('F814W at the brighter epoch (AB, 0.12″ aperture)'); ax.set_ylabel('Change, 2013 to 2023 (mag)')
    gt = g0[1].subgridspec(4, 3, wspace=.05, hspace=.09)
    for i, (n, row) in enumerate((('T', 'HSC 85058936'), ('A', 'Star A'), ('B', 'Star B'), ('C', 'Star C'))):
        r0 = S[(n, '2023' if n == 'C' else '2013')]; lo, hi = limits(r0)
        for c, k in enumerate(('2013', '2015', '2023')):
            s = S.get((n, k)); s = None if s is None else s - np.nanmedian(s) + np.nanmedian(r0)
            tile(fig.add_subplot(gt[i, c]), s, lo, hi, ['Nov 2013', 'Oct 2015', 'Oct 2023'][c] if i == 0 else None, row if c == 0 else None, i == 0 and c == 2)
    fig.text(.02, .945, 'a', fontweight='bold', fontsize=10); fig.text(.575, .945, 'b', fontweight='bold', fontsize=10)
    fig.savefig(out, dpi=200)
    return fig


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'figure.png'
    (ngc3621 if os.path.exists(P('epochs.csv')) else ngc7250)(out); print('wrote', out)
