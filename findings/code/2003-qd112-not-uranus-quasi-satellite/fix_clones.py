"""Re-propagate, one clone at a time, the objects whose joint propagation in make_clones.py gave non-finite states
(near-parabolic draws of short-arc orbits). Clones that are still non-finite or unbound are dropped.
Same seed and draws as make_clones.py. Output: data/clones_fixed.npz"""
import json, os, sys, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qslib as Q
NCL = 100
rng = np.random.default_rng(20261215)
C = json.load(open('data/candidates.json'))
D = np.load('data/clones.npz', allow_pickle=True)
badobj = set(D['obj'][~np.isfinite(D['states']).all(1)])
names, objs, X = [], [], []
for k, r in C.items():
    if r['src'] != 'sbdb': continue
    d = json.load(open(f"data/sbdb_cov/{k.replace('/', '_').replace(' ', '_')}.json"))
    cv = d['orbit'].get('covariance')
    if not cv: continue
    lab = cv['labels']
    src_el = cv['elements'] if 'elements' in cv else d['orbit']['elements']
    el = {x['name']: float(x['value']) for x in src_el}
    m = np.array(cv['data'], float)
    idx = [lab.index(x) for x in ('e', 'q', 'tp', 'node', 'peri', 'i')]
    mu6 = np.array([el[x] for x in ('e', 'q', 'tp', 'om', 'w', 'i')])
    draws = np.vstack([mu6, rng.multivariate_normal(mu6, m[np.ix_(idx, idx)], NCL, method='eigh')])  # keeps RNG in step
    if k not in badobj: continue
    ep = float(cv['epoch']); ps, vs = Q.body(10, ep)
    kept = 0
    for c, dr in enumerate(draws):
        e, q, tp, om, w, i = dr
        if not (0 <= e < 0.99) or q <= 0: continue
        rr, vv = Q.cometary2state(q, e, i, om, w, tp, ep, Q.GMSUN)
        s0 = np.r_[rr + ps, vv + vs]
        if not np.isfinite(s0).all(): continue
        s1 = Q.propagate(s0[None], np.array([ep]), Q.JD0)[0]
        if not np.isfinite(s1).all(): continue
        X.append(s1); names.append(f'{k}#{c}'); objs.append(k); kept += 1
    print(k, kept, 'of', len(draws))
np.savez('data/clones_fixed.npz', names=np.array(names), obj=np.array(objs), states=np.array(X), jd0=Q.JD0)
