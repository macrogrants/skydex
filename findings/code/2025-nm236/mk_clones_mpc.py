"""Clones from the MPC's own orbit and covariance (CAR, heliocentric ecliptic J2000, epoch MJD 61200 TT):
mk_clones_mpc.py desig n out.npz"""
import sys, os, json, numpy as np
os.environ.setdefault("RTP_DATA", "./data"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tnolib import core
import loadobs
d, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
o = json.load(open(f"./mpc/{d.replace(' ','_')}_orb.json"))[0]["mpc_orb"][0]
C = o['CAR']; x = np.array(C['coefficient_values'])
cv = C['covariance']; S = np.zeros((6, 6))
for i in range(6):
    for j in range(i, 6):
        S[i, j] = S[j, i] = cv[f'cov{i}{j}']
ep = o['epoch_data']['epoch'] + 2400000.5
assert abs(ep - 2461200.5) < 1e-6, ep
eps = np.radians(84381.448 / 3600)
Rx = np.array([[1, 0, 0], [0, np.cos(eps), -np.sin(eps)], [0, np.sin(eps), np.cos(eps)]])  # ecl -> eq
rng = np.random.default_rng(7)
X = np.vstack([x, rng.multivariate_normal(x, S, n)])
sp, sv = core.sun_bary(ep)
st = np.array([np.concatenate([Rx @ c[:3] + sp[0], Rx @ c[3:] + sv[0]]) for c in X])
chk = loadobs.mpc_state(d, ep)
print('pos diff vs KEP-derived state (au):', np.linalg.norm(st[0, :3] - chk[:3]), 'sd a-ish', np.sqrt(S[0, 0]))
np.savez(out, states=st, jd0=ep, names=np.array([d + ' MPC' + ('' if k == 0 else f' c{k}') for k in range(len(st))]))
