"""Find Legacy Surveys DR10 DECam CCD exposures that cover the predicted pre-2022 path of 2025 NM236.
Step 1: query the viewer's exposures list at the predicted position for each night (elongation > 60 deg),
keep CCDs observed within 1 day of that night. Step 2: re-query at the position predicted for each kept
exposure's own time and keep the CCDs listed there for that exposure.
Usage: ls_exposures.py fits/2025_NM236.json start end out.json"""
import sys, os, re, json, time, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbfit
from tnolib import core
from astropy.time import Time
f = json.load(open(sys.argv[1])); x = np.array(f['state']); jd0 = f['jd0']
URL = 'https://www.legacysurvey.org/viewer/exposures/'
def pred(jd_utc, code='W84'):
    jd_utc = np.atleast_1d(np.asarray(jd_utc, float)); jt = Time(jd_utc, format='jd', scale='utc').tdb.jd
    R = core.observer_bary(code, jd_utc, jt)[0]; ra, dec, d = nbfit.predict(x, jd0, jt, R)
    sun, _ = core.sun_bary(jt); v = sun - R
    el = np.degrees(np.arccos(np.sum(v * (np.stack([np.cos(dec[0]) * np.cos(ra[0]), np.cos(dec[0]) * np.sin(ra[0]), np.sin(dec[0])], 1)), 1) / np.linalg.norm(v, axis=1)))
    return np.degrees(ra[0]), np.degrees(dec[0]), el
pat = re.compile(r'decam (\w) (\d+) (\w+)</a>, ([\d.]+) sec.*?\((decam/[^\s]+) \[(\d+)\]\).*?MJD ([\d.]+)\).*?proposal id ([^)<]+)', re.S)
def query(ra, dec):
    for k in range(5):
        try:
            r = requests.get(URL, params={'ra': f'{ra:.5f}', 'dec': f'{dec:.5f}', 'layer': 'ls-dr10', 'size': 10}, timeout=120)
            if r.status_code == 200: break
        except requests.RequestException: pass
        time.sleep(3 * (k + 1))
    else: return None
    out = []
    for blk in r.text.split('<tr>')[1:]:
        m = pat.search(blk)
        if m: out.append(dict(band=m.group(1), expnum=int(m.group(2)), ccd=m.group(3), exptime=float(m.group(4)), file=m.group(5), hdu=int(m.group(6)), mjd=float(m.group(7)), propid=m.group(8).strip()))
    return out
nights = np.arange(Time(sys.argv[2]).jd, Time(sys.argv[3]).jd, 1.0) + 0.5   # 00 UT ~ evening/midnight in Chile
ra, dec, el = pred(nights)
sel = np.where(el > 60)[0]
print('nights', len(sel), flush=True)
def step1(k):
    res = query(ra[k], dec[k]); mjd = nights[k] - 2400000.5
    return k, None if res is None else [c for c in res if abs(c['mjd'] - mjd) < 1.0]
cands = {}; fails = []
with ThreadPoolExecutor(3) as ex:
    for n, (k, res) in enumerate(ex.map(step1, sel)):
        if res is None: fails.append(float(nights[k])); continue
        for c in res: cands[(c['expnum'], c['ccd'])] = c
        if n % 100 == 0: print(n, Time(nights[k], format='jd').iso[:10], len(cands), flush=True)
print('step1 candidates', len(cands), 'failed nights', len(fails), flush=True)
exps = {}
for (e, c), v in cands.items(): exps.setdefault(e, v)
final = []
for e, v in sorted(exps.items()):
    jd = v['mjd'] + 2400000.5 + v['exptime'] / 2 / 86400
    pr, pd, _ = pred(jd)
    res = query(pr[0], pd[0]) or []
    for c in res:
        if c['expnum'] == e:
            c['pred_ra'] = float(pr[0]); c['pred_dec'] = float(pd[0]); c['jd_mid_utc'] = jd; final.append(c)
json.dump(dict(final=final, step1=[dict(k=list(k), **v) for k, v in cands.items()], failed_nights=fails), open(sys.argv[4], 'w'), indent=1)
print('covering CCDs', len(final))
for c in final: print(Time(c['jd_mid_utc'], format='jd').iso[:19], c['band'], c['expnum'], c['ccd'], c['exptime'], c['propid'], f"{c['pred_ra']:.5f} {c['pred_dec']:.5f}")
