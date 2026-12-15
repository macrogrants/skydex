"""Clones from JPL SBDB covariances. For each object with a covariance: the nominal (covariance-epoch elements)
plus NCL draws from N(elements, cov) over (e, q, tp, node, peri, i); non-gravitational parameters are ignored.
States are propagated to JD0 (IAS15, Sun + 8 planets from DE440s). Output: data/clones.npz"""
import json, glob, os, sys, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qslib as Q
NCL = int(sys.argv[1]) if len(sys.argv) > 1 else 100
rng = np.random.default_rng(20261215)
C = json.load(open('data/candidates.json'))
names, objs, X = [], [], []
for k, r in C.items():
    if r['src'] != 'sbdb': continue
    d = json.load(open(f"data/sbdb_cov/{k.replace('/', '_').replace(' ', '_')}.json"))
    cv = d['orbit'].get('covariance')
    if not cv: continue
    lab = cv['labels']
    src_el = cv['elements'] if 'elements' in cv else d['orbit']['elements']
    if 'elements' not in cv: assert abs(float(cv['epoch']) - float(d['orbit']['epoch'])) < 1e-6
    el = {x['name']: float(x['value']) for x in src_el}
    m = np.array(cv['data'], float)
    idx = [lab.index(x) for x in ('e', 'q', 'tp', 'node', 'peri', 'i')]
    mu6 = np.array([el[x] for x in ('e', 'q', 'tp', 'om', 'w', 'i')])
    cov6 = m[np.ix_(idx, idx)]
    draws = np.vstack([mu6, rng.multivariate_normal(mu6, cov6, NCL, method='eigh')])
    ep = float(cv['epoch'])
    ps, vs = Q.body(10, ep)
    sim = rebound.Simulation(); sim.G = 1.0; sim.integrator = 'ias15'
    for b in (10, 1, 2, 3, 4, 5, 6, 7, 8):
        p, v = Q.body(b, ep); sim.add(m=Q.GM[b], x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
    ok = []
    for dr in draws:
        e, q, tp, om, w, i = dr
        if e >= 1 or q <= 0:
            continue
        rr, vv = Q.cometary2state(q, e, i, om, w, tp, ep, Q.GMSUN)
        rr = rr + ps; vv = vv + vs
        sim.add(m=0.0, x=rr[0], y=rr[1], z=rr[2], vx=vv[0], vy=vv[1], vz=vv[2]); ok.append(1)
    sim.N_active = 9; sim.testparticle_type = 0
    sim.integrate(Q.JD0 - ep, exact_finish_time=1)
    for kk in range(9, sim.N):
        p = sim.particles[kk]
        X.append((p.x, p.y, p.z, p.vx, p.vy, p.vz)); names.append(f'{k}#{kk - 9}'); objs.append(k)
    print(k, len(ok), 'clones; cov epoch', ep, flush=True)
np.savez('data/clones.npz', names=np.array(names), obj=np.array(objs), states=np.array(X), jd0=Q.JD0)
print('total', len(names))
