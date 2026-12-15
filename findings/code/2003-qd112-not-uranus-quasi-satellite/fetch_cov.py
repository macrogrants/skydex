"""Fetch JPL SBDB orbit + covariance (cov=mat, full-prec) for every SBDB candidate."""
import json, os, time, requests, sys
C = json.load(open('data/candidates.json'))
s = requests.Session()
for k, r in C.items():
    if r['src'] != 'sbdb': continue
    fn = f"data/sbdb_cov/{k.replace('/', '_').replace(' ', '_')}.json"
    if os.path.exists(fn): continue
    for tries in range(3):
        try:
            q = s.get('https://ssd-api.jpl.nasa.gov/sbdb.api', params={'sstr': k, 'cov': 'mat', 'full-prec': '1'}, timeout=60)
            if q.status_code == 200:
                open(fn, 'w').write(q.text); break
            print(k, q.status_code, q.text[:200])
        except Exception as ex:
            print(k, ex)
        time.sleep(2)
    time.sleep(0.3)
print('done')
