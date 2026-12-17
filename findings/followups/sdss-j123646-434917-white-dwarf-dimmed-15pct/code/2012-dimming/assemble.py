#!/usr/bin/env python
"""SDSS J123646.98+434917.8 (Gaia DR4 1540632634823343232): PTF, Pan-STARRS and Gaia on one timeline.

    uv run --with pandas --with pyarrow --with numpy --with astropy --with duckdb python -I runs/dr4_Cfaint/wdj1236/assemble.py

Inputs (all cached): ptf/ptf_cone240.tbl (IRSA PTF light curves, 240 arcsec cone, R band), the Pan-STARRS DR2 detection
cone runs/dr4_Cfaint/vet/<id>/ps1_cone4.csv, Gaia DR4 epoch photometry. Each ground point is corrected with comparison
stars on the same exposure (PTF: R within 0.8 mag, 8+ arcsec away, 70%+ as many epochs; Pan-STARRS: the nightly numbers
of ps1_control.py). Offsets are magnitudes fainter than the star's own normal level: PTF = median of its 2009-2010
epochs, Pan-STARRS = median of the band's nights outside 2011.9-2012.6, Gaia = median of visits outside 2018.45-2018.85.
Writes epochs.csv and numbers.json.
"""
import json, sys, numpy as np, pandas as pd
from astropy.io import ascii
from astropy.time import Time
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
SID = 1540632634823343232; RA, DEC = 189.19559, 43.82151; D = f'{R}/runs/dr4_Cfaint/wdj1236'
yr = lambda m: 2000 + (np.asarray(m, float) - 51544.5) / 365.25
rows = []; num = {}
# ---- PTF
c = ascii.read(f'{D}/ptf/ptf_cone240.tbl', format='ipac').to_pandas(); c = c[(c.fid == 2) & (c.goodflag == 1)].copy()
o = c.groupby('oid').agg(n=('mag_autocorr', 'size'), m=('mag_autocorr', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index()
o['sep'] = np.hypot((o.ra - RA) * np.cos(np.radians(DEC)), o.dec - DEC) * 3600; tgt = o[o.sep < 2].sort_values('n').iloc[-1]
comps = o[(o.sep > 8) & (o.n >= 0.7 * tgt.n) & ((o.m - tgt.m).abs() < 0.8)]
piv = c[c.oid.isin([tgt.oid] + comps.oid.tolist())].pivot_table(index='obsmjd', columns='oid', values='mag_autocorr')
base = piv.index < 55500; dev = piv[comps.oid.tolist()] - piv[comps.oid.tolist()][base].median(); ens = dev.median(axis=1).where(dev.notna().sum(axis=1) >= 5)
t = (piv[tgt.oid] - ens).dropna(); t = t - t[t.index < 55500].median(); err = c[c.oid == tgt.oid].set_index('obsmjd').magerr_auto.reindex(t.index)
P = pd.DataFrame({'mjd': t.index, 'd': t.values, 'e': err.values}); P['night'] = np.floor(P.mjd)
for _, q in P.groupby('night'):
    rows.append(dict(survey='PTF', band='R', mjd=q.mjd.mean(), delta=float(np.average(q.d, weights=1 / q.e**2)), err=float(max((1 / q.e**2).sum() ** -0.5, 0.03)), n=len(q)))
# null: every comparison star treated the same way (corrected by the others), 2012 season minus 2009-2010
nul = []
for k in comps.oid:
    oth = dev.drop(columns=k); e2 = oth.median(axis=1).where(oth.notna().sum(axis=1) >= 5); s = (piv[k] - e2).dropna()
    if (s.index < 55500).sum() >= 5 and (s.index > 55900).sum() >= 10: nul.append(float(s[s.index > 55900].median() - s[s.index < 55500].median()))
nul = np.array(nul); s12 = P[P.mjd > 55900]
num['ptf'] = dict(n_epochs=int(len(P)), n_2009_10=int((P.mjd < 55500).sum()), n_2012=int(len(s12)), first_2012=Time(s12.mjd.min(), format='mjd').iso[:10], last_2012=Time(s12.mjd.max(), format='mjd').iso[:10],
                  offset_2012=float(s12.d.median()), comps=int(len(comps)), null_n=int(len(nul)), null_median=float(np.median(nul)), null_robust_sd=float(1.4826 * np.median(np.abs(nul - np.median(nul)))), null_largest=float(np.abs(nul).max()),
                  first_half=float(s12[s12.mjd < 56045].d.median()), second_half=float(s12[s12.mjd >= 56045].d.median()), scatter_2009_10=float(P[P.mjd < 55500].d.std()))
# ---- Pan-STARRS (comparison-corrected nightly offsets from the 4 arcmin cone)
d = pd.read_csv(f'{R}/runs/dr4_Cfaint/vet/{SID}/ps1_cone4.csv'); d = d[(d.psfFlux > 0) & (d.psfQfPerfect > 0.95) & d.filterID.isin([1, 2, 3, 4])].copy()
d['mag'] = -2.5 * np.log10(d.psfFlux / 3631); d['e'] = np.hypot(1.0857 * d.psfFluxErr / d.psfFlux, 0.02); d['night'] = np.floor(d.obsTime)
ob = d.groupby(['objID', 'filterID']).agg(n=('mag', 'size'), m=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index(); ob['sep'] = np.hypot((ob.ra - RA) * np.cos(np.radians(DEC)), ob.dec - DEC) * 3600
num['ps1'] = {}
for f, b in ((1, 'g'), (2, 'r'), (3, 'i'), (4, 'z')):
    q = ob[ob.filterID == f]; tg = q[q.sep < 1.5].sort_values('n').iloc[-1]; tid = int(q[q.sep < 1.5].sort_values('n').objID.iloc[-1])   # the id from the integer column: a row Series would turn it into a float and lose digits
    cm = q[(q.sep > 8) & (q.n >= 0.6 * tg.n) & ((q.m - tg.m).abs() < 0.75)]
    x = d[(d.filterID == f) & d.objID.isin([tid] + cm.objID.tolist())].copy(); x['dev'] = x.mag - x.groupby('objID').mag.transform('median')
    for night, w in x.groupby('night'):
        tt = w[w.objID == tid]; cc = w[w.objID != tid].groupby('objID').dev.mean()
        if not len(tt) or len(cc) < 3: continue
        rows.append(dict(survey='Pan-STARRS', band=b, mjd=tt.obsTime.mean(), delta=float(np.average(tt.mag, weights=1 / tt.e**2) - np.median(cc)), err=float(max((1 / tt.e**2).sum() ** -0.5, 0.03)), n=len(tt), comp_sd=float(1.4826 * np.median(np.abs(cc - np.median(cc)))), n_comp=len(cc)))
E = pd.DataFrame(rows); E['yr'] = yr(E.mjd)
for b in 'griz':
    m = (E.survey == 'Pan-STARRS') & (E.band == b); ref = E[m & ((E.yr < 2011.9) | (E.yr > 2012.6))].delta.median(); E.loc[m, 'delta'] -= ref
# ---- Gaia
BAD = pd.read_csv(f'{R}/runs/dr4_Cfaint/bad_intervals_used.csv', comment='#').to_numpy(); lc = dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[SID])
g = lc[(lc.source_id == SID) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t').copy(); bad = np.zeros(len(g), bool)
for a, b2 in BAD: bad |= (g.t.values > a) & (g.t.values < b2)
g = g[~bad]; g['visit'] = (g.t.diff() > 4).cumsum(); g['e'] = 1.0857 / g.g_foe
V = g.groupby('visit').agg(t=('t', 'mean'), n=('g', 'size'), G=('g', 'median'), e=('e', 'median')).reset_index(drop=True); V['mjd'] = V.t + 55197.0; V['yr'] = yr(V.mjd)
ref = V.G[(V.yr < 2018.45) | (V.yr > 2018.85)].median(); V['delta'] = V.G - ref; V['err'] = np.maximum(V.e, 0.02) / np.sqrt(V.n)
E = pd.concat([E, V.assign(survey='Gaia', band='G')[['survey', 'band', 'mjd', 'delta', 'err', 'n', 'yr']]], ignore_index=True)
E['date'] = [Time(m, format='mjd').iso[:10] for m in E.mjd]; E.sort_values('mjd').to_csv(f'{D}/epochs.csv', index=False)
ps = E[E.survey == 'Pan-STARRS']; num['ps1']['nights'] = [dict(band=r.band, date=r.date, delta=round(r.delta, 3), err=round(r.err, 3), n=int(r.n), comp_sd=round(r.comp_sd, 3), n_comp=int(r.n_comp)) for r in ps.sort_values('mjd').itertuples()]
num['gaia'] = dict(ref=float(ref), n_visits=int(len(V)), quiet_sd=float(V.delta[(V.yr < 2018.45) | (V.yr > 2018.85)].std()), faint=[dict(date=Time(r.mjd, format='mjd').iso[:10], delta=round(r.delta, 3), n=int(r.n)) for r in V.itertuples() if r.delta > 0.08])
json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
print(json.dumps(num['ptf'], indent=1)); print(ps.sort_values('mjd')[['band', 'date', 'yr', 'delta', 'err', 'n', 'comp_sd', 'n_comp']].round(3).to_string(index=False)); print(num['gaia'])
print(E[E.survey == 'PTF'][['date', 'yr', 'delta', 'err', 'n']].round(3).to_string(index=False))
