"""Covariance clones including fitted A1 (radial, via radiation_forces) and A2 (transverse, via a
velocity-proportional drift force with matching da/dt). A3 (out-of-plane) is not modelled."""
import os, sys, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim2 import *
name, direction, N, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
jd_end = float(sys.argv[5]) if len(sys.argv) > 5 else (2415020.5 if direction < 0 else 2524593.5)
covel = load_covel(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covel.txt'))[name]
covs = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cov.txt')):
    f = line.rstrip('\n').split('|'); covs[f[0]] = (f[1].split(','), np.array([[float(x) for x in r.split(',')] for r in f[2].split(';')]))
labels, Cm = covs[name]
o = {q['des']: q for q in load_orbits(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'orbits.txt'))}[name]
ngn = {'A1': o['A1'], 'A2': o['A2'], 'A3': -1.181462801710624E-11 if name == '2006 RH120' else 0.0}
nom = np.array(covel['el'] + [ngn[l] for l in labels[6:]])
draws = np.vstack([nom, np.random.default_rng(seed).multivariate_normal(nom, Cm, size=N, method='eigh')])
ep = covel['epoch']
items = []
for dd in draws:
    beta = dd[labels.index('A1')] / GMS if 'A1' in labels else 0.0
    A2 = dd[labels.index('A2')] if 'A2' in labels else 0.0
    items.append((ep, kep2cart(*dd[:6], ep), beta, A2))
t0 = time.time()
JD, R, En, ANG = run_multi(items, direction, jd_end)
caps = captures_from(JD, R, En, ANG)
pickle.dump(dict(des=name, caps=caps, draws=draws, labels=labels), open(f'out/rx_{name.replace(" ","_")}_{direction}.pkl', 'wb'))
print(name, direction, time.time() - t0, file=sys.stderr)
