import os, sys, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim2 import *
name, N, jd_end = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
A2s = [float(x) for x in sys.argv[4].split(',')]
covel = load_covel(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covel.txt'))[name]
covs = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cov.txt')):
    f = line.rstrip('\n').split('|'); covs[f[0]] = (f[1].split(','), np.array([[float(x) for x in r.split(',')] for r in f[2].split(';')]))
labels, Cm = covs[name]
o = {q['des']: q for q in load_orbits(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'orbits.txt'))}[name]
nom = np.array(covel['el'] + [o['A1'] if l == 'A1' else 0.0 for l in labels[6:]])
draws = np.vstack([nom, np.random.default_rng(11).multivariate_normal(nom, Cm, size=N, method='eigh')])
ep = covel['epoch']; items = []; tags = []
for A2 in A2s:
    for k, dd in enumerate(draws):
        items.append((ep, kep2cart(*dd[:6], ep), dd[labels.index('A1')] / GMS if 'A1' in labels else 0.0, A2)); tags.append((A2, k))
t0 = time.time()
JD, R, En, ANG = run_multi(items, 1, jd_end)
win = JD > jd_end - 4000
rmin = np.nanmin(R[win], axis=0)
caps = captures_from(JD, R, En, ANG)
pickle.dump(dict(des=name, caps=caps, tags=tags, rmin=rmin), open(f'out/a2fine_{name.replace(" ","_")}.pkl', 'wb'))
print(name, time.time() - t0, file=sys.stderr)
