#!/usr/bin/env python3
"""manynights.py samples.npz out.json night1 night2 [night3 ...]: does one orbit run through the positions of several nights?

Each night is a file with positions that stay on the server: a JSON list as sidefield.look() writes it ([UTC, RA, Dec, error
along the motion, error across it, position angle of the motion (rad), ...]) or positions.py's csv (obsTime, ra, dec, rmsRA, rmsDec, rmsCorr).
The orbit (Sun, Earth, Moon, light time, observer on the turning Earth) starts from several of the orbits in samples.npz and is
fitted to all positions with their errors (stated in arcsec, in the files). Every night's stars may be off by SYS arcsec as a whole.
Prints chi-square, its probability, the rest of every position in arcsec along and across, elements, distances, closest approach. No sky positions.
out.json gets the orbit (p, covariance, heliocentric state). NEA_POSITIONS as for the first night (onenight.py)."""
import csv, json, sys
import numpy as np
from astropy.time import Time
from scipy.stats import chi2
import trackcheck as tc, twonights as tw

SYS = 0.10
P = np.load(sys.argv[1]); assert abs(float(P["T0"]) - tw.T0) < 1e-6, "wrong NEA_POSITIONS"
T, X, V, G = [], [], [], []
for n, f in enumerate(sys.argv[3:]):
    if f.endswith(".csv"):
        R = [(r["obsTime"].rstrip("Z"), float(r["ra"]), float(r["dec"]), float(r["rmsRA"]), float(r["rmsDec"]), float(r["rmsCorr"])) for r in csv.DictReader(open(f))]; C = [np.array([[a * a, k * a * b], [k * a * b, b * b]]) for *_, a, b, k in R]
    else:
        R = json.load(open(f)); C = [np.array([[(a * np.sin(p)) ** 2 + (b * np.cos(p)) ** 2, (a * a - b * b) * np.sin(p) * np.cos(p)]] * 2) for _, _, _, a, b, p, *_ in R]
        for c, (_, _, _, a, b, p, *_) in zip(C, R):
            c[1] = [(a * a - b * b) * np.sin(p) * np.cos(p), (a * np.cos(p)) ** 2 + (b * np.sin(p)) ** 2]
    T += [r[0] for r in R]; X += [r[1:3] for r in R]; V += C; G += [n] * len(R)
t = Time(T, scale="utc"); m, X, G = t.mjd, np.array(X), np.array(G); N = len(T); S = np.zeros((2 * N, 2 * N))
for i in range(N):
    S[2 * i:2 * i + 2, 2 * i:2 * i + 2] = V[i]
    for j in np.flatnonzero(G == G[i]):
        S[2 * i, 2 * j] += SYS ** 2; S[2 * i + 1, 2 * j + 1] += SYS ** 2
W = np.linalg.cholesky(np.linalg.inv(S)).T; tdb, ob = tw.observer(m)


def rest(p):
    ra, de = tw.predict(p, tdb, ob); return np.column_stack([((X[:, 0] - ra + 180) % 360 - 180) * np.cos(np.radians(X[:, 1])), X[:, 1] - de]) * 3600


f = lambda p: W @ rest(p).ravel(); start = P["p"][:: max(len(P["p"]) // 200, 1)]; cost = np.array([(f(p) ** 2).sum() for p in start]); best = None
for k in np.argsort(cost)[:6]:
    q = tw.solve(f, start[k], max_nfev=80)
    if best is None or q.cost < best.cost:
        best = q
p, C = best.x, np.linalg.inv(best.jac.T @ best.jac); D = rest(p); x2, dof = 2 * best.cost, 2 * N - 6; e = tw.elements(p); rng = np.random.default_rng(2); Q = rng.multivariate_normal(p, C, 300, method="cholesky"); E = [tw.elements(q) for q in Q]; res = []
for n in range(G.max() + 1):
    k = np.flatnonzero(G == n); ra, de = tw.predict(p, tdb[k], ob[k]); a, d = tc.gnomonic(ra, de, ra[0], de[0]); pa = np.arctan2(a[-1] - a[0], d[-1] - d[0]); s, c = np.sin(pa), np.cos(pa)
    res.append(dict(positions=len(k), along=np.round(D[k, 0] * s + D[k, 1] * c, 2).tolist(), across=np.round(D[k, 0] * c - D[k, 1] * s, 2).tolist()))
import orbitreport as orp
y0 = tw.state(p); helio = y0 - np.r_[tw.NEAR[0](tw.T0), tw.NEAR[0](tw.T0, 1)]; k0 = orp.kepler(p); c0 = orp.closest(p); cs = [orp.closest(q) for q in Q[:20]]
out = dict(nights=int(G.max() + 1), positions=N, chi2=round(x2, 1), dof=dof, probability=float(f"{chi2.sf(x2, dof):.2g}"), start_chi2_best=round(float(cost.min()), 1), rest=res,
           elements={k: [round(float(k0[k]), 5), round(float(np.std([orp.kepler(q)[k] for q in Q[:100]])), 5)] for k in ("a", "e", "i", "q", "Q", "period_yr")}, distance_at_T0=[round(float(p[4]), 5), round(float(np.sqrt(C[4, 4])), 5)],
           closest=dict(tdb=Time(c0[0], format="jd", scale="tdb").iso[:16], au=round(c0[1], 5), error=round(float(np.std([c[1] for c in cs])), 5), moon_distances=round(c0[1] / 0.00256955, 1)), moid_au=round(orp.moid(p), 5))
json.dump(dict(T0=float(tw.T0), p=p.tolist(), C=C.tolist(), helio=helio.tolist()), open(sys.argv[2], "w")); print(json.dumps(out))
