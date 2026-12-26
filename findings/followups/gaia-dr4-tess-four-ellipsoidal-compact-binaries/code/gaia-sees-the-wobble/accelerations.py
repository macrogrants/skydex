"""accelerations.py: do weak DR4 accelerations of short-period pairs survive once the known orbit is in the model?
Reads pairs.csv (60 pairs drawn at random, 20 with strong accelerations; orbits from Gaia DR4) and a folder with one Gaia DR4 EPOCH_ASTROMETRY file per star
(<source_id>.parquet, not attached: 8 MB; from the Gaia archive). Writes accelerations.csv.
uv run --with numpy,pyarrow python accelerations.py <folder>"""
import csv, os, sys
import numpy as np, pyarrow.parquet as pq
H = os.path.dirname(os.path.abspath(__file__)) + '/'; rng = np.random.default_rng(20261224)
def load(path):
    o = []
    for k, r in enumerate(pq.read_table(path).to_pylist()):
        pf = r['parallax_factor_al']
        if pf is None or not np.isfinite(pf): continue
        n = len(r['centroid_pos_al']); u = r['used_by_agis_al'] or [True]*n; b = (r['obs_time_bary_corr'] or 0)*1e-9/86400; x = []
        for j in range(n):
            w, e, t = r['centroid_pos_al'][j], r['centroid_pos_error_al'][j], r['obs_time_tcb'][j]
            if (n == 10 and j == 0) or not u[j] or w is None or e is None or t is None or not np.isfinite(w) or not np.isfinite(e): continue
            x.append((k, t/86400e9/365.25 - 7.5, t/86400e9 - 7.5*365.25 + b, np.radians(r['scan_pos_angle'][j]), pf, w, e))
        if len(x) < 3: continue
        x = np.array(x); m = np.median(x[:, 5]); o.append(x[abs(x[:, 5] - m) < max(5*1.4826*np.median(abs(x[:, 5] - m)), .3)])
    d = np.vstack(o); X = straight(d); r = abs(d[:, 5] - X@np.linalg.lstsq(X, d[:, 5], rcond=None)[0]); return d[r < 8*1.4826*np.median(r)]
def straight(d):                 # position, parallax, proper motion, acceleration, jerk
    s, c, t = np.sin(d[:, 3]), np.cos(d[:, 3]), d[:, 1]; return np.column_stack([s, c, d[:, 4], s*t, c*t, s*t*t/2, c*t*t/2, s*t**3/6, c*t**3/6])
def orbit(d, P, e, Tp):          # Keplerian orbit: four free linear numbers, everything else from the velocities
    M = 2*np.pi*(d[:, 2] - Tp)/P; E = M + e*np.sin(M)
    for _ in range(60): E = E - (E - e*np.sin(E) - M)/(1 - e*np.cos(E))
    x, y = np.cos(E) - e, np.sqrt(1 - e*e)*np.sin(E); s, c = np.sin(d[:, 3]), np.cos(d[:, 3]); return np.column_stack([c*x, c*y, s*x, s*y])
def significance(d, more):       # larger of the two significances (acceleration, jerk), as DR4 defines it (Arenou et al. 2026)
    X = straight(d); X = X if more is None else np.column_stack([X, more]); y, e = d[:, 5], d[:, 6]; dof = len(y) - X.shape[1]
    f = lambda j: (lambda W: (((y - X@np.linalg.lstsq(X*W[:, None], y*W, rcond=None)[0])*W)**2).sum())(1/np.hypot(e, j))
    lo, hi = 0., 20.
    if f(0.) > dof:
        for _ in range(45): m = (lo + hi)/2; lo, hi = (m, hi) if f(m) > dof else (lo, m)
    else: hi = 0.
    W = 1/np.hypot(e, hi); A = X*W[:, None]; C = np.linalg.pinv(A.T@A); p = C@(A.T@(y*W)); return max(float(np.sqrt(p[k]@np.linalg.solve(C[np.ix_(k, k)], p[k]))) for k in ([5, 6], [7, 8]))
def per_visit(d):
    o = []
    for k in np.unique(d[:, 0]):
        m = d[d[:, 0] == k]
        if len(m) < 2: continue
        w = 1/m[:, 6]**2; a = (m*w[:, None]).sum(0)/w.sum(); a[6] = max(w.sum()**-.5, m[:, 5].std(ddof=1)/len(m)**.5, .02); o.append(a)
    return np.array(o)
OUT = []
for r in csv.DictReader(open(H + 'pairs.csv')):
    P, e, Tp = float(r['period_d']), float(r['eccentricity']), float(r['t_periastron']); d = load(f"{sys.argv[1]}/{r['source_id']}.parquet"); v = per_visit(d)
    wrong = [P*k for k in rng.uniform(.6, 1.6, 12) if abs(k - 1) > .05]
    z = [significance(q, m) for q in (d, v) for m in (None, orbit(q, P, e, Tp))] + [float(np.median([significance(d, orbit(d, p, 0., Tp)) for p in wrong]))]
    OUT.append(dict(source_id=r['source_id'], group=r['group'], period_d=r['period_d'], dr4=round(float(r['dr4_significance']), 1), without_orbit=round(z[0], 1), with_orbit=round(z[1], 1), wrong_period=round(z[4], 1), per_visit_without_orbit=round(z[2], 1), per_visit_with_orbit=round(z[3], 1))); print(OUT[-1], flush=True)
with open(H + 'accelerations.csv', 'w', newline='') as f: w = csv.DictWriter(f, list(OUT[0])); w.writeheader(); w.writerows(OUT)
for g in ('weak', 'strong'):
    A = {k: np.array([o[k] for o in OUT if o['group'] == g]) for k in OUT[0] if k not in ('source_id', 'group', 'period_d')}; P = [float(o['period_d']) for o in OUT if o['group'] == g]
    print(g, len(P), 'pairs, periods %.1f to %.1f d (median %.1f); above 5 sigma: ' % (min(P), max(P), np.median(P)) + ', '.join('%s %d' % (k, (x > 5).sum()) for k, x in A.items()) + '; above 3 sigma with orbit %d' % (A['with_orbit'] > 3).sum())
