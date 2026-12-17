#!/usr/bin/env python
"""WDJ0551-1230 (Gaia DR4 2998557775919008384): one table of the 2014-15 dimming from Gaia DR4 and Pan-STARRS DR2.

    uv run --with pandas --with pyarrow --with numpy --with duckdb python -I runs/dr4_Cfaint/wdj0551/assemble.py

Gaia: accepted transits outside the run's bad intervals, grouped into visits (gap > 4 d); offsets are visit medians minus
the median of the visits after 2015.5 (G, BP, RP separately); the error of a visit is the robust scatter of those later
visits (per band).
Pan-STARRS: detections from the 4 arcmin cone (runs/dr4_Cfaint/vet/<id>/ps1_cone4.csv), psfQfPerfect > 0.95; comparison
stars 8+ arcsec away, within 0.75 mag, with 60%+ as many detections; each night's target offset from the star's own
median over the nights before 2014.5, minus the comparison stars' median offset that night (their offsets taken from
their own medians over the same nights). Error = target's photometric error and the comparison stars' scatter / sqrt(n),
in quadrature. Writes epochs.csv and numbers.json next to this file.
"""
import json, sys, numpy as np, pandas as pd
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
sid = 2998557775919008384; D = f'{R}/runs/dr4_Cfaint/wdj0551'
c = pd.read_parquet(f'{R}/data/dr4/sample_B.parquet').set_index('source_id').loc[sid]
rsd = lambda v: float(1.4826 * np.median(np.abs(np.asarray(v, float) - np.median(v)))) if len(v) else np.nan
yr = lambda m: 2000 + (np.asarray(m, float) - 51544.5) / 365.25
rows = []; num = dict(source_id=str(sid), name=str(c.WDJ_name), G=float(c.phot_g_mean_mag), bp_rp=float(c.bp_rp), parallax=float(c.parallax), parallax_error=float(c.parallax_error), teff_H=float(c.teff_H), M_G=float(c.phot_g_mean_mag + 5 * np.log10(c.parallax / 100)))
# ---- Gaia
BAD = pd.read_csv(f'{R}/runs/dr4_Cfaint/bad_intervals_used.csv', comment='#').to_numpy()
lc = dr4io.load(f'{R}/data/dr4/epoch_B', ids=[sid]); g = lc[(lc.source_id == sid) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t').copy()
bad = np.zeros(len(g), bool)
for a, b in BAD: bad |= (g.t.values > a) & (g.t.values < b)
num['gaia_transits'] = int(len(g)); num['gaia_in_bad_intervals'] = int(bad.sum())
g['visit'] = (g.t.diff() > 4).cumsum(); g['mjd'] = 55197.0 + g.t
V = g.groupby('visit').agg(mjd=('mjd', 'mean'), n=('g', 'size'), G=('g', 'median'), BP=('bp', 'median'), RP=('rp', 'median'), inbad=('t', lambda t: bool(np.any([(t.values > a) & (t.values < b) for a, b in BAD])))).reset_index(drop=True)
V['yr'] = yr(V.mjd); late = V[V.yr > 2015.5]
for b in ('G', 'BP', 'RP'):
    base = late[b].median(); sd = rsd(late[b].dropna()); num[f'gaia_{b}_base'] = float(base); num[f'gaia_{b}_late_sd'] = sd; num[f'gaia_{b}_late_n'] = int(late[b].notna().sum())
    for v in V.itertuples():
        if np.isfinite(getattr(v, b)): rows.append(dict(survey='Gaia', band=b, mjd=v.mjd, yr=v.yr, off=getattr(v, b) - base, err=sd, n=int(v.n), comps=0, note='in a noisy Gaia interval' if v.inbad else ''))
num['gaia_late_visits'] = int(len(late)); num['gaia_late_G_range'] = [float((late.G - late.G.median()).min()), float((late.G - late.G.median()).max())]
# ---- Pan-STARRS
C = pd.read_csv(f'{R}/runs/dr4_Cfaint/vet/{sid}/ps1_cone4.csv', comment='#'); C = C[(C.psfFlux > 0) & (C.psfQfPerfect > 0.95)].copy()
C['mag'] = -2.5 * np.log10(C.psfFlux / 3631); C['e'] = np.hypot(1.0857 * C.psfFluxErr / C.psfFlux, 0.02); C['night'] = np.floor(C.obsTime); C['yr'] = yr(C.obsTime)
dt = 2012.0 - 2017.5; ra0 = c.ra + c.pmra * dt / 3.6e6 / np.cos(np.radians(c.dec)); dec0 = c.dec + c.pmdec * dt / 3.6e6
ob = C.groupby(['objID', 'filterID']).agg(n=('mag', 'size'), m=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index(); ob['sep'] = np.hypot((ob.ra - ra0) * np.cos(np.radians(dec0)), ob.dec - dec0) * 3600
for f, b in ((1, 'g'), (2, 'r'), (3, 'i'), (4, 'z'), (5, 'y')):
    q = ob[ob.filterID == f]; near = q[q.sep < 1.5].sort_values('n')
    if not len(near): continue
    tid = int(near.objID.iloc[-1]); tn, tm = int(near.n.iloc[-1]), float(near.m.iloc[-1]); cm = q[(q.sep > 8) & (q.n >= 0.6 * tn) & ((q.m - tm).abs() < 0.75)]
    x = C[(C.filterID == f) & C.objID.isin([tid] + cm.objID.tolist())].copy(); pre = x[x.yr < 2014.5]
    x['dev'] = x.mag - x.objID.map(pre.groupby('objID').mag.median())
    for night, w in x.groupby('night'):
        tt = w[w.objID == tid]; cc = w[w.objID != tid].groupby('objID').dev.mean().dropna()
        if not len(tt) or len(cc) < 3: continue
        off = float(np.average(tt.dev, weights=1 / tt.e ** 2) - np.median(cc)); err = float(np.hypot(max((1 / tt.e ** 2).sum() ** -0.5, 0.02), rsd(cc) / np.sqrt(len(cc))))
        rows.append(dict(survey='Pan-STARRS', band=b, mjd=float(tt.obsTime.mean()), yr=float(yr(tt.obsTime.mean())), off=off, err=err, n=int(len(tt)), comps=int(len(cc)), note=f'comparison scatter {rsd(cc):.3f}'))
E = pd.DataFrame(rows).sort_values('mjd'); E['date'] = pd.to_datetime(E.mjd + 2400000.5, unit='D', origin='julian').dt.strftime('%Y-%m-%d'); E.to_csv(f'{D}/epochs.csv', index=False)
P = E[E.survey == 'Pan-STARRS']; pre = P[P.yr < 2014.5]; ev = P[P.yr > 2014.5]
num.update(ps1_pre_nights=int(len(pre)), ps1_pre_first=str(pre.date.min()), ps1_pre_last=str(pre.date.max()), ps1_pre_max_abs=float(pre.off.abs().max()), ps1_pre_sd=rsd(pre.off), ps1_event=[dict(date=r.date, band=r.band, off=round(r.off, 3), err=round(r.err, 3), n=r.n, comps=r.comps) for r in ev.itertuples()])
Gv = E[(E.survey == 'Gaia') & (E.band == 'G')]; num['gaia_event'] = [dict(date=r.date, yr=round(r.yr, 3), off=round(r.off, 3), n=r.n, **{b: (round(float(E[(E.survey == 'Gaia') & (E.band == b) & (E.mjd == r.mjd)].off.iloc[0]), 3) if len(E[(E.survey == 'Gaia') & (E.band == b) & (E.mjd == r.mjd)]) else None) for b in ('BP', 'RP')}, note=r.note) for r in Gv[Gv.yr < 2015.5].itertuples()]
num['gaia_first_normal'] = str(Gv[Gv.yr > 2015.5].date.min()); json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
pd.set_option('display.width', 200)
print(json.dumps(num, indent=1)); print(E[(E.yr > 2013.9) & (E.yr < 2015.8)].round(3).to_string(index=False))
