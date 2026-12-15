"""Figure for 2026 RF64: phi = lambda - lambda_Mars for clones with Mars, with Mars massless, and the
share of clones in a librating L5 (or L4) tadpole over +-200 kyr."""
import json, sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, '.')
from libration import episodes
INK, INK2, GRID, SURF = '#191919', '#666666', '#e5e5e5', '#ffffff'
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'font.family': 'DejaVu Sans'})
def load(P, name):
    F = np.load(P + '_fwd.npz'); B = np.load(P + '_bwd.npz'); pd = list(F['pdes'])
    idx = [k for k, p in enumerate(pd) if p.rsplit('#', 1)[0] == name]
    t = np.concatenate([B['t'][::-1][:-1], F['t']])
    phi = np.concatenate([B['phi'][::-1][:-1], F['phi']], 0)[:, idx].astype(float)
    return t, phi
def breaks(y):  # NaN at wraps so lines do not jump across 0/360
    y = y.copy(); j = np.where(np.abs(np.diff(y)) > 180)[0]; y[j + 1] = np.nan; return y
fig, ax = plt.subplots(3, 1, figsize=(8, 8.2), gridspec_kw=dict(height_ratios=[1, 1, 0.8], hspace=0.42))
for a, (P, col, title) in zip(ax[:2], [('../data/cl20k', BLUE, 'Sun and all eight planets: JPL orbit #5 (blue) and 30 of its 100 covariance clones (grey)'),
                                      ('../data/cl20k_nomars', ORANGE, 'Control, Mars made massless: the same orbits drift past both points and never librate')]):
    t, phi = load(P, '2026 RF64')
    for c in range(1, 31): a.plot(t / 1000, breaks(phi[:, c]), color='#b9b9b9', lw=0.5, alpha=0.6, zorder=1)
    a.plot(t / 1000, breaks(phi[:, 0]), color=col, lw=1.4, zorder=3)
    for y, l in ((60, 'L4'), (300, 'L5')):
        a.axhline(y, color=INK2, lw=0.8, ls=(0, (4, 3)), zorder=2); a.text(20.4, y, l, va='center', ha='left', color=INK, fontsize=9)
    a.axhline(180, color=GRID, lw=0.8, zorder=0)
    a.set_ylim(0, 360); a.set_yticks([0, 60, 180, 300, 360]); a.set_xlim(-20, 20)
    a.set_ylabel('λ − λ$_{Mars}$ (deg)'); a.set_title(title, loc='left', color=INK, fontsize=10)
    a.grid(axis='x', color=GRID, lw=0.6)
ax[1].set_xlabel('years from 2026 (thousands)')
# bottom: share of clones in a librating tadpole state vs time
for name, col, lab in [('2026 RF64', BLUE, 'JPL orbit clones (101)'), ('2026 RF64 MPC', AQUA, 'MPC orbit clones (101)')]:
    t, phi = load('../data/long200k', name)
    inL5 = np.zeros(len(t)); inL4 = np.zeros(len(t))
    for c in range(phi.shape[1]):
        for e in episodes(t, phi[:, c]):
            if e[6] < 900: continue
            m = (t >= e[1]) & (t <= e[2])
            (inL5 if e[0] == 'L5' else inL4)[m] += 1
    n = phi.shape[1]
    ax[2].plot(t / 1000, inL5 / n, color=col, lw=1.4, label=lab + ', L5')
    ax[2].plot(t / 1000, inL4 / n, color=col, lw=1.0, ls=(0, (2, 2)), label=lab + ', L4')
ax[2].set_xlim(-200, 200); ax[2].set_ylim(0, 1.02); ax[2].set_xlabel('years from 2026 (thousands)')
ax[2].set_ylabel('share of clones'); ax[2].grid(axis='both', color=GRID, lw=0.6)
ax[2].set_title('Share of clones librating as a Mars Trojan (tadpole at L5 or L4), ±200,000 years', loc='left', color=INK, fontsize=10)
ax[2].legend(frameon=False, fontsize=8, ncol=1, loc='upper left', labelcolor=INK)
fig.savefig(sys.argv[1], dpi=160, facecolor=SURF, bbox_inches='tight')
print('saved', sys.argv[1])
