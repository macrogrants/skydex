"""Search the MPC Isolated Tracklet File for observations near the predicted path of 2025 NM236 (2012-01-01 to 2026-12-16).
Coarse filter: within 1 deg of the daily geocentric ephemeris; exact: topocentric prediction at the observation time, keep < 60".
Usage: itf_search.py fits/fit.json itf.txt.gz out.json"""
import sys, os, gzip, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbfit
from tnolib import core
from astropy.time import Time
f = json.load(open(sys.argv[1])); x = np.array(f['state']); jd0 = f['jd0']
days = np.arange(Time('2012-01-01').jd, Time('2026-12-17').jd, 1.0)
jt = Time(days, format='jd', scale='utc').tdb.jd; R, _ = core.earth_bary(jt)
ra, dec, _ = nbfit.predict(x, jd0, jt, R); ra, dec = np.degrees(ra[0]), np.degrees(dec[0])
cand = []
for ln in gzip.open(sys.argv[2], 'rt', errors='replace'):
    if len(ln) < 80 or ln[14] in 'sRrSVvX': continue
    try:
        y, mo, dd = int(ln[15:19]), int(ln[20:22]), float(ln[23:32])
        if y < 2012: continue
        h, m, s = float(ln[32:34]), float(ln[35:37]), float(ln[38:44])
        sg = -1 if ln[44] == '-' else 1; dg, dm, ds = float(ln[45:47]), float(ln[48:50]), float(ln[51:56])
    except ValueError: continue
    jd = Time(f'{y:04d}-{mo:02d}-01').jd + dd - 1
    k = int(round(jd - days[0]))
    if k < 0 or k >= len(days): continue
    r_ = 15 * (h + m / 60 + s / 3600); d_ = sg * (dg + dm / 60 + ds / 3600)
    if abs(d_ - dec[k]) < 1.0 and abs(((r_ - ra[k] + 180) % 360 - 180) * np.cos(np.radians(d_))) < 1.0:
        cand.append(dict(line=ln.rstrip('\n'), jd=jd, ra=r_, dec=d_, stn=ln[77:80]))
print('coarse', len(cand), flush=True)
out = []
for c in cand:
    ju = np.array([c['jd']]); jtt = Time(ju, format='jd', scale='utc').tdb.jd
    try: Ro = core.observer_bary(c['stn'], ju, jtt)[0]
    except Exception: Ro = core.earth_bary(jtt)[0]
    pr, pd, _ = nbfit.predict(x, jd0, jtt, Ro)
    sep = core.sky_sep(pr[0, 0], pd[0, 0], np.radians(c['ra']), np.radians(c['dec'])) / core.ARCSEC
    c['sep_arcsec'] = float(sep)
    if sep < 60: out.append(c)
json.dump(dict(coarse=len(cand), close=out), open(sys.argv[3], 'w'), indent=1)
print('within 60":', len(out)); [print(round(c['sep_arcsec'], 2), c['line']) for c in sorted(out, key=lambda c: c['sep_arcsec'])[:20]]
