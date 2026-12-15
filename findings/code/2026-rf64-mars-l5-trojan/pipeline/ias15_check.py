"""Integrator cross-check: the nominal orbit and the first 20 JPL clones of 2026 RF64 with IAS15
(adaptive, no fixed step) over +-10 kyr; libration test as in libration.py. Compares with the WHFast run."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
from common import make_sim, helio_elements, particle_arrays
from libration import episodes, state_at
S = dict(np.load('../data/clones_followup.npz'))
idx = [k for k, p in enumerate(S['pdes']) if p.rsplit('#', 1)[0] == '2026 RF64'][:21]
T = 10000.0
def job(direction):
    sim = make_sim('../data/planets_2461200.5.json', integrator='ias15')
    sun = sim.particles[0]; s0 = np.array([sun.x, sun.y, sun.z]); v0 = np.array([sun.vx, sun.vy, sun.vz])
    for k in idx:
        x = S['xyz'][k] + s0; v = S['v'][k] + v0
        sim.add(m=0, x=x[0], y=x[1], z=x[2], vx=v[0], vy=v[1], vz=v[2])
    t0 = sim.t; out = []; tt = []
    for j in range(int(T / 10) + 1):
        sim.integrate(t0 + direction * j * 3652.5, exact_finish_time=1)
        xyz, vv, s, sv = particle_arrays(sim)
        with np.errstate(all='ignore'): el = helio_elements(xyz[4:] - s, vv[4:] - sv)
        out.append((el['lam'][5:] - el['lam'][0]) % 360); tt.append(direction * j * 10.0)
    return np.array(tt), np.array(out)
if __name__ == '__main__':
    with Pool(2) as p: (tf, pf), (tb, pb) = p.map(job, [1, -1])
    t = np.concatenate([tb[::-1][:-1], tf]); phi = np.concatenate([pb[::-1][:-1], pf], 0)
    W = json.load(open('../data/cl20k_lib.json'))
    res = []
    for c in range(phi.shape[1]):
        now = state_at(t, episodes(t, phi[:, c]))
        w = W['2026 RF64#%d' % c]['now']
        res.append(dict(clone=c, ias15=now, whfast=w))
        print(c, 'IAS15', None if now is None else (now[0], round(now[1]), round(now[2]), round(now[6])), '| WHFast', None if w is None else (w[0], round(w[1]), round(w[2]), round(w[6])))
    json.dump(res, open('../data/ias15_check.json', 'w'))
    np.savez_compressed('../data/ias15_check.npz', t=t, phi=phi)
