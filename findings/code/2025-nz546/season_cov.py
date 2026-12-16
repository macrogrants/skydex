# Proxy for Rubin coverage of the predicted 2026 path: per night, alerts (any object) within 600" of the predicted position
import sys, os, json, time, numpy as np, requests
os.environ.setdefault('RTP_DATA', './data')
import nbfit
from tnolib import core
F = json.load(open('./work/fit_nz546.json'))['rubin+decam+alert']
x = np.array(F['state']); jd0 = F['jd0']
nights = np.arange(61112.0, 61388.0, 1.0)   # 2026-03-12 .. 2026-12-13
jd = nights + 0.2 + 2400000.5
E, _ = core.earth_bary(jd); P = nbfit.positions(x[None], jd0, jd)[0]; V = P - E
ra = np.degrees(np.arctan2(V[:, 1], V[:, 0])) % 360; dec = np.degrees(np.arcsin(V[:, 2] / np.linalg.norm(V, axis=1)))
S, _ = core.sun_bary(jd); su = S - E
elong = np.degrees(np.arccos(np.sum(su * V, 1) / np.linalg.norm(su, axis=1) / np.linalg.norm(V, axis=1)))
out = []
for k, n in enumerate(nights):
    if elong[k] < 60: continue
    js = None
    for tr in range(3):
        try: js = requests.post('https://api.lsst.fink-portal.org/api/v1/conesearch', json={'ra': float(ra[k]), 'dec': float(dec[k]), 'radius': 600, 'startdate': float(n), 'window': 1.0, 'n': 100, 'output-format': 'json'}, timeout=120).json(); break
        except Exception: time.sleep(3)
    if not isinstance(js, list): continue
    vis = {}
    for a in js:
        # re-predict at the alert time for the separation
        vis.setdefault(a['r:visit'], []).append((a['r:midpointMjdTai'], a['r:ra'], a['r:dec'], a['r:band']))
    for v, L in vis.items():
        t = L[0][0]; pass  # TAI->TDB is +32.184 s; parallax ignored (< 0.3"), fine for 600" cones
        e1, _ = core.earth_bary(np.array([t + 2400000.5 + 32.184 / 86400])); p1 = nbfit.positions(x[None], jd0, np.array([t + 2400000.5 + 32.184 / 86400]))[0] - e1
        r1 = np.degrees(np.arctan2(p1[0, 1], p1[0, 0])) % 360; d1 = np.degrees(np.arcsin(p1[0, 2] / np.linalg.norm(p1[0])))
        seps = [np.hypot((l[1] - r1) * np.cos(np.radians(d1)), l[2] - d1) * 3600 for l in L]
        out.append(dict(night=float(n), visit=v, mjd=t, band=L[0][3], n=len(L), min_sep=float(min(seps))))
    time.sleep(0.15)
json.dump(out, open('./work/season_cov.json', 'w'), indent=0)
for o in sorted(out, key=lambda o: o['mjd']):
    print(f"{o['visit']} {o['mjd']:.4f} {o['band']} n={o['n']:3d} nearest alert to predicted position {o['min_sep']:.0f}\"")
