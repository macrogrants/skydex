#!/usr/bin/env python
"""WDJ2057+1131 (Gaia DR4 1756922549286313472): one table of its brightness history, 2010-2026, from Pan-STARRS, Gaia, ZTF and ATLAS.

    uv run --with pandas --with pyarrow --with numpy --with duckdb python -I runs/dr4_Cfaint/wdj2057/assemble.py

Offsets are magnitudes fainter than the star's usual level in that survey.
  Pan-STARRS  DR2 detections, 4 arcmin cone (runs/dr4_Cfaint/vet/<id>/ps1_cone4.csv), psfQfPerfect > 0.95; comparison stars
              8+ arcsec away, within 0.75 mag, 60%+ as many detections; usual level = the star's median over the nights
              outside 2012.4-2013.0 (per band); each night minus the comparison stars' median offset; error = photometric
              error and comparison scatter / sqrt(n) in quadrature. y is left out.
  Gaia        DR4 epoch photometry, accepted G transits, visits = groups 4+ days apart; zero = median of the visits
              after 2019.4 (the part of the ZTF and ATLAS window that Gaia DR4 reaches); error = scatter of the visits /
              sqrt(transits), floor 0.03.
  ZTF         IRSA light-curve service (vet/<id>/ztf.csv), catflags = 0, nightly medians per band; usual level = median of
              the nights from 2019.4 to 2022.2 (MJD 58630-59650; the same window as ATLAS); 60-day medians (3+ nights) with error = robust
              scatter / sqrt(n) for the table and figure.
  ATLAS       forced photometry on the reduced images (data/atlas/wdj2057+1131_reduced.txt and three comparison stars,
              comp2057_1..3: Gaia G 19.1-19.8, 148-222 arcsec away). Cuts: duJy 0-60, err 0, chi/N < 3, mag5sig > 18.5,
              |uJy| < 2000, and image width maj < 2.6 pixels (the field is crowded and the star reads low on wider
              images: this removes the Mauna Loa telescope before mid-2019). Statistic: on the exposures where all four
              have a measurement, sum of the star's flux / sum of the mean flux of the three comparison stars, per band
              and half-year (20+ exposures); error = bootstrap over nights. Usual level = the same ratio over 2019.4 to
              2022.2.
Writes epochs.csv (one row per night, visit or bin) and numbers.json next to this file.
"""
import json, sys, numpy as np, pandas as pd
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
sid = 1756922549286313472; D = f'{R}/runs/dr4_Cfaint/wdj2057'; V0 = f'{R}/runs/dr4_Cfaint/vet/{sid}'; A = f'{R}/data/atlas'
c = pd.read_parquet(f'{R}/data/dr4/sample_Cfaint.parquet').set_index('source_id').loc[sid]
rsd = lambda v: float(1.4826 * np.median(np.abs(np.asarray(v, float) - np.median(v)))) if len(v) else np.nan
yr = lambda m: 2000 + (np.asarray(m, float) - 51544.5) / 365.25
rows = []; num = dict(source_id=str(sid), name=str(c.WDJ_name), G=float(c.phot_g_mean_mag), bp_rp=float(c.bp_rp), parallax=float(c.parallax), parallax_error=float(c.parallax_error), teff_H=float(c.teff_H), mass_H=float(c.mass_H), Pwd=float(c.Pwd))
# ---- Pan-STARRS
C = pd.read_csv(f'{V0}/ps1_cone4.csv', comment='#'); C = C[(C.psfFlux > 0) & (C.psfQfPerfect > 0.95)].copy()
C['mag'] = -2.5 * np.log10(C.psfFlux / 3631); C['e'] = np.hypot(1.0857 * C.psfFluxErr / C.psfFlux, 0.02); C['night'] = np.floor(C.obsTime); C['yr'] = yr(C.obsTime)
dt = 2012.0 - 2017.5; ra0 = c.ra + c.pmra * dt / 3.6e6 / np.cos(np.radians(c.dec)); dec0 = c.dec + c.pmdec * dt / 3.6e6
ob = C.groupby(['objID', 'filterID']).agg(n=('mag', 'size'), m=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index(); ob['sep'] = np.hypot((ob.ra - ra0) * np.cos(np.radians(dec0)), ob.dec - dec0) * 3600
for f, b in ((1, 'g'), (2, 'r'), (3, 'i'), (4, 'z')):
    q = ob[ob.filterID == f]; near = q[q.sep < 1.5].sort_values('n')
    if not len(near): continue
    tid = int(near.objID.iloc[-1]); tn, tm = int(near.n.iloc[-1]), float(near.m.iloc[-1]); cm = q[(q.sep > 8) & (q.n >= 0.6 * tn) & ((q.m - tm).abs() < 0.75)]
    x = C[(C.filterID == f) & C.objID.isin([tid] + cm.objID.tolist())].copy(); ref = x[(x.yr < 2012.4) | (x.yr > 2013.0)]; x['dev'] = x.mag - x.objID.map(ref.groupby('objID').mag.median())
    for night, w in x.groupby('night'):
        tt = w[w.objID == tid].dropna(subset=['dev']); cc = w[w.objID != tid].groupby('objID').dev.mean().dropna()
        if not len(tt) or len(cc) < 3: continue
        rows.append(dict(survey='Pan-STARRS', band=b, mjd=float(tt.obsTime.mean()), off=float(np.average(tt.dev, weights=1 / tt.e ** 2) - np.median(cc)), err=float(np.hypot(max((1 / tt.e ** 2).sum() ** -0.5, 0.02), rsd(cc) / np.sqrt(len(cc)))), n=int(len(tt)), comps=int(len(cc)), comp_sd=rsd(cc)))
# ---- Gaia
lc = dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[sid]); g = lc[(lc.source_id == sid) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t').copy(); g['visit'] = (g.t.diff() > 4).cumsum(); g['mjd'] = 55197.0 + g.t
Vg = g.groupby('visit').agg(mjd=('mjd', 'mean'), n=('g', 'size'), G=('g', 'median')).reset_index(drop=True); late = Vg[yr(Vg.mjd) > 2019.4]; base = float(np.median(late.G)); Vg['off'] = Vg.G - base; sd = rsd(Vg.G - Vg.G.median()); num['gaia_visits_after_2019.4'] = int(len(late)); num['gaia_off_before_2018.5'] = [float(Vg[yr(Vg.mjd) < 2018.5].off.median()), int((yr(Vg.mjd) < 2018.5).sum())]
num.update(gaia_transits=int(len(g)), gaia_visits=int(len(Vg)), gaia_level=base, gaia_visit_sd=sd, gaia_by_year={str(int(y)): [round(float(v.off.median()), 3), int(len(v))] for y, v in Vg.groupby(np.floor(yr(Vg.mjd)))})
for v in Vg.itertuples(): rows.append(dict(survey='Gaia', band='G', mjd=v.mjd, off=v.off, err=max(sd / np.sqrt(v.n), 0.03), n=int(v.n), comps=0, comp_sd=np.nan))
# ---- ZTF
z = pd.read_csv(f'{V0}/ztf.csv'); z = z[z.catflags == 0].copy(); z['night'] = np.floor(z.mjd)
for f, w in z.groupby('filtercode'):
    if f not in ('zg', 'zr'): continue
    N = w.groupby('night').agg(mjd=('mjd', 'mean'), m=('mag', 'median'), n=('mag', 'size'), e=('magerr', 'median')).reset_index(); b = float(N[(N.mjd > 58630) & (N.mjd < 59650)].m.median()); N['off'] = N.m - b; pre = N[(N.mjd > 58630) & (N.mjd < 59650)]; k = f[1]
    post = N[N.mjd > 59730]; num[f'ztf_{k}'] = dict(nights=int(len(N)), level=b, nights_before=int(len(pre)), sd_before=rsd(pre.off), nights_after=int(len(post)), off_after=float(post.off.median()), off_after_err=float(np.hypot(rsd(post.off) / np.sqrt(len(post)), rsd(pre.off) / np.sqrt(len(pre)))), last_mjd=float(N.mjd.max()),
                          seasons={f'{int(s)}': [round(float(v.off.median()), 3), int(len(v))] for s, v in N.groupby(np.floor(yr(N.mjd) - 0.1)) if len(v) >= 5},
                          y2022={str(np.datetime64('1858-11-17') + np.timedelta64(int(m), 'D')): [round(float(o), 2), round(float(e), 2)] for m, o, e in zip(N.mjd, N.off, N.e) if 59600 < m < 59800})
    N['bin'] = np.floor(N.mjd / 60); B = N.groupby('bin').agg(mjd=('mjd', 'mean'), off=('off', 'median'), n=('off', 'size'), sd=('off', lambda v: rsd(v.values))).reset_index(); B = B[B.n >= 3]
    for v in B.itertuples(): rows.append(dict(survey='ZTF', kind='bin60', band=k, mjd=v.mjd, off=v.off, err=max(v.sd / np.sqrt(v.n), 0.02), n=int(v.n), comps=0, comp_sd=np.nan))
    for v in N.itertuples(): rows.append(dict(survey='ZTF', kind='night', band=k, mjd=v.mjd, off=v.off, err=float(v.e / np.sqrt(v.n)), n=int(v.n), comps=0, comp_sd=np.nan))
# ---- ATLAS
def rd(n):
    d = pd.read_csv(f'{A}/{n}_reduced.txt', sep=r'\s+').rename(columns={'###MJD': 'MJD', 'x': 'px', 'y': 'py'})
    return d[(d.duJy < 60) & (d.duJy > 0) & (d.err == 0) & (d['chi/N'] < 3) & (d.mag5sig > 18.5) & (d.uJy.abs() < 2000)]
T = rd('wdj2057+1131'); M = T[['Obs', 'MJD', 'F', 'uJy', 'maj']].rename(columns={'uJy': 't'}); cl = {}
for i in (1, 2, 3):
    q = rd(f'comp2057_{i}'); M = M.merge(q[['Obs', 'uJy']].rename(columns={'uJy': f'c{i}'}), on='Obs'); y = yr(q.MJD)
    cl[i] = {f: [float(q[(q.F == f) & (y > 2018.4) & (y < 2022.2)].uJy.median()), float(q[(q.F == f) & (y > 2022.45)].uJy.median())] for f in 'oc'}
num['atlas_comp_median_uJy_before_after'] = cl; M['cm'] = M[['c1', 'c2', 'c3']].mean(axis=1); M['y'] = yr(M.MJD); M['tel'] = M.Obs.str[:2].astype(int); num['atlas_matched_exposures'] = int(len(M)); M = M[M.maj < 2.6]; num['atlas_used_exposures'] = int(len(M))
def ratio(gq, seed=5):
    nn = gq.groupby(np.floor(gq.MJD))[['t', 'cm']].sum(); a, b = nn.t.values, nn.cm.values; rng = np.random.default_rng(seed)
    return float(a.sum() / b.sum()), float(np.std([a[k].sum() / b[k].sum() for k in (rng.integers(0, len(a), len(a)) for _ in range(1000))])), int(len(gq)), int(len(a))
at = {}
for f in 'oc':
    q = M[M.F == f]; r0, e0, n0, k0 = ratio(q[(q.y > 2019.4) & (q.y < 2022.2)]); r1, e1, n1, k1 = ratio(q[q.y > 2022.45])
    at[f] = dict(before=[r0, e0, n0, k0], after=[r1, e1, n1, k1], fade_mag=float(-2.5 * np.log10(r1 / r0)), fade_err=float(1.0857 * np.hypot(e0 / r0, e1 / r1)), by_telescope={})
    for tel, w in q.groupby('tel'):
        a = w[(w.y > 2019.4) & (w.y < 2022.2)]; b = w[w.y > 2022.45]
        at[f]['by_telescope'][str(tel)] = [list(ratio(a)) if len(a) >= 30 else None, list(ratio(b)) if len(b) >= 30 else None]
    for h, w in q.groupby(np.floor(q.y * 2) / 2):
        if len(w) < 20: continue
        r, e, n, k = ratio(w); rows.append(dict(survey='ATLAS', kind='half', band=f, mjd=float(w.MJD.mean()), off=float(-2.5 * np.log10(r / r0)), err=float(1.0857 * e / r), n=n, comps=3, comp_sd=np.nan))
    for h, w in q.groupby(np.floor(q.MJD / 30)):
        if len(w) < 12 or w.MJD.apply(np.floor).nunique() < 3: continue
        r, e, n, k = ratio(w)
        if r > 0.15: rows.append(dict(survey='ATLAS', kind='bin30', band=f, mjd=float(w.MJD.mean()), off=float(-2.5 * np.log10(r / r0)), err=float(1.0857 * e / r), n=n, comps=3, comp_sd=np.nan))
    z2 = q[(q.y > 2022.2) & (q.y < 2022.75)].copy(); z2['mon'] = pd.to_datetime(z2.MJD + 2400000.5, unit='D', origin='julian').dt.strftime('%Y-%m')
    at[f]['months_2022'] = {m: [round(float(-2.5 * np.log10(max(ratio(w)[0], 1e-3) / r0)), 2), round(1.0857 * ratio(w)[1] / max(ratio(w)[0], 1e-3), 2), int(len(w))] for m, w in z2.groupby('mon') if len(w) >= 8}
num['atlas'] = at
E = pd.DataFrame(rows).sort_values('mjd'); E['kind'] = E.kind.fillna('night'); E['yr'] = yr(E.mjd); E['date'] = pd.to_datetime(E.mjd + 2400000.5, unit='D', origin='julian').dt.strftime('%Y-%m-%d'); E.to_csv(f'{D}/epochs.csv', index=False)
P = E[E.survey == 'Pan-STARRS']; num['ps1_nights'] = [dict(date=r.date, band=r.band, off=round(r.off, 3), err=round(r.err, 3), n=r.n, comps=r.comps) for r in P.itertuples()]
json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
pd.set_option('display.width', 220); print(P[['date', 'band', 'off', 'err', 'n', 'comps', 'comp_sd']].round(3).to_string(index=False))
print(E[(E.survey == 'ATLAS') & (E.kind == 'half')][['date', 'band', 'off', 'err', 'n']].round(3).to_string(index=False))
print({k: v for k, v in num.items() if k.startswith('gaia')})
