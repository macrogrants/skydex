#!/usr/bin/env python
"""WDJ1005-0324 (Gaia DR4 3828408194092109312): one table of its dimmings, 2010-2025, from Pan-STARRS, Gaia and ZTF, and the figure.

    uv run --with pandas --with pyarrow --with numpy --with duckdb --with matplotlib python -I runs/dr4_Cfaint/wdj1005/assemble.py

Offsets are magnitudes fainter than the star's usual level in that survey.
  Pan-STARRS  DR2 detections, 4 arcmin cone (runs/dr4_Cfaint/vet/<id>/ps1_cone4.csv), psfQfPerfect > 0.95; comparison stars
              8+ arcsec away, within 0.75 mag, 60%+ as many detections; usual level = the star's median over the nights
              before 2013.5 (per band); each night minus the comparison stars' median offset; error = photometric error
              and comparison scatter / sqrt(n) in quadrature. y is left out.
  Gaia        DR4 epoch photometry, accepted G transits, visits = groups 4+ days apart; usual level = the 25th percentile
              of the visit medians (the star is faint too often for a median); error = scatter of the visits within 0.1
              mag of that level, divided by sqrt(transits), floor 0.03.
  ZTF         IRSA light-curve service (vet/<id>/ztf.csv), nightly medians per band, usual level = 25th percentile; for
              the figure, 30-day medians (3+ nights) with error = robust scatter / sqrt(n).
Writes epochs.csv, numbers.json and wdj1005_2010_2025.png next to this file.
"""
import json, sys, numpy as np, pandas as pd
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
sid = 3828408194092109312; D = f'{R}/runs/dr4_Cfaint/wdj1005'; V0 = f'{R}/runs/dr4_Cfaint/vet/{sid}'
c = pd.read_parquet(f'{R}/data/dr4/sample_Cfaint.parquet').set_index('source_id').loc[sid]
rsd = lambda v: float(1.4826 * np.median(np.abs(np.asarray(v, float) - np.median(v)))) if len(v) else np.nan
yr = lambda m: 2000 + (np.asarray(m, float) - 51544.5) / 365.25
rows = []; num = dict(source_id=str(sid), name=str(c.WDJ_name), G=float(c.phot_g_mean_mag), bp_rp=float(c.bp_rp), parallax=float(c.parallax), parallax_error=float(c.parallax_error), teff_H=float(c.teff_H), Pwd=float(c.Pwd))
# ---- Pan-STARRS
C = pd.read_csv(f'{V0}/ps1_cone4.csv', comment='#'); C = C[(C.psfFlux > 0) & (C.psfQfPerfect > 0.95)].copy()
C['mag'] = -2.5 * np.log10(C.psfFlux / 3631); C['e'] = np.hypot(1.0857 * C.psfFluxErr / C.psfFlux, 0.02); C['night'] = np.floor(C.obsTime); C['yr'] = yr(C.obsTime)
dt = 2012.0 - 2017.5; ra0 = c.ra + c.pmra * dt / 3.6e6 / np.cos(np.radians(c.dec)); dec0 = c.dec + c.pmdec * dt / 3.6e6
ob = C.groupby(['objID', 'filterID']).agg(n=('mag', 'size'), m=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index(); ob['sep'] = np.hypot((ob.ra - ra0) * np.cos(np.radians(dec0)), ob.dec - dec0) * 3600
for f, b in ((1, 'g'), (2, 'r'), (3, 'i'), (4, 'z')):
    q = ob[ob.filterID == f]; near = q[q.sep < 1.5].sort_values('n')
    if not len(near): continue
    tid = int(near.objID.iloc[-1]); tn, tm = int(near.n.iloc[-1]), float(near.m.iloc[-1]); cm = q[(q.sep > 8) & (q.n >= 0.6 * tn) & ((q.m - tm).abs() < 0.75)]
    x = C[(C.filterID == f) & C.objID.isin([tid] + cm.objID.tolist())].copy(); pre = x[x.yr < 2013.5]; x['dev'] = x.mag - x.objID.map(pre.groupby('objID').mag.median())
    for night, w in x.groupby('night'):
        tt = w[w.objID == tid].dropna(subset=['dev']); cc = w[w.objID != tid].groupby('objID').dev.mean().dropna()
        if not len(tt) or len(cc) < 3: continue
        rows.append(dict(survey='Pan-STARRS', band=b, mjd=float(tt.obsTime.mean()), off=float(np.average(tt.dev, weights=1 / tt.e ** 2) - np.median(cc)), err=float(np.hypot(max((1 / tt.e ** 2).sum() ** -0.5, 0.02), rsd(cc) / np.sqrt(len(cc)))), n=int(len(tt)), comps=int(len(cc)), comp_sd=rsd(cc)))
# ---- Gaia
lc = dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[sid]); g = lc[(lc.source_id == sid) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t').copy(); g['visit'] = (g.t.diff() > 4).cumsum(); g['mjd'] = 55197.0 + g.t
Vg = g.groupby('visit').agg(mjd=('mjd', 'mean'), n=('g', 'size'), G=('g', 'median'), lo=('g', 'min'), hi=('g', 'max')).reset_index(drop=True); base = float(np.percentile(Vg.G, 25)); Vg['off'] = Vg.G - base; sd = rsd(Vg[Vg.off.abs() < 0.1].off)
num.update(gaia_transits=int(len(g)), gaia_visits=int(len(Vg)), gaia_level=base, gaia_quiet_sd=sd, gaia_faint_visits=int((Vg.off > 0.15).sum()))
for v in Vg.itertuples(): rows.append(dict(survey='Gaia', band='G', mjd=v.mjd, off=v.off, err=max(sd / np.sqrt(v.n), 0.03), n=int(v.n), comps=0, comp_sd=np.nan))
# ---- ZTF
z = pd.read_csv(f'{V0}/ztf.csv'); z['night'] = np.floor(z.mjd); zb = []
for f, w in z.groupby('filtercode'):
    N = w.groupby('night').agg(mjd=('mjd', 'mean'), m=('mag', 'median'), n=('mag', 'size'), e=('magerr', 'median')).reset_index(); b = float(np.percentile(N.m, 25)); N['off'] = N.m - b; num[f'ztf_{f[1]}_nights'] = int(len(N)); num[f'ztf_{f[1]}_level'] = b; num[f'ztf_{f[1]}_faint_nights_0.3'] = int((N.off > 0.3).sum())
    for v in N.itertuples(): rows.append(dict(survey='ZTF', band=f[1], mjd=v.mjd, off=v.off, err=float(v.e / np.sqrt(v.n)), n=int(v.n), comps=0, comp_sd=np.nan))
    N['bin'] = np.floor(N.mjd / 30); B = N.groupby('bin').agg(mjd=('mjd', 'mean'), off=('off', 'median'), n=('off', 'size'), sd=('off', lambda v: rsd(v.values))).reset_index(); B = B[B.n >= 3]; B['band'] = f[1]; B['err'] = (B.sd / np.sqrt(B.n)).clip(lower=0.03); zb.append(B)
ZB = pd.concat(zb)
E = pd.DataFrame(rows).sort_values('mjd'); E['yr'] = yr(E.mjd); E['date'] = pd.to_datetime(E.mjd + 2400000.5, unit='D', origin='julian').dt.strftime('%Y-%m-%d'); E.to_csv(f'{D}/epochs.csv', index=False)
P = E[E.survey == 'Pan-STARRS']; num['ps1_nights'] = [dict(date=r.date, band=r.band, off=round(r.off, 3), err=round(r.err, 3), n=r.n, comps=r.comps) for r in P.itertuples()]
Gv = E[E.survey == 'Gaia']; num['gaia_visits_list'] = [dict(date=r.date, off=round(r.off, 3), n=r.n) for r in Gv.itertuples()]
json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
pd.set_option('display.width', 200); print(P[['date', 'band', 'off', 'err', 'n', 'comps', 'comp_sd']].round(3).to_string(index=False)); print({k: v for k, v in num.items() if not isinstance(v, list)})
# ---- figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from datetime import datetime, timedelta
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'; INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
dtm = lambda m: [datetime(1858, 11, 17) + timedelta(days=float(x)) for x in m]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 9.0)); fig.patch.set_facecolor('white'); MK = {'g': 'o', 'r': 's', 'i': '^', 'z': 'D'}
P = P[P.err < 0.15]
def draw(ax, date=False, lab=True):
    X = (lambda d: dtm(d.mjd)) if date else (lambda d: yr(d.mjd))
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS); ax.axhline(0, color=AXIS, lw=1.0, zorder=1)
    for b, fc in (('g', 'white'), ('r', ORANGE)):
        q = ZB[ZB.band == b]; ax.errorbar(X(q), q.off, yerr=q.err, fmt='none', ecolor=ORANGE, elinewidth=0.8, alpha=0.6, zorder=2)
        ax.scatter(X(q), q.off, s=30, facecolor=fc, edgecolor=ORANGE, linewidth=1.1, zorder=3, label=f'ZTF {b}, 30-day medians' if lab else None)
    ax.errorbar(X(Gv), Gv.off, yerr=Gv.err, fmt='none', ecolor=BLUE, elinewidth=0.8, alpha=0.6, zorder=3); ax.scatter(X(Gv), Gv.off, s=28, color=BLUE, edgecolor='white', linewidth=0.6, zorder=4, label='Gaia G, one point per visit' if lab else None)
    for b, mk in MK.items():
        q = P[P.band == b]; ax.errorbar(X(q), q.off, yerr=q.err, fmt='none', ecolor=AQUA, elinewidth=0.9, alpha=0.8, zorder=3); ax.scatter(X(q), q.off, s=56, marker=mk, color=AQUA, edgecolor='white', linewidth=0.8, zorder=5, label=f'Pan-STARRS {b}' if lab else None)
    ax.set_ylim(2.1, -0.4); ax.set_ylabel('mag fainter than usual', fontsize=9.5)
draw(a1); a1.set_xlim(2009.8, 2026.0); a1.set_xticks(range(2010, 2026)); a1.legend(loc='lower right', ncol=4, frameon=False, fontsize=9.2, handletextpad=0.3, columnspacing=1.2)
a1.set_title('2010 to 2025', loc='left', fontsize=10.5, color=INK2, pad=6)
draw(a2, date=True, lab=False); a2.set_xlim(datetime(2013, 9, 1), datetime(2015, 2, 10)); a2.xaxis.set_major_locator(mdates.MonthLocator(interval=2)); a2.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
a2.set_title('September 2013 to February 2015', loc='left', fontsize=10.5, color=INK2, pad=6)
L = dict(fontsize=9.5, color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
ev = P[(P.yr > 2013.9) & (P.yr < 2014.4)].sort_values('mjd')
for r, (dx, dy) in zip(ev.itertuples(), ((18, 0.0), (-58, 0.35), (-40, -0.32), (18, 0.32), (16, -0.30), (12, 0.35))):
    t = datetime(1858, 11, 17) + timedelta(days=r.mjd); a2.annotate(f"{r.band}, {t.strftime('%-d %b')}", xy=(t, r.off), xytext=(t + timedelta(days=dx), r.off + dy), **L)
fig.suptitle('WDJ1005−0324: a deep dimming in Pan-STARRS in early 2014, before the dips Gaia and ZTF recorded', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.938, 'White dwarf candidate at about 400 pc (Gaia DR4 3828408194092109312). Pan-STARRS has it near its usual level from 2010 to\n'
         'early 2013, then 1.6 mag below it on 4 January 2014 and 0.5 to 0.8 mag below on four nights through 17 April, against 17 to 55 stars of\n'
         'similar brightness on the same exposures. Gaia then has it 0.2 to 0.6 mag faint on 11 of 29 visits (2015 to 2019) and ZTF often faint\n'
         'from 2019 to 2022. Down is fainter.', ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.79, bottom=0.05, hspace=0.28); fig.savefig(f'{D}/wdj1005_2010_2025.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj1005_2010_2025.png')
