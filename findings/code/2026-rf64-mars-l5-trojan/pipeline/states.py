"""Share of time each clone spends in each 1:1 state, from 2-kyr windows of phi = lambda - lambda_Mars:
L4 (0<phi<180 throughout), L5 (180<phi<360), horseshoe (crosses 180, never within 10 deg of 0),
quasi-satellite (stays within +-90 of 0), else circulating/transition. usage: states.py prefix name"""
import sys, numpy as np, json
P, NAME = sys.argv[1], sys.argv[2]
F = np.load(P + '_fwd.npz'); B = np.load(P + '_bwd.npz')
pd = list(F['pdes']); idx = [k for k, p in enumerate(pd) if p.rsplit('#', 1)[0] == NAME]
t = np.concatenate([B['t'][::-1][:-1], F['t']])
phi = np.concatenate([B['phi'][::-1][:-1], F['phi']], 0)[:, idx].astype(float)
dt = t[1] - t[0]; w = int(round(2000 / dt))
lab = ['L4', 'L5', 'horseshoe', 'quasi-satellite', 'other']
counts = np.zeros((len(idx), 5))
for j in range(0, len(t) - w, w):
    s = phi[j:j + w]
    L4 = np.all((s > 0) & (s < 180), 0); L5 = np.all(s > 180, 0)
    d0 = np.minimum(s, 360 - s)
    HS = ~L4 & ~L5 & np.all(d0 > 10, 0)
    QS = np.all(d0 < 90, 0) & ~L4 & ~L5
    st = np.where(L4, 0, np.where(L5, 1, np.where(HS, 2, np.where(QS, 3, 4))))
    for c in range(len(idx)): counts[c, st[c]] += 1
frac = counts / counts.sum(1, keepdims=True)
med = np.median(frac, 0); p10 = np.percentile(frac, 10, 0); p90 = np.percentile(frac, 90, 0)
print(NAME, 'span %.0f..%.0f yr' % (t[0], t[-1]))
for k, l in enumerate(lab): print('  %-16s median %.2f  (10-90%%: %.2f-%.2f)' % (l, med[k], p10[k], p90[k]))
