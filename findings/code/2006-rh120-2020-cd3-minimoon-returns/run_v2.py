import os, sys, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim2 import *
objs = {o['des']: o for o in load_orbits(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'orbits.txt'))}
cov = load_covel(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covel.txt'))
grp, ngrp, direction = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
names = sorted(cov)[grp::ngrp]
items = [(cov[n]['epoch'], kep2cart(*cov[n]['el'], cov[n]['epoch']), objs[n]['A1'] / GMS) for n in names]
jd_end = 2415020.5 if direction < 0 else 2524593.5
t0 = time.time()
JD, R, En, ANG = run_multi(items, direction, jd_end)
caps = captures_from(JD, R, En, ANG)
pickle.dump(dict(des=names, caps=caps), open(f'out/v2_{grp}_{direction}.pkl', 'wb'))
print(grp, direction, time.time() - t0, file=sys.stderr)
