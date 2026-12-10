"""ZTF light curves of PG 1526+014 relative to a comparison ensemble: writes ztf_pg1526.csv.

Usage:  uv run --with numpy --with pandas --with astropy python ztf_reduce.py [RAW_JSON [OUT_CSV]]
Dependencies: numpy, pandas, astropy (requests too, only if RAW_JSON does not exist yet and must be downloaded).
What is downloaded: the SNAD ZTF DR light-curve service (https://db.ztf.snad.space, public) is queried at 7 positions
(target and 6 points 100 arcsec around it) with
GET /api/v3/data/latest/circle/full/json?ra=..&dec=..&radius_arcsec=60  and the answers are merged into RAW_JSON
(about 3 MB). Each object has meta (filter zg/zr, fieldid, rcid, coord) and a light curve (mjd, mag, magerr, clrcoeff).

Method (image-level re-derivation; no colour term, so quote r). Per filter: objects with magerr < 0.1 and >= 50 epochs;
target = the nearest one (< 1.5 arcsec) with most epochs; comparison stars = other objects on the same field and readout
channel with >= 300 epochs, median mag within 1.5 of the target's, > 5 arcsec away, robust scatter < 0.03 mag.
d = mag - the star's own median. For every image (exact mjd) the zero point zp is the median of d of the OTHER
comparison stars; rel_mag = d - zp. This is done for the target and, in the same way, for every comparison star
(treated as a target, to give the empirical scatter). Positive rel_mag = fainter. star = target, or comp1..compN (the comparison stars, ordered by ZTF object id; mjd, decimal_year
as astropy gives them). Offsets and levels are formed in quoted_numbers.py.
"""
import json
import os
import sys
import numpy as np
import pandas as pd
from astropy.time import Time

RA, DEC = 232.164330, 1.216744
URL = 'https://db.ztf.snad.space/api/v3/data/latest/circle/full/json'


def download(path):
    import requests
    allobj = {}
    pts = [(0, 0)] + [(100 * np.cos(a), 100 * np.sin(a)) for a in np.arange(0, 2 * np.pi, np.pi / 3)]
    for dx, dy in pts:
        r = RA + dx / 3600 / np.cos(np.radians(DEC))
        d = DEC + dy / 3600
        x = requests.get(URL, params=dict(ra=r, dec=d, radius_arcsec=60), headers={'User-Agent': 'generic-astro-client'}, timeout=200)
        if x.status_code == 200:
            allobj.update(x.json())
    json.dump(allobj, open(path, 'w'))


def main(raw='ztf_snad_field_PG1526.json', out='ztf_pg1526.csv'):
    if not os.path.exists(raw):
        download(raw)
    D = json.load(open(raw))
    rows_out = []
    for f in ('zr', 'zg'):
        rows = []
        for oid, v in D.items():
            m = v['meta']
            if m['filter'] != f:
                continue
            lc = pd.DataFrame(v['lc'])
            lc = lc[lc.magerr < 0.1]
            if len(lc) < 50:
                continue
            lc['oid'] = oid
            lc['field'] = m['fieldid']
            lc['rcid'] = m['rcid']
            lc['dist'] = np.hypot((m['coord']['ra'] - RA) * np.cos(np.radians(DEC)), m['coord']['dec'] - DEC) * 3600
            rows.append(lc)
        A = pd.concat(rows)
        A['decimal_year'] = Time(A.mjd.values, format='mjd').decimalyear
        st = A.groupby('oid').agg(med=('mag', 'median'), n=('mag', 'size'), dist=('dist', 'min'), field=('field', 'first'), rcid=('rcid', 'first'))
        tgt = st[st.dist < 1.5].sort_values('n').index[-1]
        t = st.loc[tgt]
        comps = st[(st.index != tgt) & (st.n >= 300) & (np.abs(st.med - t.med) < 1.5) & (st.dist > 5)
                   & (st.index.map(lambda o: 1.4826 * np.median(np.abs(A[A.oid == o].mag - A[A.oid == o].mag.median())) < 0.03))
                   & (st.field == t.field) & (st.rcid == t.rcid)]
        a = A[(A.field == t.field) & (A.rcid == t.rcid)].merge(st[['med']], left_on='oid', right_index=True)
        a['d'] = a.mag - a.med
        c = a[a.oid.isin(comps.index)]
        for k, s in enumerate([tgt] + list(comps.index)):
            oth = c[c.oid != s].groupby('mjd').d.median()
            x = a[a.oid == s].set_index('mjd').join(oth.rename('zp'), how='inner')
            x['rel_mag'] = x.d - x.zp
            for mjd, r in x.iterrows():
                rows_out.append(dict(filter=f, star='target' if k == 0 else f'comp{k}', mjd=round(float(mjd), 5),
                                     decimal_year=round(float(r.decimal_year), 5), rel_mag=round(float(r.rel_mag), 6),
                                     magerr=round(float(r.magerr), 4)))
        print(f, 'target', tgt, 'comparison stars', len(comps))
    pd.DataFrame(rows_out).to_csv(out, index=False)
    print('wrote', out, len(rows_out), 'rows')


if __name__ == '__main__':
    main(*sys.argv[1:3])
