import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qsclass as C
obj, P, out = sys.argv[1], sys.argv[2], sys.argv[3]
cfgs = sys.argv[4].split(',') if len(sys.argv) > 4 else ['base', 'host', '6', '5']
lab = {'base': 'all planets', 'host': {'U': 'Uranus', 'N': 'Neptune'}[P] + ' massless', '6': 'Saturn massless', '5': 'Jupiter massless', '8': 'Neptune massless', '7': 'Uranus massless'}
tag = obj.replace(' ', '_').replace('/', '_')
fig, ax = plt.subplots(2, len(cfgs), figsize=(4 * len(cfgs), 6), sharex=True, squeeze=False)
for k, c in enumerate(cfgs):
    t, D, names = C.load(f'ctrl/{tag}_{c}_fwd.npz', f'ctrl/{tag}_{c}_bwd.npz')
    dt = t[1] - t[0]
    for j in range(5, min(D['a'].shape[1], 5 + 40)):
        ph = C.phi_of(D, j, P); ps = C.smooth(np.where(np.isfinite(ph), ph, 0), int(C.SM[P] / dt))
        col = 'C0' if j == 5 else '0.75'; z = 3 if j == 5 else 1
        ax[0, k].plot(t / 1e3, np.degrees(ps), '.', ms=0.6, color=col, zorder=z)
        ax[1, k].plot(t / 1e3, D['a'][:, j], lw=0.3, color=col, zorder=z)
    ax[1, k].plot(t / 1e3, D['a'][:, C.PL[P]], lw=0.8, color='C1')
    ax[0, k].set_title(lab[c]); ax[0, k].set_ylim(-180, 180); ax[0, k].axhline(0, color='k', lw=0.4)
    m = D['a'][:, C.PL[P]].mean(); ax[1, k].set_ylim(m * 0.9, m * 1.1)
ax[0, 0].set_ylabel('smoothed phi (deg)'); ax[1, 0].set_ylabel('a (au)')
for a_ in ax[1]: a_.set_xlabel('kyr from 2026')
fig.suptitle(obj); plt.tight_layout(); plt.savefig(out, dpi=70)
