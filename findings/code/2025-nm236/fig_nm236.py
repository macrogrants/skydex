import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import coclass
F = np.load('runs/own_fwd.npz'); B = np.load('runs/own_bwd.npz')
cat = lambda q: np.concatenate([B[q][::-1], F[q]], 0); t = np.concatenate([B['t'][::-1], F['t']])
m = (t > -3000) & (t < 9000)
a, inc, M, Om, w = (cat(q)[m] for q in ('a', 'inc', 'M', 'Om', 'w')); t = t[m]
lam = (Om + w + M) % (2 * np.pi)
fig, ax = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, gridspec_kw=dict(height_ratios=[1.4, 1]))
for j in list(range(6, 31)) + [5]:
    phi = np.degrees((lam[:, j] - lam[:, 2]) % (2 * np.pi))
    c, al, lw = ('#1f4e9c', 1, 1.0) if j == 5 else ('#9aa7bd', 0.35, 0.5)
    sm = np.degrees(np.angle(np.convolve(np.exp(1j*np.radians(phi)), np.ones(30)/30, mode='same'))) % 360
    ax[0].plot(t / 1e3, sm, '.', ms=0.6 if j > 5 else 1.0, color=c, alpha=al)
    if j in (5, 6, 7, 8): ax[1].plot(t / 1e3, a[:, j], lw=0.4 if j > 5 else 0.6, color=c, alpha=0.8 if j == 5 else 0.4)
ax[1].plot(t / 1e3, a[:, 2], color='k', lw=0.4, label='Saturn')
for x0, x1, lab in ((0.26, 0.81, 'L5'), (0.81, 4.53, 'horseshoe'), (4.53, 5.71, 'L4')):
    ax[0].axvspan(x0, x1, color={'L5': '#f4c7a1', 'horseshoe': '#e8eef7', 'L4': '#c9e4c5'}[lab], alpha=0.6, lw=0)
    ax[0].text((x0 + x1) / 2, 345, lab, ha='center', va='top', fontsize=9)
for y in (60, 180, 300): ax[0].axhline(y, color='gray', lw=0.4, ls=':')
ax[0].set_ylim(0, 360); ax[0].set_yticks([0, 60, 120, 180, 240, 300, 360])
ax[0].set_ylabel('λ − λ_Saturn (deg, 150-yr smoothed)')
ax[0].set_title('2025 NM236: entry into Saturn\'s 1:1 resonance (nominal orbit dark, 25 covariance clones grey)')
ax[1].set_ylabel('a (au, heliocentric osculating)'); ax[1].set_xlabel('time from 2026 (kyr)'); ax[1].legend(loc='lower left', fontsize=8)
ax[0].axvline(0, color='r', lw=0.6); ax[1].axvline(0, color='r', lw=0.6)
plt.tight_layout(); plt.savefig('figs/nm236_saturn_coorbital.png', dpi=130)
