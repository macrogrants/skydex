"""How many FASHI DR2 lines have a red galaxy at the OH redshift, and how many would by chance.
Needs two downloads (see README):  python match_red_hosts.py fashi2.csv red_hosts.csv
red_hosts.csv: DESI DR1 and SDSS galaxies at redshift 0.170-0.279 with an AllWISE source within 5 arcsec that has W1-W2 > 0.36, W2-W3 > 3.3,
W4 < 8 and W4 signal-to-noise of at least 3; columns ra, dec, z, w12 (W1-W2), w23 (W2-W3), w4mpro."""
import sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
C, OH = 299792.458, 1667.35903
def xyz(r, d): r, d = np.radians(r), np.radians(d); return np.c_[np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)]
def chord(arcsec): return 2*np.sin(np.radians(arcsec/3600)/2)
f = pd.read_csv(sys.argv[1], usecols=['name', 'ra', 'dec', 'freq']); f['z'] = OH/f.freq-1; f = f[f.z.between(.15, .30)].reset_index(drop=True)
g = pd.read_csv(sys.argv[2], usecols=['ra', 'dec', 'z', 'w12', 'w23', 'w4mpro'])
T, G, zf, zg = cKDTree(xyz(f.ra, f.dec)), xyz(g.ra, g.dec), f.z.values, g.z.values
strict = ((g.w23 > 3.54) & (g.w4mpro < 6.98)).values; rng = np.random.default_rng(77)
def match(G, keep, sep, dv):
    out = set()
    for i, near in zip(np.flatnonzero(keep), T.query_ball_point(G[keep], chord(sep))):
        out |= {j for j in near if abs(zf[j]-zg[i])/(1+zg[i])*C < dv}
    return out
def shift(G):                                                          # every galaxy moved 0.1 to 1.5 degrees in one common direction
    r, t = np.radians(rng.uniform(.1, 1.5)), rng.uniform(0, 2*np.pi)
    e = np.c_[-G[:, 1], G[:, 0], 0*G[:, 0]]; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.cross(G, e)
    q = G+np.tan(r)*(np.cos(t)*e+np.sin(t)*n); return q/np.linalg.norm(q, axis=1)[:, None]
for label, keep in (('strict cut', strict), ('loose cut', np.ones(len(g), bool)), ('loose but not strict', ~strict)):
    real = match(G, keep, 75, 400); fake = [len(match(shift(G), keep, 75, 400)) for _ in range(200)]
    print(f'{label}: {keep.sum()} galaxies, {len(real)} lines matched, by chance {np.mean(fake):.2f} (largest of 200: {max(fake)})')
    print('   ', ', '.join(sorted(f.name[j] for j in real)))
