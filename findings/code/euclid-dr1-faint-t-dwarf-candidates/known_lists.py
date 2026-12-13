"""Prior-discovery check against published lists: (1) every RA/Dec and designation in the arXiv HTML of the Euclid and
other ultracool-dwarf papers, (2) the Backyard Worlds table of arXiv:2604.01323 (Table1.mrt from the arXiv source),
(3) The UltracoolSheet (Zenodo 15802304), with proper motions carried to 2024.5. Usage: python known_lists.py <in.csv> <workdir>"""
import sys, os, re, io, html, tarfile, requests, numpy as np, pandas as pd
inp, w = sys.argv[1], sys.argv[2]; c = pd.read_csv(inp); os.makedirs(f'{w}/papers', exist_ok=True)
IDS = ['2611.35138', '2611.34388', '2512.17494', '2503.22497', '2503.22559', '2503.22442', '2611.17519', '2612.17138', '2611.36036',
       '2510.16098', '2604.08387', '2611.21896', '2611.15740', '2506.13945', '2403.15288', '2511.01167', '2509.05514']
def sexa(m):
    h, mi, se, sg, dd, dm, ds = m.groups()
    return 15 * (int(h) + int(mi) / 60 + float(se) / 3600), (1 if sg == '+' else -1) * (int(dd) + int(dm) / 60 + float(ds) / 3600)
def sep(ra, de, r): return np.hypot((ra - r.ra) * np.cos(np.radians(r.dec)), de - r.dec) * 3600
pos = []
for i in IDS:
    fn = f'{w}/papers/{i}.html'
    if not os.path.exists(fn): open(fn, 'w').write(requests.get(f'https://arxiv.org/html/{i}', timeout=120).text)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', open(fn, errors='ignore').read()))
    t = re.sub(r'\s+', ' ', re.sub(r'[−]\s*-?\s*', '-', t))
    for m in re.finditer(r'[JE]\s?(\d{2})(\d{2})(\d{2}(?:\.\d+)?)\s*([+-])\s*(\d{2})(\d{2})(\d{1,2}(?:\.\d+)?)', t): pos.append((*sexa(m), i))
    for m in re.finditer(r'(?<![\d.])(\d{1,3}\.\d{3,})\s*,?\s+([+-]?\s?\d{1,2}\.\d{3,})(?![\d.])', t):
        a, b = float(m.group(1)), float(m.group(2).replace(' ', ''))
        if 0 <= a < 360 and -90 <= b <= 90: pos.append((a, b, i))
P = pd.DataFrame(pos, columns=['ra', 'dec', 'paper'])
out = []
for r in c.itertuples():
    d = sep(P.ra, P.dec, r)
    for k in np.where(d < 10)[0]: out.append(dict(object_id=r.object_id, source='arXiv:' + P.paper.iloc[k], sep=round(d[k], 2)))
# Backyard Worlds 3,000 (arXiv:2604.01323)
tb = f'{w}/papers/2604.01323.tar'
if not os.path.exists(tb): open(tb, 'wb').write(requests.get('https://arxiv.org/e-print/2604.01323', timeout=300).content)
L = tarfile.open(tb).extractfile('Table1.mrt').read().decode().splitlines()
B = []
for l in L:
    m = re.match(r'^J(\d{2})(\d{2})(\d{2}\.\d+)([+-])(\d{2})(\d{2})(\d{2}\.\d+)', l)
    if m: ra, de = sexa(m); B.append((ra, de, float(l[21:30] or 0), float(l[39:48] or 0), l[:20].strip()))
B = pd.DataFrame(B, columns=['ra', 'dec', 'pmra', 'pmde', 'name']); dt = 2024.5 - 2015.4
B['ra24'] = B.ra + B.pmra / 3.6e6 * dt / np.cos(np.radians(B.dec)); B['de24'] = B.dec + B.pmde / 3.6e6 * dt
# UltracoolSheet
uf = f'{w}/papers/ultracoolsheet_main.csv'
if not os.path.exists(uf): open(uf, 'wb').write(requests.get('https://zenodo.org/api/records/15802304/files/UltracoolSheet%20-%20Main%20-%20In%20Progress.csv/content', timeout=300).content)
u = pd.read_csv(uf, low_memory=False)
ura, ude = pd.to_numeric(u.ra_j2000_formula, errors='coerce'), pd.to_numeric(u.dec_j2000_formula, errors='coerce')
upa, upd = pd.to_numeric(u.pmra_formula, errors='coerce').fillna(0) / 1e3, pd.to_numeric(u.pmdec_formula, errors='coerce').fillna(0) / 1e3
ura24 = ura + upa * 24.5 / 3600 / np.cos(np.radians(ude)); ude24 = ude + upd * 24.5 / 3600
for r in c.itertuples():
    for k in np.where((sep(B.ra, B.dec, r) < 60) | (sep(B.ra24, B.de24, r) < 5))[0]: out.append(dict(object_id=r.object_id, source='BYW arXiv:2604.01323 ' + B.name.iloc[k]))
    for k in np.where((sep(ura, ude, r) < 60) | (sep(ura24, ude24, r) < 5))[0]: out.append(dict(object_id=r.object_id, source=f'UltracoolSheet {u.name.iloc[k]} {u.spt_ir.iloc[k]}'))
print(f'{len(P)} paper positions, {len(B)} BYW objects, {len(u)} UltracoolSheet objects')
pd.DataFrame(out, columns=['object_id', 'source', 'sep']).to_csv(f'{w}/known_lists_T59.csv', index=False); print(pd.DataFrame(out))
