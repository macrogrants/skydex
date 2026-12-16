"""Download the DECam CCD images listed by ls_exposures.py (NOIRLab CP images via the Legacy Surveys viewer, gzipped FITS).
Usage: fetch_ccds.py ls/exposures.json ls/ccd"""
import sys, os, json, requests
from concurrent.futures import ThreadPoolExecutor
d = json.load(open(sys.argv[1]))['final']; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def get(c):
    name = f"decam-{c['expnum']}-{c['ccd']}"; p = f"{out}/{name}.fits.gz"
    if os.path.exists(p) and os.path.getsize(p) > 1e6: return name, 'have'
    for k in range(3):
        try:
            r = requests.get(f"https://www.legacysurvey.org/viewer/image-data/ls-dr10/{name}", timeout=300)
            if r.status_code == 200 and r.content[:2] == b'\x1f\x8b': open(p, 'wb').write(r.content); return name, len(r.content)
        except requests.RequestException: pass
    return name, 'fail'
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(get, d))
print(sum(1 for n, s in res if s == 'fail'), 'failed of', len(res))
