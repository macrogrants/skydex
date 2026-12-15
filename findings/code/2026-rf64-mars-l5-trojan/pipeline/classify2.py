"""Apply the libration test to a screen run (prefix_fwd.npz + prefix_bwd.npz). Writes prefix_lib.json:
for each object, its librating tadpole episodes and the one containing today (if any)."""
import sys, json, numpy as np
sys.path.insert(0, '.')
from libration import episodes, state_at
P = sys.argv[1]
F = np.load(P + '_fwd.npz'); B = np.load(P + '_bwd.npz')
pdes = F['pdes']
t = np.concatenate([B['t'][::-1][:-1], F['t']])
phi = np.concatenate([B['phi'][::-1][:-1], F['phi']], 0).astype(float)
a = np.concatenate([B['a'][::-1][:-1], F['a']], 0).astype(float)
e = np.concatenate([B['e'][::-1][:-1], F['e']], 0).astype(float)
inc = np.concatenate([B['inc'][::-1][:-1], F['inc']], 0).astype(float)
res = {}
for k, p in enumerate(pdes):
    ok = np.isfinite(phi[:, k]) & (a[:, k] > 0) & (a[:, k] < 5) & (e[:, k] < 1)
    # once an orbit is lost (hyperbolic / ejected), mask the rest of that direction
    eps = episodes(t, phi[:, k], ok)
    now = state_at(t, eps, 0.0)
    tot = sum(x[2] - x[1] for x in eps)
    res[str(p)] = dict(eps=eps, now=now, lib_time=tot, a_mean=float(np.nanmean(np.where(ok, a[:, k], np.nan))),
                       e_mean=float(np.nanmean(np.where(ok, e[:, k], np.nan))), i_mean=float(np.nanmean(np.where(ok, inc[:, k], np.nan))))
json.dump(res, open(P + '_lib.json', 'w'))
print('wrote', P + '_lib.json', len(res))
