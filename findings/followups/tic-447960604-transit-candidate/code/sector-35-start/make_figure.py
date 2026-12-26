"""The figure. Run: uv run --with numpy,matplotlib,pillow python make_figure.py (writes figure.png and figure.webp)"""
import csv, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image; from common import *
BLUE, INK, SOFT, GREY, PALE = '#2a78d6', '#0b0b0b', '#52514e', '#8a8984', '#dcdbd6'
plt.rcParams.update({'font.size': 11, 'axes.edgecolor': '#c3c2b7', 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False})
G = np.array([float(r['G']) for r in csv.DictReader(open('stars.csv'))])
def table(name): r = list(csv.reader(open(name))); return r[0], np.array([[float(v) if v else np.nan for v in x] for x in r[1:]])
H, A = table('sector35_end.csv'); A = A[A[:, 0] == 1.4]; T, Y = A[:, 1], A[:, 2:].T; ids = np.array([int(h[1:]) for h in H[2:]]); like = np.abs(G[ids] - G[0]) < 1.4; hours = (T - T[-1]) * 24
def half(h, v): i = np.floor(h * 2 + 1e-6).astype(int); u = np.unique(i); return np.array([h[i == k].mean() for k in u]), np.array([v[i == k].mean() for k in u])
fig, ax = plt.subplots(1, 3, figsize=(13, 4.7)); fig.subplots_adjust(left=.06, right=.985, top=.80, bottom=.135, wspace=.2)
mid = np.median(Y[1:][like[1:]], 0); base = (T > 2266.9) & (T < 2267.02)
for k in range(len(ids) - 1, -1, -1):
    if not like[k]: continue
    raw = Y[k] / mid; raw = (raw / raw[base].mean() - 1) * 1e3; new = rest(Y[k], design(T, shared(Y, like, k, 3), 0), T < 2267.02) * 1e3
    for a, v in ((ax[0], raw), (ax[1], new)):
        x, y = half(hours, v); a.plot(x, y, '-', lw=.9, color=PALE, zorder=1) if k else a.plot(x, y, 'o-', ms=6, lw=1.2, color=BLUE, mec='white', mew=.7, zorder=3)
for a in ax[:2]: a.set_xlim(-18.8, .6); a.set_ylim(-26, 26); a.set_xlabel('hours before the data stop'); a.set_xticks([-18, -12, -6, 0]); a.set_xticklabels([18, 12, 6, 0]); a.axvline(-2.67, color=GREY, lw=1, ls=':', zorder=0)
ax[0].text(-3.1, -24.5, 'fade starts', color=SOFT, ha='right'); ax[1].plot([], [], 'o-', color=BLUE, ms=6, label='TIC 447960604'); ax[1].plot([], [], '-', color='#b5b4ae', label=f'{like.sum() - 1} stars of similar brightness'); ax[1].legend(loc='lower left', frameon=False, fontsize=11, borderaxespad=0)
ax[0].set_ylabel('change (parts per thousand)')
H, D = table('dips.csv'); di = np.array([int(h[1:]) for h in H[2:]]); X, V = [], []
for s, m in ((9, 1566.274), (89, 3746.728), (110, 4369.662)):
    q = D[(D[:, 0] == s) & (np.abs(D[:, 1] - m) < 1)]; t = q[:, 1]; ok = np.isfinite(q[:, 2:]).all(0); y = q[:, 2:][:, ok].T; v = rest(y[0], design(t, shared(y, np.abs(G[di[ok]] - G[0]) < 1.4, 0, 3), 1), np.abs(t - m) > .17) * 1e3; x, y = half((t - m) * 24, v); X.append(x); V.append(y)
for x, v, mk in zip(X, V, 'os^'): ax[2].plot(x, v, mk, ms=5, mfc='white', mec=GREY, mew=1.1, zorder=2)
x, y = half((T - 2267.175) * 24, rest(Y[0], design(T, shared(Y, like, 0, 3), 0), T < 2267.02) * 1e3); ax[2].plot(x, y, 'o-', ms=6, lw=1.2, color=BLUE, mec='white', mew=.7, zorder=3)
ax[2].set_xlim(-10, 10); ax[2].set_ylim(-19, 7); ax[2].set_xticks([-8, -4, 0, 4, 8]); ax[2].set_xlabel('hours from the middle of the dip')
for mk, lab in zip('os^', ('sector 9', 'sector 89', 'sector 110')): ax[2].plot([], [], mk, ms=5, mfc='white', mec=GREY, mew=1.1, label=lab)
ax[2].plot([], [], 'o-', color=BLUE, ms=6, label='sector 35'); ax[2].legend(loc='lower center', ncol=2, frameon=False, fontsize=11, columnspacing=1.5, handletextpad=.4, borderaxespad=0)
for a, t1, t2 in zip(ax, ('Sector 35, as measured', 'Shared changes removed', 'On top of the three complete dips'), ('relative to the similar stars', 'fitted before the fade only', 'the middle in sector 35 is assumed')):
    a.axhline(0, color='#e1e0d9', lw=1, zorder=0); a.text(0, 1.13, t1, transform=a.transAxes, fontsize=13, weight='bold'); a.text(0, 1.05, t2, transform=a.transAxes, fontsize=11, color=SOFT)
fig.savefig('figure.png', dpi=115, facecolor='white'); Image.open('figure.png').convert('RGB').save('figure.webp', quality=86, method=6)
