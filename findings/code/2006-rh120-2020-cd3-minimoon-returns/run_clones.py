import os, sys, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim2 import *
name, direction, N, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
covel = load_covel(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covel.txt'))[name]
covs = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cov.txt')):
    f = line.rstrip('\n').split('|'); covs[f[0]] = (f[1].split(','), np.array([[float(x) for x in r.split(',')] for r in f[2].split(';')]))
labels, Cm = covs[name]
assert labels == covel['labels']
nom = np.array(covel['el'] + [0.0] * (len(labels) - 6))
objs = {o['des']: o for o in load_orbits(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'orbits.txt'))}
if 'A1' in labels: nom[labels.index('A1')] = objs[name]['A1']  # nominal A1 (cov-epoch fit uses same model)
rng = np.random.default_rng(seed)
draws = np.vstack([nom, rng.multivariate_normal(nom, Cm, size=N, method='eigh')])
ep = covel['epoch']
items = []
for d in draws:
    st = kep2cart(*d[:6], ep)
    beta = d[labels.index('A1')] / GMS if 'A1' in labels else 0.0
    items.append((ep, st, beta))
jd_end = 2415020.5 if direction < 0 else 2524593.5
t0 = time.time()
JD, R, En, ANG = run_multi(items, direction, jd_end)
caps = captures_from(JD, R, En, ANG)
tag = name.replace(' ', '_')
pickle.dump(dict(des=name, caps=caps, draws=draws, labels=labels), open(f'out/cl_{tag}_{direction}.pkl', 'wb'))
print(name, direction, time.time() - t0, file=sys.stderr)
