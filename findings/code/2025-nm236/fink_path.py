"""Fink/LSST conesearch along the predicted 2026 path of 2025 NM236 (X05 topocentric), one search per night.
Keeps every alert returned within 600" and computes its offset from the prediction at the alert time.
Usage: fink_path.py fits/2025_NM236.json start_iso end_iso out.json"""
import sys, os, json, time, numpy as np, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbfit
from tnolib import core
from astropy.time import Time
f = json.load(open(sys.argv[1])); x = np.array(f['state']); jd0 = f['jd0']
nights = np.arange(Time(sys.argv[2]).jd, Time(sys.argv[3]).jd, 1.0) + 0.5   # ~local midnight at Cerro Pachon is 04-05 UT; window 1 d from 12 UT
def radec(jd_utc):
    jd_utc = np.atleast_1d(jd_utc)
    jt = Time(jd_utc, format='jd', scale='utc').tdb.jd
    R = core.observer_bary('X05', jd_utc, jt)[0]
    ra, dec, _ = nbfit.predict(x, jd0, jt, R)
    return np.degrees(ra[0]), np.degrees(dec[0])
ra_n, dec_n = radec(nights + 0.0)
out = []; cover = []
for k, jd in enumerate(nights):
    mjd = jd - 2400000.5
    body = {'ra': float(ra_n[k]), 'dec': float(dec_n[k]), 'radius': 300, 'startdate': float(mjd - 0.5), 'window': 1.0, 'n': 100, 'output-format': 'json'}
    for _ in range(4):
        try: js = requests.post('https://api.lsst.fink-portal.org/api/v1/conesearch', json=body, timeout=180).json(); break
        except Exception: time.sleep(5)
    else: js = None
    if not isinstance(js, list): cover.append((float(mjd), -1)); print("err", mjd, str(js)[:100], flush=True); continue
    cover.append((float(mjd), len(js)))
    for a in js:
        t = a.get('r:midpointMjdTai') or a.get('r:midPointTai') or a.get('r:mjd')
        if t is None: continue
        jdu = float(t) + 2400000.5 - 37 / 86400
        pr, pd = radec(jdu)
        sep = core.sky_sep(np.radians(pr[0]), np.radians(pd[0]), np.radians(float(a['r:ra'])), np.radians(float(a['r:dec']))) / core.ARCSEC
        a['_pred_ra'] = float(pr[0]); a['_pred_dec'] = float(pd[0]); a['_sep_arcsec'] = float(sep)
        out.append(a)
    if k % 20 == 0: print(Time(jd, format='jd').iso[:10], len(js), flush=True)
json.dump(dict(alerts=out, cover=cover), open(sys.argv[4], 'w'))
seps = sorted(a['_sep_arcsec'] for a in out)
print('alerts', len(out), 'closest', seps[:10])
