"""Download the inputs for the 2026 alert checks (Fink/LSST API, IMCCE SkyBoT) into ./work/fink/.
- FITS cutouts (science, template, difference, with variance and PSF) of diaSource 170631102050336863
- all alerts from the same visit within 15' (conesearch); note that conesearch does not return SSO-associated alerts
- alerts of known asteroids in the same visit (SkyBoT cone at the visit time, then the Fink sso endpoint)
- a control sample of alerts of known distant SSOs (SSoFT: max phase < 2.5 deg, H < 9, >= 4 alerts)
Run from the repository root: python3 findings/code/2025-nz546/fink_fetch.py"""
import os, json, time, requests, pandas as pd
API = 'https://api.lsst.fink-portal.org/api/v1/'; D = './work/fink/'; os.makedirs(D, exist_ok=True)
def post(ep, body, **kw):
    for _ in range(4):
        try: return requests.post(API + ep, json=body, timeout=300, **kw)
        except requests.RequestException: time.sleep(5)
    raise RuntimeError(ep)
DS, VISIT, RA, DEC, MJD = '170631102050336863', 2026070500682, 302.2995259, -27.9672675, 61227.3275748625
for k in ('Science', 'Template', 'Difference'):
    open(f'{D}alert_{k}.fits', 'wb').write(post('cutouts', {'diaSourceId': DS, 'kind': k, 'output-format': 'FITS'}).content)
json.dump(post('conesearch', {'ra': RA, 'dec': DEC, 'radius': 900, 'startdate': 61227.25, 'window': 0.1, 'n': 100, 'output-format': 'json'}).json(), open(f'{D}visit_cone.json', 'w'))
json.dump(post('conesearch', {'ra': RA, 'dec': DEC, 'radius': 5, 'output-format': 'json'}).json(), open(f'{D}samepos.json', 'w'))
jd = MJD + 2400000.5 - 37 / 86400  # TAI -> UTC
sk = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': jd, '-ra': 302.18, '-dec': -27.96, '-rd': 0.3, '-mime': 'text', '-output': 'object', '-loc': 'X05', '-filter': 0}, timeout=300).text
open(f'{D}skybot.txt', 'w').write(sk)
hits = []
for l in sk.splitlines():
    if l.startswith('#') or '|' not in l: continue
    p = [s.strip() for s in l.split('|')]; n = p[0] if p[0] != '-' else p[1]
    js = post('sso', {'n_or_d': n, 'output-format': 'json'}).json()
    if isinstance(js, list): hits += [a for a in js if a['r:visit'] == VISIT]
json.dump(hits, open(f'{D}visit_sso.json', 'w'))
open(f'{D}ssoft.parquet', 'wb').write(post('ssoft', {'output-format': 'parquet'}).content)
d = pd.read_parquet(f'{D}ssoft.parquet'); H = d[['H_g', 'H_r', 'H_i', 'H_z']].min(axis=1)
sel = d[(d.max_phase < 2.5) & (H < 9) & (d.n_obs >= 4)]
rows = []
for r in sel.itertuples():
    for q in ([str(int(r.sso_number))] if pd.notna(r.sso_number) else []) + [r.designation]:
        js = post('sso', {'n_or_d': q, 'output-format': 'json'}).json()
        if isinstance(js, list) and js: rows += js; break
json.dump(rows, open(f'{D}tno_alerts.json', 'w'))
print('cutouts, visit cone, %d same-visit asteroid alerts, %d control alerts of %d distant SSOs' % (len(hits), len(rows), len(sel)))
