import sys, json, time, numpy as np, requests
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import nbfit
from tnolib import core
packed, fitname, t1, t2, rad = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
F = json.load(open(f'./work/fit_{packed}.json'))[fitname]
x = np.array(F['state']); jd0 = F['jd0']; cov = np.array(F['cov'])
rng = np.random.default_rng(5); C = np.vstack([x, rng.multivariate_normal(x, cov, 50)])
grid = np.concatenate([d + np.array([0.0, 0.1, 0.2, 0.3, 0.4]) for d in np.arange(t1, t2)])
jd = grid + 2400000.5
E, _ = core.earth_bary(jd)
P = nbfit.positions(C, jd0, jd); V = P - E[None]
ra = np.degrees(np.arctan2(V[..., 1], V[..., 0])) % 360; dec = np.degrees(np.arcsin(V[..., 2] / np.linalg.norm(V, axis=-1)))
# skip daytime/solar conjunction: elongation < 60 deg
S, _ = core.sun_bary(jd); su = S - E; ob = P[0] - E
elong = np.degrees(np.arccos(np.sum(su * ob, 1) / np.linalg.norm(su, axis=1) / np.linalg.norm(ob, axis=1)))
spread = np.max(np.hypot((((ra[1:] - ra[0] + 180) % 360) - 180) * np.cos(np.radians(dec[0])), dec[1:] - dec[0]), axis=0) * 3600
hits = []; nq = 0
for k, g in enumerate(grid):
    if elong[k] < 60: continue
    r = rad + 3 * spread[k]
    body = {"ra": float(ra[0, k]), "dec": float(dec[0, k]), "radius": float(r), "startdate": float(g - 0.05), "window": 0.1, "output-format": "json", "n": 100}
    resp = None
    for tr in range(4):
        try:
            resp = requests.post("https://api.lsst.fink-portal.org/api/v1/conesearch", json=body, timeout=90); break
        except Exception: time.sleep(5)
    nq += 1
    try: js = resp.json()
    except Exception: print(g, 'bad', None if resp is None else resp.text[:100], flush=True); continue
    if isinstance(js, dict): print(g, 'err', str(js)[:150], flush=True); continue
    if js:
        print(f'MJD {g:.2f} pred {ra[0,k]:.5f} {dec[0,k]:.5f} r={r:.0f}" n={len(js)}', flush=True)
        for a in js: hits.append(dict(pred_mjd=g, pred_ra=float(ra[0,k]), pred_dec=float(dec[0,k]), **a))
    time.sleep(0.2)
json.dump(hits, open(f'./work/runs/fink2_{packed}_{fitname}_{int(t1)}_{int(t2)}.json', 'w'))
print('done queries', nq, 'hits', len(hits), flush=True)
