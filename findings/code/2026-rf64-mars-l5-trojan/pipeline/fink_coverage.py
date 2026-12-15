"""Was the predicted path of 2026 RF64 inside fields Rubin observed? For each night, a 0.5-degree cone
around the predicted position (X05, Horizons), over the whole night: any alert at all means the field
was observed that night. usage: fink_coverage.py start stop out.json"""
import sys, json, time, urllib.request, urllib.parse, numpy as np, requests
START, STOP, OUT = sys.argv[1:4]
q = dict(format='text', COMMAND="'DES=2026 RF64;'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'X05'",
         QUANTITIES="'1,9,36'", CSV_FORMAT='YES', ANG_FORMAT='DEG', CAL_FORMAT='JD', START_TIME="'%s 04:00'" % START, STOP_TIME="'%s 04:00'" % STOP, STEP_SIZE="'1 d'")
t = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=180).read().decode()
rows = [[x.strip() for x in l.split(',')] for l in t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().splitlines()]
res = []
for r in rows:
    jd = float(r[0]); mjd = jd - 2400000.5
    body = {"ra": float(r[3]), "dec": float(r[4]), "radius": 1800, "startdate": mjd - 0.2, "window": 0.55, "output-format": "json", "n": 100}
    js = None
    for k in range(4):
        try: js = requests.post("https://api.lsst.fink-portal.org/api/v1/conesearch", json=body, timeout=120).json(); break
        except Exception: time.sleep(5)
    n = len(js) if isinstance(js, list) else -1
    near = None
    if n > 0:
        d = [np.hypot((a['r:ra'] - float(r[3])) * np.cos(np.radians(float(r[4]))), a['r:dec'] - float(r[4])) * 3600 for a in js]
        near = float(min(d))
    res.append(dict(mjd=mjd, ra=float(r[3]), dec=float(r[4]), mag=r[5], n_alerts_in_30arcmin=n, nearest_arcsec=near))
    if n: print('%.1f dec %+.1f V %s  alerts within 30\': %d  nearest %.0f"' % (mjd, float(r[4]), r[5], n, near or -1), flush=True)
    time.sleep(0.05)
json.dump(res, open(OUT, 'w'), indent=1)
print('nights', len(res), 'with any alert within 30 arcmin', sum(1 for x in res if x['n_alerts_in_30arcmin'] > 0))
