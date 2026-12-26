"""Second count of the red-galaxy match, separate code, with two kinds of chance test.
python match_second_check.py fashi2.csv red_hosts.csv      (the same two downloads as match_red_hosts.py, see README)
1. The whole galaxy list is turned on the sky by 0.3 to 2 degrees about a random axis, 300 times.
2. All positions stay, but the lines are read with a wrong rest frequency, 4 to 14 MHz away from 1667.359 MHz, 42 times."""
import csv, sys
import numpy as np
from scipy.spatial import cKDTree
C, OH = 299792.458, 1667.35903
def read(path, names):
    with open(path) as f: return [[r[n] for n in names] for r in csv.DictReader(f)]
def vec(r, d): r, d = np.radians(r), np.radians(d); return np.stack([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)], 1)
L = read(sys.argv[1], ('name', 'ra', 'dec', 'freq')); name = [x[0] for x in L]; L = np.array([x[1:] for x in L], float); freq = L[:, 2]; lines = cKDTree(vec(L[:, 0], L[:, 1]))
g = np.array(read(sys.argv[2], ('ra', 'dec', 'z', 'w12', 'w23', 'w4mpro')), float); G = vec(g[:, 0], g[:, 1]); strict = (g[:, 4] > 3.54) & (g[:, 5] < 6.98)
def match(G, z, rest=OH, arcsec=75, kms=400):
    H = lines.query_ball_point(G, 2*np.sin(np.radians(arcsec/3600)/2)); a = np.repeat(np.arange(len(G)), [len(h) for h in H]); b = np.array([j for h in H for j in h], int)
    zz = rest/freq[b]-1; return set(b[np.abs(zz-z[a])/(1+zz)*C < kms])
rng = np.random.default_rng(20261226)
def turn(G):
    ax = rng.normal(size=3); ax /= np.linalg.norm(ax); t = np.radians(rng.uniform(.3, 2.)); return G*np.cos(t)+np.cross(ax, G)*np.sin(t)+np.outer(G@ax, ax)*(1-np.cos(t))
wrong = [s*x for s in (-1, 1) for x in np.arange(4, 14.1, .5)]
for label, k in (('strict cut', strict), ('loose cut', np.ones(len(g), bool)), ('loose but not strict', ~strict)):
    r = match(G[k], g[k, 2]); n = [len(match(turn(G[k]), g[k, 2])) for _ in range(300)]; w = [len(match(G[k], g[k, 2], OH+o)) for o in wrong]
    print(f'{label}: {k.sum()} galaxies, {len(r)} lines matched; turned on the sky {np.mean(n):.2f} (largest {max(n)}); wrong rest frequency {np.mean(w):.2f} (largest {max(w)})\n    '+', '.join(sorted(name[j] for j in r)), flush=True)
