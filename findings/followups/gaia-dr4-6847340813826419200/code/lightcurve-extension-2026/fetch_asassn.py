"""Fetch ASAS-SN Sky Patrol V3 light curves (anonymous HTTP API) for the control stars.
Usage: python fetch_asassn.py controls.csv dl/"""
import sys, json, time, urllib.request, urllib.error, gzip, os, pandas as pd
BASE = 'https://asassn-v3.ifa.hawaii.edu/v3'
RED, SUB = 'db0f41e10a70de2f', '323dcb2d955c0a18'   # serve_ids pinned on 2026-12-09
def get(url):
    rq = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research-script)', 'Accept-Encoding': 'gzip'})
    with urllib.request.urlopen(rq, timeout=90) as r:
        b = r.read()
        if r.headers.get('Content-Encoding') == 'gzip': b = gzip.decompress(b)
    time.sleep(2.5); return b
c = pd.read_csv(sys.argv[1]); out = sys.argv[2]; ids = []
for _, s in c.iterrows():
    try: m = json.loads(get(f'{BASE}/r/{RED}/stars/gaia/dr3/{int(s.source_id)}'))['matches']
    except urllib.error.HTTPError as e:
        print(s['set'], s.source_id, 'lookup HTTP', e.code, '(not in V3 catalogue)'); ids.append(None); time.sleep(2.5); continue
    if not m: print('no V3 star for', s.source_id); ids.append(None); continue
    sid = m[0]['star_id']; ids.append(sid); print(s['set'], s.source_id, '->', sid, m[0]['name'], 'sep_mas', m[0]['sep_mas'], 'mag', m[0]['mag'])
    for prod, serve in (('red', RED), ('sub_ref', SUB)):
        fn = f'{out}/asassn_lc_{sid}_{prod}.csv'
        if os.path.exists(fn): continue
        q = '' if prod == 'red' else '&product=sub_ref'
        open(fn, 'wb').write(get(f'{BASE}/r/{serve}/stars/{sid}/lc?format=csv{q}'))
c['star_id'] = ids; c.to_csv(sys.argv[1], index=False)
