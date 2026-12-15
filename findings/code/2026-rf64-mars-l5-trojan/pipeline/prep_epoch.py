"""Bring every SBDB orbit to the common epoch JD 2461200.5 TDB (IAS15, Sun + 8 planet systems).
Output: npz with heliocentric state (relative to Sun) of each object at the common epoch."""
import json, sys, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
from common import make_sim, add_helio_elements, particle_arrays, load_sbdb

PL = '../data/planets_2461200.5.json'
JD0 = 2461200.5
d = load_sbdb(sys.argv[1])
F = d['fields']; rows = d['data']
ix = {f: i for i, f in enumerate(F)}
eps = sorted(set(float(r[ix['epoch']]) for r in rows))

def job(epoch):
    objs = [r for r in rows if float(r[ix['epoch']]) == epoch]
    sim = make_sim(PL, integrator='ias15')
    if epoch != JD0:
        sim.integrate(epoch, exact_finish_time=1)
    for r in objs:
        add_helio_elements(sim, *[float(r[ix[k]]) for k in ['a', 'e', 'i', 'om', 'w', 'ma']])
    if epoch != JD0:
        sim.integrate(JD0, exact_finish_time=1)
    xyz, v, s, sv = particle_arrays(sim, start=9)
    return [(r[ix['pdes']], xyz[k] - s, v[k] - sv) for k, r in enumerate(objs)]

if __name__ == '__main__':
    with Pool(4) as p:
        res = p.map(job, eps, chunksize=4)
    res = [x for rr in res for x in rr]
    order = {r[ix['pdes']]: k for k, r in enumerate(rows)}
    res.sort(key=lambda x: order[x[0]])
    np.savez(sys.argv[2], pdes=np.array([x[0] for x in res]), xyz=np.array([x[1] for x in res]), v=np.array([x[2] for x in res]))
    print(len(res))
