#!/usr/bin/env python
"""WDJ1108-1547 (Gaia DR4 3562532882197308288): every epoch from Pan-STARRS, DECam, Gaia and ZTF on one timeline.

    uv run --with pandas --with pyarrow --with numpy --with duckdb python -I runs/dr4_Cfaint/wdj1108/assemble.py

Reads only caches under runs/dr4_Cfaint/vet/<id>/ (ps1_detections.csv, decam_lc.csv, ztf_cone150.csv) and the Gaia DR4
epoch photometry in data/dr4/epoch_Cfaint. Writes epochs.csv (one row per survey, band and night/visit/bin) with
`delta` = magnitudes fainter than that band's quiet level, and prints the table. Quiet levels:
  Pan-STARRS  r: nights 2011.12, 2013.18, 2015.04;  i: 2010.21, 2015.08-2015.09;  g: 2013.18, 2013.35;  z: 2010.37, 2011.31
  DECam       the 2015.15-2015.19 nights (g, i); r has only those nights
  Gaia        median of visits 2014.5-2017.6 (the star is steady to 0.03 mag there)
  ZTF         median of the comparison-corrected nights of 2019-2022 (no independent quiet window, so ZTF is relative)
"""
import sys, numpy as np, pandas as pd
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
SID = 3562532882197308288; RA, DEC = 167.200643, -15.799594
vd = f'{R}/runs/dr4_Cfaint/vet/{SID}'; out = f'{R}/runs/dr4_Cfaint/wdj1108'
yr = lambda mjd: 2000 + (mjd - 51544.5) / 365.25
rows = []
# ---- Pan-STARRS: nightly weighted means of unflagged detections
P = pd.read_csv(f'{vd}/ps1_detections.csv', comment='#')
P['sep'] = np.hypot((P.ra - RA) * np.cos(np.radians(DEC)), P.dec - DEC) * 3600
P = P[(P.sep < 1.5) & (P.psfFlux > 0) & (P.psfQfPerfect > 0.9)].copy()
P['mag'] = -2.5 * np.log10(P.psfFlux / 3631); P['err'] = 1.0857 * P.psfFluxErr / P.psfFlux
P['band'] = P.filterID.map({1: 'g', 2: 'r', 3: 'i', 4: 'z', 5: 'y'}); P['night'] = np.floor(P.obsTime)
for (b, n), q in P[P.band.isin(list('griz'))].groupby(['band', 'night']):
    w = 1 / q.err ** 2; m = float((w * q.mag).sum() / w.sum()); e = float(max(w.sum() ** -0.5, (q.mag.std(ddof=0) / np.sqrt(len(q))) if len(q) > 1 else 0))
    rows.append(dict(survey='Pan-STARRS', band=b, mjd=q.obsTime.mean(), mag=m, err=e, n=len(q)))
# ---- DECam (already corrected with comparison stars by decam_lc.py)
D = pd.read_csv(f'{vd}/decam_lc.csv')
D['night'] = np.floor(D.mjd)
for (b, n), q in D.groupby(['filter', 'night']):
    rows.append(dict(survey='DECam', band=b, mjd=q.mjd.mean(), mag=float(q.corrected.median()), err=0.03, n=len(q)))   # 0.03: typical single-exposure error at this brightness
# ---- Gaia: visits
lc = dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[SID])
g = lc[(lc.source_id == SID) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t').copy()
g['mjd'] = g.t + 55197.0                       # t is days since 2010.0 (JD 2455197.5)
g['visit'] = (g.t.diff() > 4).cumsum()
sdt = 1.4826 * np.median(np.abs(g.g[(2010 + g.t / 365.25) < 2017.6] - g.g[(2010 + g.t / 365.25) < 2017.6].median()))
for v, q in g.groupby('visit'):
    rows.append(dict(survey='Gaia', band='G', mjd=q.mjd.mean(), mag=float(q.g.median()), err=float(sdt / np.sqrt(len(q))), n=len(q)))
# ---- ZTF: comparison-corrected nights, then 45-day bins
z = pd.read_csv(f'{vd}/ztf_cone150.csv'); z = z[z.catflags == 0].copy()
o = z.groupby(['oid', 'filtercode', 'field']).agg(n=('mag', 'size'), mag=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index()
o['sep'] = np.hypot((o.ra - RA) * np.cos(np.radians(DEC)), o.dec - DEC) * 3600
ztf_info = {}
for band in ('zg', 'zr'):
    t = o[(o.filtercode == band) & (o.sep < 1.5)].sort_values('n', ascending=False).iloc[0]
    ob = o[(o.filtercode == band) & (o.field == t.field)]
    comps = ob[(ob.sep > 8) & (np.abs(ob.mag - t.mag) < 1.0) & (ob.n >= 0.6 * t.n)]
    piv = z[z.oid.isin([t.oid] + comps.oid.tolist())].pivot_table(index='expid', columns='oid', values='mag')
    mjd = z.drop_duplicates('expid').set_index('expid').mjd.reindex(piv.index)
    dev = piv[comps.oid.tolist()] - piv[comps.oid.tolist()].median()
    def nights(col, ens):
        e = pd.DataFrame({'mjd': mjd, 'night': np.floor(mjd), 'v': col - ens}).dropna()
        return e.groupby('night').agg(mjd=('mjd', 'mean'), v=('v', 'median'))
    def bins(nn):
        nn = nn.copy(); nn['bin'] = np.floor(nn.mjd / 45)
        s = nn.groupby('bin').agg(mjd=('mjd', 'mean'), v=('v', 'median'), n=('v', 'size'), sd=('v', 'std')); return s[s.n >= 4]
    ens = dev.median(axis=1).where(dev.notna().sum(axis=1) >= 3)
    T = bins(nights(piv[t.oid], ens))
    C = [bins(nights(piv[k], dev.drop(columns=k).median(axis=1).where(dev.drop(columns=k).notna().sum(axis=1) >= 3))) for k in comps.oid]
    Cv = pd.DataFrame({i: (c.v - c.v.median()) for i, c in enumerate(C)})
    ztf_info[band] = dict(field=int(t.field), comps=len(comps), comp_bin_sd=float(np.nanmedian(Cv.std(axis=1))), comp_bin_worst=float(np.nanmax(np.abs(Cv.values))))
    for r in T.itertuples():
        rows.append(dict(survey='ZTF', band=band[1], mjd=r.mjd, mag=float(r.v), err=float(r.sd / np.sqrt(r.n)), n=int(r.n)))
E = pd.DataFrame(rows); E['yr'] = yr(E.mjd)
def ref(s, b, wins):
    q = E[(E.survey == s) & (E.band == b)]; q = q[np.any([(q.yr >= a) & (q.yr <= c) for a, c in wins], axis=0)]
    return float(np.median(q.mag)) if len(q) else np.nan
REF = {('Pan-STARRS', 'r'): [(2011.0, 2011.2), (2013.1, 2013.25), (2015.0, 2015.1)], ('Pan-STARRS', 'i'): [(2010.1, 2010.3), (2015.0, 2015.2)],
       ('Pan-STARRS', 'g'): [(2013.1, 2013.4)], ('Pan-STARRS', 'z'): [(2010.3, 2010.4), (2011.25, 2011.4)],
       ('DECam', 'g'): [(2015.1, 2015.25)], ('DECam', 'i'): [(2015.1, 2015.25)], ('DECam', 'r'): [(2015.1, 2015.25)],
       ('Gaia', 'G'): [(2014.5, 2017.6)], ('ZTF', 'g'): [(2019.0, 2022.99)], ('ZTF', 'r'): [(2019.0, 2022.99)]}
E['ref'] = [ref(s, b, REF[(s, b)]) if (s, b) in REF else np.nan for s, b in zip(E.survey, E.band)]
E['delta'] = E.mag - E.ref
E = E.sort_values('mjd'); E.to_csv(f'{out}/epochs.csv', index=False)
pd.set_option('display.width', 200); pd.set_option('display.max_rows', 400)
print(E[['survey', 'band', 'yr', 'mag', 'err', 'n', 'ref', 'delta']].round(3).to_string(index=False))
print('ZTF', ztf_info)
import json; json.dump(dict(ztf=ztf_info, gaia_quiet_sd=float(sdt)), open(f'{out}/assemble_info.json', 'w'), indent=1)
