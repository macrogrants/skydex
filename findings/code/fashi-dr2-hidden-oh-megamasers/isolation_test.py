"""Would the lines, read as hydrogen, be unusually far from other galaxies?  Writes the DESI rows and the "matched" rows of isolation.csv.
Needs two public catalogues (see README):  python isolation_test.py fashi2.csv desi_dwarfs_y1_catalog.fits
The candidates were chosen to have no catalogued galaxy at the hydrogen velocity inside 90 arcsec. "matched" therefore drops every
comparison line that has such a DESI dwarf galaxy; "all" keeps them.  Run: uv run --with numpy,pandas,scipy,astropy python isolation_test.py ..."""
import sys
import numpy as np, pandas as pd
from astropy.io import fits
from scipy.spatial import cKDTree
from scipy.stats import chi2
C = 299792.458
def xyz(r, d): r, d = np.radians(r), np.radians(d); return np.c_[np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)]
def fisher(p): return chi2.sf(-2*np.log(p).sum(), 2*len(p))
f = pd.read_csv(sys.argv[1], usecols=['name', 'ra', 'dec', 'v_opt']); X, v = xyz(f.ra.values, f.dec.values), f.v_opt.values
h = fits.open(sys.argv[2], memmap=True)[1].data; D = xyz(np.array(h['RA'], float), np.array(h['DEC'], float)); cz = np.array(h['Z'], float)*C
tree, r90 = cKDTree(D), 2*np.sin(np.radians(90/3600)/2)
depth = tree.query_ball_point(X, np.radians(.5), return_length=True)                     # DESI dwarfs of any redshift within 0.5 degrees: local coverage
near = tree.query_ball_point(X, r90)
own = {w: np.array([any(abs(cz[k]-v[i]) < w for k in l) for i, l in enumerate(near)]) for w in (300, 500)}   # a DESI dwarf at the line's own velocity
sets = {'candidate': 'J140528.78 J172617.40 J205352.21 J083140.68 J021201.69 J225323.20 J230844.79 J221718.56', 'published megamaser': 'J031336.10 J120545.93 J221559.77 J140929.01 J095548.01'}
out = []
def share(d, d0): return ((d >= d0).sum()+1)/(len(d)+1)                                  # at least as lonely
for w in (300, 500):                                                                     # 1. nearest DESI dwarf within w km/s
    for label, names in sets.items():
        for n in names.split():
            j = np.flatnonzero(f.name.str.startswith(n))[0]; V = v[j]; same = (depth > max(5, .5*depth[j])) & (depth < 2*depth[j]+10)
            far = 2*np.arcsin(np.linalg.norm(X-X[j], axis=1)/2) > np.radians(.5); a = np.flatnonzero((np.abs(v-V) < (300 if V < 15000 else 800)) & same & far)
            if depth[j] < 5 or len(a) < 50: continue
            t = cKDTree(D[np.abs(cz-V) < w]); d0 = t.query(X[j])[0]; da = t.query(X[a])[0]; ok = (da >= r90) & ~own[w][a]
            z = np.flatnonzero((np.abs(v-V) > 3000) & same); dz = t.query(X[z])[0]       # "random places": lines at quite different velocities
            out.append((f'DESI dwarf neighbours, {w} km/s', label, n[:7], d0*max(V, 300)/70, share(da, d0), share(da[ok], d0), share(dz[dz >= r90], d0), len(a), ok.sum()))
o = np.argsort(v); vs, Xo = v[o], X[o]; rng = np.random.default_rng(12)
def nearest(i):                                                                          # 2. nearest other FASHI line within 400 km/s, Mpc
    a, b = np.searchsorted(vs, [v[i]-400, v[i]+400]); d = np.linalg.norm(Xo[a:b]-X[i], axis=1); d = d[d > 1e-7]; return d.min()*max(v[i], 300)/70 if len(d) else 99.
for label, names in sets.items():
    for n in names.split():
        j = np.flatnonzero(f.name.str.startswith(n))[0]; V = v[j]; ang = np.linalg.norm(X-X[j], axis=1); R = 8
        while True:                                                                      # comparison lines at the same velocity, from 8 degrees outwards until there are 200
            k = np.flatnonzero((np.abs(v-V) < (300 if V < 15000 else 1000)) & (ang > 1e-7) & (depth >= 5) & (ang < 2*np.sin(np.radians(R)/2)))
            if len(k) >= 200 or R > 60: break
            R *= 1.3
        k = rng.choice(k, min(1500, len(k)), replace=False); d0 = nearest(j); d = np.array([nearest(i) for i in k]); ok = ~own[300][k]
        out.append(('FASHI neighbours, matched', label, n[:7], d0, share(d, d0), share(d[ok], d0), np.nan, len(k), ok.sum()))
t = pd.DataFrame(out, columns='test set name nearest_mpc p_hydrogen_all p_hydrogen p_random n_all n'.split())
print(t.round(4).to_string(index=False))
for (a, b), x in t.groupby(['test', 'set']): print(f'{a} | {b}: {len(x)} lines, combined chance if hydrogen: all {fisher(x.p_hydrogen_all):.2g}, matched {fisher(x.p_hydrogen):.2g}')
