"""Clones of 2026 RF64 from the MPC orbit (mpc_orb KEP covariance, epoch MJD 61200 TT = JD 2461200.5),
and from the JPL covariance inflated 3x in sigma. Writes states at JD 2461200.5 for screen.py."""
import json, sys, numpy as np
sys.path.insert(0, '.')
from common import make_sim, add_helio_elements, particle_arrays
PL = '../data/planets_2461200.5.json'
d = json.load(open('../data/rf64_mpcorb.json'))[0]['mpc_orb'][0]
K = d['KEP']; assert abs(d['epoch_data']['epoch'] - 61200.0) < 1e-9
mu = np.array(K['coefficient_values'], float)
C = np.zeros((6, 6))
for i in range(6):
    for j in range(i, 6):
        C[i, j] = C[j, i] = K['covariance']['cov%d%d' % (i, j)]
rng = np.random.default_rng(61200)
X = np.vstack([mu, rng.multivariate_normal(mu, C, size=100, method='svd')])
sim = make_sim(PL, integrator='ias15')
for row in X:
    add_helio_elements(sim, *row)  # a e i node argperi M (deg)
xyz, v, s, sv = particle_arrays(sim, start=9)
names = ['2026 RF64 MPC#%d' % k for k in range(len(X))]
np.savez('../data/clones_rf64_mpc.npz', pdes=np.array(names), xyz=xyz - s, v=v - sv)
print('MPC clones', len(names), 'sigma a', np.sqrt(C[0, 0]))
