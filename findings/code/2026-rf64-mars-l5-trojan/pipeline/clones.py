"""Draw covariance clones (JPL SBDB cov=mat, elements e,q,tp,node,peri,i) and bring them to the
common epoch JD 2461200.5 TDB with IAS15. Clone 0 is the nominal orbit.
usage: python3 clones.py sbdb_cov.json N out.npz [seed]"""
import json, sys, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
from common import make_sim, particle_arrays

PL = '../data/planets_2461200.5.json'; JD0 = 2461200.5
K = 0.01720209895
D = json.load(open(sys.argv[1])); NC = int(sys.argv[2]); OUT = sys.argv[3]
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 20261215

def draw(name):
    o = D[name]['orbit']; c = o['covariance']
    lab = c['labels'][:6]
    els = c.get('elements') or o['elements']
    if 'elements' not in c:
        assert abs(float(o['epoch']) - float(c['epoch'])) < 1e-6, name
    alias = {'om': 'node', 'w': 'peri'}
    val = {alias.get(e['name'], e['name']): float(e['value']) for e in els}
    mu = np.array([val[l] for l in lab])
    C = np.array(c['data'], float)[:6, :6]
    rng = np.random.default_rng(SEED + sum(map(ord, name)))
    X = rng.multivariate_normal(mu, C, size=20 * NC, method='svd')
    ie, iq = lab.index('e'), lab.index('q')
    good = (X[:, ie] >= 0) & (X[:, ie] < 0.99) & (X[:, iq] > 0)
    nbad = int((~good[:NC]).sum())
    if nbad: print('%s: %d of first %d draws unphysical (e<0 or e>=0.99); redrawn' % (name, nbad, NC), flush=True)
    X = np.vstack([mu, X[good][:NC]])
    return float(c['epoch']), lab, X

def job(name):
    epoch, lab, X = draw(name)
    sim = make_sim(PL, integrator='ias15')
    sim.integrate(epoch, exact_finish_time=1)
    for row in X:
        v = dict(zip(lab, row))
        e, q = v['e'], v['q']; a = q / (1 - e)
        M = (K / a ** 1.5) * (epoch - v['tp'])  # radians
        sun = sim.particles[0]
        sim.add(primary=sun, m=0.0, a=a, e=e, inc=np.radians(v['i']), Omega=np.radians(v['node']),
                omega=np.radians(v['peri']), M=M)
    sim.integrate(JD0, exact_finish_time=1)
    xyz, vv, s, sv = particle_arrays(sim, start=9)
    return name, xyz - s, vv - sv, X

if __name__ == '__main__':
    names = list(D.keys())
    with Pool(4) as p:
        res = p.map(job, names, chunksize=1)
    pdes, xyz, v = [], [], []
    for name, x, vv, X in res:
        for k in range(len(x)):
            pdes.append('%s#%d' % (name, k)); xyz.append(x[k]); v.append(vv[k])
    np.savez(OUT, pdes=np.array(pdes), xyz=np.array(xyz), v=np.array(v))
    print(len(pdes))
