"""Search Rubin alerts (Fink LSST conesearch) along the JPL Horizons predicted path of an object as seen
from Rubin (site X05). Cone radius per 0.1-day window = motion over the window x 0.6 + 10" + 3-sigma
ephemeris uncertainty (Horizons quantity 36). Returned alerts are then compared with Horizons
predictions at their own times.  usage: fink_rf64.py DES start stop out.json"""
import sys, json, time, urllib.request, urllib.parse, numpy as np, requests
DES, START, STOP, OUT = sys.argv[1:5]
def horizons(params):
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(params)
    for k in range(6):
        try: return urllib.request.urlopen(url, timeout=180).read().decode()
        except Exception as ex: print('retry', ex, flush=True); time.sleep(5 + 5 * k)
def eph(start, stop, step=None, tlist=None):
    q = dict(format='text', COMMAND="'DES=%s;'" % DES, OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'X05'",
             QUANTITIES="'1,3,9,36'", CSV_FORMAT='YES', ANG_FORMAT='DEG', EXTRA_PREC='YES', TIME_DIGITS='FRACSEC', CAL_FORMAT='JD')
    if tlist is not None:
        q['TLIST'] = ' '.join('%.7f' % t for t in tlist); q['TLIST_TYPE'] = 'MJD'; q['TIME_TYPE'] = 'UT'
    else:
        q.update(START_TIME="'%s'" % start, STOP_TIME="'%s'" % stop, STEP_SIZE="'%s'" % step)
    t = horizons(q)
    rows = [l.split(',') for l in t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().splitlines()]
    # JD, sol, lun, RA, DEC, dRA*cosD ("/h), dDEC ("/h), APmag, S-brt, RA_3sig, DEC_3sig, ...
    out = []
    for r in rows:
        r = [x.strip() for x in r]
        out.append(dict(jd=float(r[0]), ra=float(r[3]), dec=float(r[4]), dra=float(r[5]), ddec=float(r[6]),
                        mag=float(r[7]) if r[7] not in ('n.a.', '') else 99, s3ra=float(r[9]), s3dec=float(r[10])))
    return out
E = eph(START, STOP, '72 m')
print('ephemeris rows', len(E), flush=True)
hits = []; nq = 0; nempty = 0; nerr = 0
for e in E:
    mjd = e['jd'] - 2400000.5; frac = mjd - np.floor(mjd)
    if not (frac >= 0.95 or frac <= 0.45): continue  # Chilean night, roughly 23h-11h UT
    W = 0.05
    rate = np.hypot(e['dra'], e['ddec']) * 24  # "/day
    r = rate * W * 0.6 + 10 + max(e['s3ra'], e['s3dec'])
    body = {"ra": e['ra'], "dec": e['dec'], "radius": float(min(r, 1800)), "startdate": float(mjd - W / 2), "window": W, "output-format": "json", "n": 100}
    js = None
    for tr in range(4):
        try: js = requests.post("https://api.lsst.fink-portal.org/api/v1/conesearch", json=body, timeout=120).json(); break
        except Exception: time.sleep(5)
    nq += 1
    if js is None or isinstance(js, dict): nerr += 1; print('ERR', mjd, str(js)[:100], flush=True); continue
    if not js: nempty += 1; continue
    print('MJD %.3f r=%.0f" n=%d mag=%.1f' % (mjd, r, len(js), e['mag']), flush=True)
    for a in js:
        hits.append({k: a.get(k) for k in ('r:diaSourceId', 'r:ra', 'r:dec', 'r:midpointMjdTai', 'r:band', 'r:psfFlux', 'r:psfFluxErr', 'r:snr',
                                           'r:reliability', 'r:ssObjectId', 'r:trailLength', 'r:trailAngle', 'r:diaObjectId', 'f:is_sso', 'r:visit', 'r:detector')})
    time.sleep(0.05)
print('queries', nq, 'empty', nempty, 'errors', nerr, 'alerts', len(hits), flush=True)
res = []
if hits:
    uniq = {h['r:diaSourceId']: h for h in hits}; hits = list(uniq.values())
    tl = [h['r:midpointMjdTai'] - 37.0 / 86400 for h in hits]  # TAI -> UTC (37 s in 2026)
    P = []
    for k in range(0, len(tl), 50): P += eph(None, None, tlist=tl[k:k + 50])
    for h, p in zip(hits, P):
        dra = ((h['r:ra'] - p['ra'] + 180) % 360 - 180) * np.cos(np.radians(p['dec'])) * 3600; ddec = (h['r:dec'] - p['dec']) * 3600
        res.append(dict(h, pred_ra=p['ra'], pred_dec=p['dec'], dra=dra, ddec=ddec, sep=float(np.hypot(dra, ddec)), s3=max(p['s3ra'], p['s3dec']), pred_mag=p['mag']))
    res.sort(key=lambda z: z['sep'])
json.dump(dict(queries=nq, empty=nempty, errors=nerr, alerts=res), open(OUT, 'w'), indent=1)
for z in res[:25]:
    print('%.5f %s sep %8.1f" (3sig %5.1f") dra %7.1f ddec %7.1f snr %s rel %s flux %s ss %s trail %s pmag %.1f' % (
        z['r:midpointMjdTai'], z['r:band'], z['sep'], z['s3'], z['dra'], z['ddec'], z['r:snr'], z['r:reliability'], z['r:psfFlux'], z['r:ssObjectId'], z['r:trailLength'], z['pred_mag']))
