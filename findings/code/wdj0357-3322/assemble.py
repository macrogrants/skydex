#!/usr/bin/env python
"""WDJ0357+3322 (Gaia DR4 218466676905945088): one table of its brightness from 2010 to 2026 in five surveys.

    uv run --with pandas --with pyarrow --with numpy --with duckdb python -I runs/dr4_Cfaint/wdj0357/assemble.py

Every value is "magnitudes brighter than the quiet level" (positive = brighter), the quiet level being the survey's own
median over 2018.4-2022.4 for Gaia (2018.4-2020.0, where its public data end), ZTF and ATLAS, and over 2012.0-2013.5 for
Pan-STARRS (which stopped in early 2015).
  Pan-STARRS  DR2 detections in a 4 arcmin cone (runs/dr4_Cfaint/vet/<id>/ps1_cone4.csv), psfQfPerfect > 0.95; each night
              corrected by the median offset of comparison stars (8+ arcsec away, within 0.75 mag, 60%+ as many
              detections); error = photometric error and comparison scatter / sqrt(n) in quadrature.
  Gaia        DR4 epoch photometry, accepted G transits outside the run's bad intervals, visits = groups 4+ days apart.
  ZTF         IRSA light-curve service (vet/<id>/ztf.csv), nightly medians per band; the same for comparison stars
              (vet/<id>/ztf_comp*.csv) to give the null.
  ATLAS       forced photometry on the images themselves (data/atlas/wdj0357+3322_reduced.txt), usual cuts (duJy < 60,
              err == 0, chi/N < 3, mag5sig > 18.5), nightly medians per telescope and filter, each telescope against its
              own quiet level, then 30-day medians over telescopes. Comparison stars (data/atlas/comp0357_*_reduced.txt)
              are treated the same way when present.
Writes epochs.csv and numbers.json next to this file.
"""
import glob, json, os, sys, numpy as np, pandas as pd
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
sid = 218466676905945088; D = f'{R}/runs/dr4_Cfaint/wdj0357'; V = f'{R}/runs/dr4_Cfaint/vet/{sid}'
c = pd.read_parquet(f'{R}/data/dr4/sample_B.parquet').set_index('source_id').loc[sid]
rsd = lambda v: float(1.4826 * np.median(np.abs(np.asarray(v, float) - np.median(v)))) if len(v) else np.nan
yr = lambda m: 2000 + (np.asarray(m, float) - 51544.5) / 365.25
rows = []; num = dict(source_id=str(sid), name=str(c.WDJ_name), G=float(c.phot_g_mean_mag), bp_rp=float(c.bp_rp), parallax=float(c.parallax), parallax_error=float(c.parallax_error), teff_H=float(c.teff_H), Pwd=float(c.Pwd), M_G=float(c.phot_g_mean_mag + 5 * np.log10(c.parallax / 100)))
# ---- Pan-STARRS
C = pd.read_csv(f'{V}/ps1_cone4.csv', comment='#'); C = C[(C.psfFlux > 0) & (C.psfQfPerfect > 0.95)].copy()
C['mag'] = -2.5 * np.log10(C.psfFlux / 3631); C['e'] = np.hypot(1.0857 * C.psfFluxErr / C.psfFlux, 0.02); C['night'] = np.floor(C.obsTime); C['yr'] = yr(C.obsTime)
dt = 2012.0 - 2017.5; ra0 = c.ra + c.pmra * dt / 3.6e6 / np.cos(np.radians(c.dec)); dec0 = c.dec + c.pmdec * dt / 3.6e6
ob = C.groupby(['objID', 'filterID']).agg(n=('mag', 'size'), m=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index(); ob['sep'] = np.hypot((ob.ra - ra0) * np.cos(np.radians(dec0)), ob.dec - dec0) * 3600
for f, b in ((1, 'g'), (2, 'r'), (3, 'i'), (4, 'z'), (5, 'y')):
    q = ob[ob.filterID == f]; near = q[q.sep < 1.5].sort_values('n')
    if not len(near): continue
    tid = int(near.objID.iloc[-1]); tn, tm = int(near.n.iloc[-1]), float(near.m.iloc[-1]); cm = q[(q.sep > 8) & (q.n >= 0.6 * tn) & ((q.m - tm).abs() < 0.75)]
    x = C[(C.filterID == f) & C.objID.isin([tid] + cm.objID.tolist())].copy(); ref = x[(x.yr > 2012.0) & (x.yr < 2013.5)]
    x['dev'] = x.mag - x.objID.map(ref.groupby('objID').mag.median())
    for night, w in x.groupby('night'):
        tt = w[w.objID == tid].dropna(subset=['dev']); cc = w[w.objID != tid].groupby('objID').dev.mean().dropna()
        if not len(tt) or len(cc) < 3: continue
        off = float(np.average(tt.dev, weights=1 / tt.e ** 2) - np.median(cc)); err = float(np.hypot(max((1 / tt.e ** 2).sum() ** -0.5, 0.02), rsd(cc) / np.sqrt(len(cc))))
        rows.append(dict(survey='Pan-STARRS', band=b, mjd=float(tt.obsTime.mean()), brighter=-off, err=err, n=int(len(tt)), comps=int(len(cc)), comp_sd=rsd(cc)))
# ---- Gaia
BAD = pd.read_csv(f'{R}/runs/dr4_Cfaint/bad_intervals_used.csv', comment='#').to_numpy()
lc = dr4io.load(f'{R}/data/dr4/epoch_B', ids=[sid]); g = lc[(lc.source_id == sid) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t').copy(); bad = np.zeros(len(g), bool)
for a, b in BAD: bad |= (g.t.values > a) & (g.t.values < b)
g = g[~bad].copy(); g['visit'] = (g.t.diff() > 4).cumsum(); g['mjd'] = 55197.0 + g.t
Vg = g.groupby('visit').agg(mjd=('mjd', 'mean'), n=('g', 'size'), G=('g', 'median')).reset_index(drop=True); Vg['yr'] = yr(Vg.mjd)
base = Vg[Vg.yr > 2018.4].G.median(); sd = rsd(Vg[Vg.yr > 2018.4].G); num.update(gaia_visits=int(len(Vg)), gaia_quiet_G=float(base), gaia_quiet_sd=sd, gaia_quiet_n=int((Vg.yr > 2018.4).sum()))
for v in Vg.itertuples(): rows.append(dict(survey='Gaia', band='G', mjd=v.mjd, brighter=base - v.G, err=max(sd, 0.01), n=int(v.n), comps=0, comp_sd=np.nan))
# ---- ZTF
def ztf_nights(fn):
    z = pd.read_csv(fn); z['night'] = np.floor(z.mjd); z['yr'] = yr(z.mjd); out = {}
    for f, q in z.groupby('filtercode'):
        N = q.groupby('night').agg(mjd=('mjd', 'mean'), m=('mag', 'median'), n=('mag', 'size'), e=('magerr', lambda v: np.median(v) / np.sqrt(len(v)))).reset_index(); N['yr'] = yr(N.mjd)
        N['brighter'] = N[(N.yr > 2018.4) & (N.yr < 2022.4)].m.median() - N.m; out[f[1]] = N
    return out
Z = ztf_nights(f'{V}/ztf.csv')
for b, N in Z.items():
    for v in N.itertuples(): rows.append(dict(survey='ZTF', band=b, mjd=v.mjd, brighter=v.brighter, err=float(v.e), n=int(v.n), comps=0, comp_sd=np.nan))
season = lambda y: np.floor(np.asarray(y) - 0.42).astype(int)
zt = {b: N.assign(s=season(N.yr)).groupby('s').brighter.median().round(3).to_dict() for b, N in Z.items()}; num['ztf_target_by_season'] = {b: {str(k): float(v) for k, v in d.items()} for b, d in zt.items()}
zc = {}
for fn in sorted(glob.glob(f'{V}/ztf_comp*.csv')):
    for b, N in ztf_nights(fn).items(): zc.setdefault(b, {})[os.path.basename(fn)[4:-4]] = {str(k): float(v) for k, v in N.assign(s=season(N.yr)).groupby('s').brighter.median().round(3).to_dict().items()}
num['ztf_comps_by_season'] = zc
# ---- ATLAS
def atlas_nights(fn):
    d = pd.read_csv(fn, sep=r'\s+').rename(columns={'###MJD': 'MJD'}); d['tel'] = d.Obs.str[:3]
    q = d[(d.duJy < 60) & (d.duJy > 0) & (d.err == 0) & (d['chi/N'] < 3) & (d.mag5sig > 18.5) & (d.uJy.abs() < 2000)].copy(); q['night'] = np.floor(q.MJD)
    N = q.groupby(['F', 'tel', 'night']).agg(mjd=('MJD', 'mean'), f=('uJy', 'median'), n=('uJy', 'size')).reset_index(); N['yr'] = yr(N.mjd)
    b = N[(N.yr > 2018.4) & (N.yr < 2022.4)].groupby(['F', 'tel']).f.median().rename('base'); N = N.join(b, on=['F', 'tel']).dropna(subset=['base']); N = N[N.f > 0.2 * N.base].copy()
    N['brighter'] = 2.5 * np.log10(N.f / N.base); return N, len(d), len(q)
A, n_all, n_cut = atlas_nights(f'{R}/data/atlas/wdj0357+3322_reduced.txt'); num.update(atlas_rows=int(n_all), atlas_rows_after_cuts=int(n_cut), atlas_last_date=str(pd.to_datetime(A.mjd.max() + 2400000.5, unit='D', origin='julian').date()))
def atlas_bins(N, days=30):
    N = N.assign(bin=np.floor(N.mjd / days)); g = N.groupby(['F', 'bin']).agg(mjd=('mjd', 'mean'), brighter=('brighter', 'median'), n=('brighter', 'size'), sd=('brighter', lambda v: rsd(v.values))).reset_index(); g = g[g.n >= 4].copy(); g['err'] = (g.sd / np.sqrt(g.n)).clip(lower=0.015); return g
for v in atlas_bins(A).itertuples(): rows.append(dict(survey='ATLAS', band=v.F, mjd=v.mjd, brighter=v.brighter, err=float(v.err), n=int(v.n), comps=0, comp_sd=np.nan))
num['atlas_target_by_season'] = {F: {str(k): float(v) for k, v in q.assign(s=season(q.yr)).groupby('s').brighter.median().round(3).to_dict().items()} for F, q in A.groupby('F')}
num['atlas_target_flux_by_season'] = {F: {str(k): float(v) for k, v in q.assign(s=season(q.yr)).groupby('s').f.median().round(1).to_dict().items()} for F, q in A.groupby('F')}
ac = {}
for fn in sorted(glob.glob(f'{R}/data/atlas/comp0357_*_reduced.txt')):
    N, _, _ = atlas_nights(fn)
    for F, q in N.groupby('F'): ac.setdefault(F, {})[os.path.basename(fn)[:10]] = {str(k): float(v) for k, v in q.assign(s=season(q.yr)).groupby('s').brighter.median().round(3).to_dict().items()}
num['atlas_comps_by_season'] = ac
E = pd.DataFrame(rows).sort_values('mjd'); E['yr'] = yr(E.mjd); E['date'] = pd.to_datetime(E.mjd + 2400000.5, unit='D', origin='julian').dt.strftime('%Y-%m-%d'); E.to_csv(f'{D}/epochs.csv', index=False)
P = E[E.survey == 'Pan-STARRS']; num['ps1_nights'] = [dict(date=r.date, band=r.band, brighter=round(r.brighter, 3), err=round(r.err, 3), n=r.n, comps=r.comps) for r in P.itertuples()]
Gv = E[E.survey == 'Gaia']; num['gaia_by_year'] = {str(int(k)): float(v) for k, v in Gv.assign(y=np.floor(Gv.yr)).groupby('y').brighter.median().round(3).to_dict().items()}
json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
pd.set_option('display.width', 220)
print('Pan-STARRS nights (brighter than its 2012.0-2013.5 level):'); print(P[['date', 'band', 'brighter', 'err', 'n', 'comps', 'comp_sd']].round(3).to_string(index=False))
for k in ('gaia_by_year', 'ztf_target_by_season', 'ztf_comps_by_season', 'atlas_target_by_season', 'atlas_target_flux_by_season', 'atlas_comps_by_season', 'atlas_last_date', 'gaia_quiet_sd'): print(k, num[k])
z = Z['r']; print('ZTF r nights MJD 59890-60000:', ' '.join(f'{v.mjd:.1f}:{v.brighter:+.2f}' for v in z[(z.mjd > 59890) & (z.mjd < 60000)].itertuples())); z = Z['g']; print('ZTF g nights MJD 59890-60000:', ' '.join(f'{v.mjd:.1f}:{v.brighter:+.2f}' for v in z[(z.mjd > 59890) & (z.mjd < 60000)].itertuples()))
a = A[(A.F == 'o') & (A.mjd > 59880) & (A.mjd < 60050)]; print('ATLAS o nights MJD 59880-60050:', ' '.join(f'{v.mjd:.1f}:{v.brighter:+.2f}' for v in a.sort_values('mjd').itertuples()))
