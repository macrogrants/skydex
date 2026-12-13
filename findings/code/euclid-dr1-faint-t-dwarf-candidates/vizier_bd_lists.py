"""60-arcsec VizieR cones (Harvard mirror) on 13 brown-dwarf / ultracool-dwarf catalogues, to catch moving objects.
Usage: python vizier_bd_lists.py <in.csv> <out.csv>"""
import sys, urllib.parse, requests, pandas as pd, time
from concurrent.futures import ThreadPoolExecutor
SRC = ['J/MNRAS/489/5301', 'J/ApJS/253/7', 'J/ApJS/271/55', 'J/ApJ/899/123', 'J/ApJ/889/74', 'J/A+A/589/A49', 'J/A+A/711/A37',
       'J/ApJS/240/19', 'J/AJ/159/257', 'J/ApJS/234/1', 'J/MNRAS/433/457', 'J/AJ/161/42', 'J/ApJ/867/109']
def cone(ra, de, r=60):
    u = ('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?' + '&'.join('-source=' + urllib.parse.quote(s) for s in SRC)
         + f'&-c={urllib.parse.quote(f"{ra:.6f}{de:+.6f}")}&-c.rs={r}&-out.add=_r&-out.max=50')
    t = requests.get(u, timeout=300).text
    if 'VizieR' not in t[:400]: raise RuntimeError('bad reply')
    hits, name, inrows = [], None, False
    for ln in t.splitlines():
        if ln.startswith('#Name: '): name = ln[7:].strip(); inrows = False
        elif ln.startswith('---'): inrows = True
        elif inrows and ln.strip() and not ln.startswith('#'): hits.append((name, ln.split('\t')[0], ln[:160]))
        elif not ln.strip(): inrows = False
    return hits
if __name__ == '__main__':
    d = pd.read_csv(sys.argv[1])
    def one(r):
        for k in range(3):
            try: return [dict(object_id=r.object_id, table=a, sep=b, row=c) for a, b, c in cone(r.ra, r.dec)] or [dict(object_id=r.object_id, table='none')]
            except Exception as e: time.sleep(5); err = str(e)[:80]
        return [dict(object_id=r.object_id, table='ERR ' + err)]
    ctl = cone(57.50133, -56.97506); print('control (known Y1):', sorted(set(h[0] for h in ctl)))
    with ThreadPoolExecutor(4) as ex: res = sum(ex.map(one, list(d.itertuples())), [])
    pd.DataFrame(res).to_csv(sys.argv[2], index=False); print('done')
