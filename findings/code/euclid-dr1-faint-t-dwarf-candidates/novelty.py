"""Known-object check per candidate, cached per object: SIMBAD TAP cone (5", CfA mirror; CDS was down on 13 Dec 2026)
and VizieR all-catalogue cone (3", CfA mirror; counts data rows per table). Usage: python novelty.py <in.csv> <out.csv> [simbad|vizier|both]"""
import sys, os, re, json, urllib.parse, requests, pandas as pd, time
from concurrent.futures import ThreadPoolExecutor
inp, out = sys.argv[1], sys.argv[2]; what = sys.argv[3] if len(sys.argv) > 3 else 'both'
CACHE = 'work/cache_novelty'; os.makedirs(CACHE, exist_ok=True)
d = pd.read_csv(inp)
def simbad(ra, de):
    q = (f"SELECT main_id, otype, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{de}))*3600 AS sep FROM basic "
         f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{5/3600}))=1")
    r = requests.post('https://simbad.cfa.harvard.edu/simbad/sim-tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=60)
    r.raise_for_status(); t = pd.read_csv(pd.io.common.StringIO(r.text))
    return '; '.join(f"{a} [{b}] {c:.1f}\"" for a, b, c in t.values) if len(t) else 'none'
SKIP = {'VI/42/out'}  # constellation-boundary table: answers every position
def vizier(ra, de):
    """Tables with at least one data row (rows after each table's '---' separator line, up to a blank line)."""
    t = requests.get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-c={urllib.parse.quote(f"{ra:.6f}{de:+.6f}")}&-c.rs=3&-out.max=5', timeout=400).text
    if 'VizieR' not in t[:400]: raise RuntimeError('unexpected reply')
    hits, name, inrows = {}, None, False
    for ln in t.splitlines():
        if ln.startswith('#Name: '): name = ln[7:].strip(); inrows = False
        elif ln.startswith('---'): inrows = True
        elif inrows and ln.strip() and not ln.startswith('#'):
            if name not in SKIP: hits[name] = hits.get(name, 0) + 1
        elif not ln.strip(): inrows = False
    return '; '.join(f'{k} ({v})' for k, v in hits.items()) or 'none'
def one(i):
    r = d.iloc[i]; fn = f'{CACHE}/{r.object_id}.json'
    res = json.load(open(fn)) if os.path.exists(fn) else {'object_id': int(r.object_id)}
    for k, f in [('simbad', simbad), ('vizier_rows', vizier)]:
        if what not in (k.split('_')[0], 'both') or (k in res and not str(res[k]).startswith('ERR')): continue
        for a in range(2):
            try: res[k] = f(r.ra, r.dec); break
            except Exception as e: res[k] = 'ERR ' + str(e)[:80]; time.sleep(5)
        json.dump(res, open(fn, 'w'))
    return res
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, range(len(d))))
pd.DataFrame(res).to_csv(out, index=False); print('done', len(res))
