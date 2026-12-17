"""WDJ1919-1102: quoted numbers (numbers.json) and the figure (wdj1919_fade.png).

    uv run --with pandas --with pyarrow --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj1919/make_figure.py

Inputs (all made earlier): Gaia DR4 transits of the white dwarf (data/dr4/epoch_Cfaint) and of the star 3.1" away
(gaia_neighbour.parquet), Pan-STARRS DR2 detections (ps1_detections.csv), ZTF DR light curves within 25" (ztf_field60.csv; only exposures where the two stars are listed separately are used),
and ATLAS forced photometry on difference images (data/atlas/wdj1919-1102_diff.txt).
Magnitude differences are positive when the white dwarf is fainter.
"""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
D = f'{R}/runs/dr4_Cfaint/wdj1919'
T, RA, DEC = 4199728320364746240, 289.94126, -11.04064
rng = np.random.default_rng(1919)
num = {}

def boot(a, b, n=2000):
    a, b = np.asarray(a), np.asarray(b)
    return float(np.std([np.median(rng.choice(b, len(b))) - np.median(rng.choice(a, len(a))) for _ in range(n)]))

# ---------------- Gaia
def good(g):
    g = g[~g.phot_reject & np.isfinite(g.g)].copy(); g['yr'] = 2010 + g.t / 365.25; return g.sort_values('yr')
gt = good(dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[T])); gn = good(dr4io.standardise(pd.read_parquet(f'{D}/gaia_neighbour.parquet')))
B0, B1, F0, F1 = 2014.5, 2017.95, 2018.45, 2020.1
for nm, g in (('target', gt), ('neighbour', gn)):
    a, b = g[(g.yr > B0) & (g.yr < B1)].g, g[(g.yr > F0) & (g.yr < F1)].g
    num[f'gaia_{nm}'] = dict(before_median=round(float(a.median()), 3), before_n=int(len(a)), before_sd=round(float(1.4826 * np.median(np.abs(a - a.median()))), 3),
                             after_median=round(float(b.median()), 3), after_n=int(len(b)), change=round(float(b.median() - a.median()), 3), change_err=round(boot(a, b), 3))
edge = gt[(gt.yr > 2017.3) & (gt.yr < 2018.7)]
num['gaia_onset_transits'] = [(round(float(y), 3), round(float(m), 3)) for y, m in zip(edge.yr, edge.g)]
num['gaia_windows'] = dict(before=[B0, B1], after=[F0, F1])
# ---------------- Pan-STARRS
p = pd.read_csv(f'{D}/ps1_detections.csv')
p['sep'] = np.hypot((p.ra - RA) * np.cos(np.radians(DEC)), p.dec - DEC) * 3600
p = p[(p.psfFlux > 0) & (p.psfQfPerfect > 0.9)].copy(); p['mag'] = -2.5 * np.log10(p.psfFlux / 3631.0); p['yr'] = 2000 + (p.obsTime - 51544.5) / 365.25
ps = {}
for fid, band in ((1, 'g'), (2, 'r'), (3, 'i')):
    q = p[p.filterID == fid]; t, n = q[q.sep < 1.2], q[q.sep.between(2.2, 4.0)]
    d = (t.groupby(np.floor(t.yr)).mag.median() - n.groupby(np.floor(n.yr)).mag.median()).dropna()
    ps[band] = d
    num[f'ps1_{band}'] = dict(target_median=round(float(t.mag.median()), 3), target_sd=round(float(t.mag.std()), 3), target_n=int(len(t)), years=[float(t.yr.min().round(2)), float(t.yr.max().round(2))],
                              diff_by_year={int(k): round(float(v), 3) for k, v in d.items()}, diff_mean=round(float(d.mean()), 3), diff_sd=round(float(d.std()), 3) if len(d) > 1 else None)
# ---------------- ZTF
z = pd.read_csv(f'{R}/runs/dr4_Cfaint/vet/{T}/ztf_field60.csv'); z = z[z.catflags == 0].copy()
z['yr'] = 2000 + (z.mjd - 51544.5) / 365.25
o = z.groupby(['oid', 'filtercode', 'field']).agg(n=('mag', 'size'), mag=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index()
o['sep'] = np.hypot((o.ra - RA) * np.cos(np.radians(DEC)), o.dec - DEC) * 3600
ztf = {}
for band in ('zr', 'zg'):
    ob = o[(o.filtercode == band) & (o.field == 385) & (o.n >= 150)]
    t = ob[ob.sep < 1.0].iloc[0]; nb = ob[ob.sep.between(2.5, 3.6)].iloc[0]; comps = ob[(ob.sep > 8) & (np.abs(ob.mag - t.mag) < 0.8)]
    piv = z[z.oid.isin([t.oid, nb.oid] + comps.oid.tolist())].pivot_table(index='expid', columns='oid', values='mag')
    meta = z.drop_duplicates('expid').set_index('expid')[['yr', 'mjd']].reindex(piv.index)
    ens = (piv[comps.oid.tolist()] - piv[comps.oid.tolist()].median()).median(axis=1)
    e = pd.DataFrame({'yr': meta.yr, 'night': np.floor(meta.mjd), 'target': piv[t.oid] - ens, 'neighbour': piv[nb.oid] - ens, 'diff': piv[t.oid] - piv[nb.oid]})
    n_all = int(e.target.notna().sum())
    e = e.dropna(subset=['target', 'neighbour'])      # only exposures where ZTF lists the two stars separately: when it
    # merges them (poor seeing) the 'white dwarf' reads 0.3 to 0.4 mag too bright
    num[f'ztf_{band[1]}_exposures'] = dict(white_dwarf_measured=n_all, both_stars_measured=int(len(e)))
    nightly = e.groupby('night').median().reset_index(); nightly['h'] = np.floor(nightly.yr * 2) / 2
    hy = nightly.groupby('h').agg(yr=('yr', 'mean'), target=('target', 'median'), n=('target', 'count'), neighbour=('neighbour', 'median'), diff=('diff', 'median'), nd=('diff', 'count'))
    hy = hy[hy.n >= 4]
    tm, nm_ = hy.target - hy.target.median(), hy.neighbour - hy.neighbour.median()
    num[f'ztf_{band[1]}'] = dict(n_comparison=int(len(comps)), target_median_mag=round(float(t.mag), 2), neighbour_median_mag=round(float(nb.mag), 2), nights=int(nightly.target.notna().sum()),
                                 target_halfyear=dict(zip([float(x) for x in hy.index], tm.round(3).tolist())), neighbour_halfyear=dict(zip([float(x) for x in hy.index], nm_.round(3).tolist())),
                                 target_span=round(float(tm.max() - tm.min()), 3), neighbour_span=round(float(nm_.max() - nm_.min()), 3),
                                 diff_halfyear=dict(zip([float(x) for x in hy.index], hy['diff'].round(3).tolist())))
    ztf[band] = (nightly, hy)
# two-window test in r: faintest year against the last year
nr = ztf['zr'][0]
a, b = nr[(nr.yr > 2025.0) & (nr.yr < 2026.0)], nr[(nr.yr > 2021.0) & (nr.yr < 2022.0)]
num['ztf_r_2021_minus_2025'] = dict(target=round(float(b.target.median() - a.target.median()), 3), target_err=round(boot(a.target.dropna(), b.target.dropna()), 3),
                                     neighbour=round(float(b.neighbour.median() - a.neighbour.median()), 3), neighbour_err=round(boot(a.neighbour.dropna(), b.neighbour.dropna()), 3),
                                     nights=[int(a.target.notna().sum()), int(b.target.notna().sum())])
# ---------------- ATLAS: photometry on difference images (steady neighbours subtract out). ATLAS replaced its reference
# images near MJD 58417 (2018-10-26) and 58882 (2020-02-03), so levels are comparable only inside one reference era.
atl = None
ap = f'{R}/data/atlas/wdj1919-1102_diff.txt'
if os.path.exists(ap):
    A = pd.read_csv(ap, sep=r'\s+').rename(columns={'###MJD': 'MJD'})
    A['yr'] = 2000 + (A.MJD - 51544.5) / 365.25; A['unit'] = A.Obs.str[:3]
    A = A[(A.duJy < 60) & (A.duJy > 0) & (A.err == 0) & (A['chi/N'] < 3) & (A.mag5sig > 18.5) & (A.uJy.abs() < 500)].copy()
    A['night'] = np.floor(A.MJD)
    A['era'] = np.select([A.MJD < 58206, A.MJD < 58257, A.MJD < 58417, A.MJD < 58882], ['A', 'x', 'B', 'C'], 'D')
    def med(v):
        v = np.asarray(v); return float(np.median(v)), float(1.253 * 1.4826 * np.median(np.abs(v - np.median(v))) / np.sqrt(len(v))), int(len(v))
    num['atlas'] = dict(note='difference flux in microjansky, median of nightly medians, error, nights; eras A = 2015-17 before the drop, B = 2018-05-19 to 2018-10-26 (same reference as A), D = from 2020-02-03')
    for f in ('o', 'c'):
        n = A[A.F == f].groupby(['unit', 'night']).agg(era=('era', 'first'), yr=('yr', 'mean'), f=('uJy', 'median')).reset_index()
        per, ch = {}, []
        for u in sorted(n.unit.unique()):
            x, y = n[(n.unit == u) & (n.era == 'A')].f, n[(n.unit == u) & (n.era == 'B')].f
            if len(x) >= 5 and len(y) >= 5:
                mx, my = med(x), med(y); d, e = my[0] - mx[0], float(np.hypot(mx[1], my[1]))
                per[u] = dict(before=[round(mx[0], 1), round(mx[1], 1), mx[2]], after=[round(my[0], 1), round(my[1], 1), my[2]], change=round(d, 1), err=round(e, 1)); ch.append((d, e))
        if ch:
            w = np.array([1 / e ** 2 for _, e in ch]); per['combined'] = dict(change=round(float(np.sum(w * np.array([d for d, _ in ch])) / w.sum()), 1), err=round(float(1 / np.sqrt(w.sum())), 1))
        num['atlas'][f'{f}_drop_2018'] = per
        if f == 'o':
            n['season'] = np.floor(n.yr - 0.05).astype(int)
            rows = []
            for (era, season), q in n[n.era != 'x'].groupby(['era', 'season']):
                if len(q) >= 8:
                    m = med(q.f); rows.append(dict(era=era, season=int(season), yr=float(q.yr.mean()), flux=m[0], err=m[1], n=m[2], units=int(q.unit.nunique())))
            atl = pd.DataFrame(rows)
            num['atlas']['o_by_season'] = [dict(era=r.era, season=r.season, flux=round(r.flux, 1), err=round(r.err, 1), nights=r.n, telescopes=r.units) for r in atl.itertuples()]
            d26 = n[(n.era == 'D') & (n.season == 2026)]; d20 = n[(n.era == 'D') & (n.season == 2020)]; d21 = n[(n.era == 'D') & (n.season.isin([2021, 2022]))]
            num['atlas']['o_2026_per_telescope'] = {u: [round(v, 1) for v in med(q.f)[:2]] + [len(q)] for u, q in d26.groupby('unit') if len(q) >= 8}
            num['atlas']['o_2021_22_per_telescope'] = {u: [round(v, 1) for v in med(q.f)[:2]] + [len(q)] for u, q in d21.groupby('unit') if len(q) >= 8}
json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
print(json.dumps(num, indent=0)[:6000])

# ---------------- figure
BLUE, GREY, GRID, AXIS, INK, MUTED = '#257de0', '#8c8c8c', '#e7e7e7', '#c2c2c2', '#191919', '#666666'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
npan = 4 if atl is not None else 3
fig, axs = plt.subplots(npan, 1, figsize=(8.4, 2.75 * npan + 1.1), sharex=True)
def style(ax, title, ylabel):
    ax.set_title(title, loc='left', fontsize=10.5, color=INK, pad=4, fontweight='bold'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=MUTED, length=3); ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
ax = axs[0]
ax.scatter(gn.yr, gn.g, s=9, color=GREY, linewidths=0, alpha=0.8, zorder=2); ax.scatter(gt.yr, gt.g, s=11, color=BLUE, linewidths=0, zorder=3)
ax.set_ylim(20.15, 19.2); style(ax, 'Gaia G, every visit: the two stars measured separately', 'magnitude')
ax.annotate('white dwarf', (2016.2, 19.42), xytext=(2016.2, 19.30), color=BLUE, fontsize=9.5, ha='center')
ax.annotate('star 3.1 arcsec away', (2015.6, 19.63), xytext=(2015.6, 19.92), color=MUTED, fontsize=9.5, ha='center')
ax = axs[1]
d = ps['r']; ax.scatter(d.index + 0.5, d.values, s=42, facecolors='white', edgecolors=BLUE, linewidths=1.6, zorder=3)
hy = ztf['zr'][1]; ax.scatter(hy.yr, hy['diff'], s=30, color=BLUE, linewidths=0, zorder=3)
ax.set_ylim(0.48, -0.52); style(ax, 'Red light: white dwarf minus the nearby star', 'magnitude difference')
ax.annotate('Pan-STARRS, yearly', (2011.3, -0.34), xytext=(2011.3, -0.19), color=MUTED, fontsize=9.5, ha='center')
ax.annotate('ZTF, half-yearly', (2021.8, 0.3), xytext=(2021.8, 0.44), color=MUTED, fontsize=9.5, ha='center')
ax = axs[2]
n_, hy = ztf['zr']
ax.scatter(n_.yr, n_.target - hy.target.median(), s=5, color=BLUE, alpha=0.25, linewidths=0, zorder=2)
ax.plot(hy.yr, hy.neighbour - hy.neighbour.median(), '-o', color=GREY, ms=4, lw=1.3, zorder=3); ax.plot(hy.yr, hy.target - hy.target.median(), '-o', color=BLUE, ms=5, lw=2, zorder=4)
ax.set_ylim(0.55, -0.55); style(ax, 'ZTF red light against comparison stars (nightly points, half-year medians)', 'magnitude, own median = 0')
ax.annotate('white dwarf', (2021.6, 0.16), xytext=(2021.6, 0.36), color=BLUE, fontsize=9.5, ha='center')
ax.annotate('nearby star', (2018.9, 0.01), xytext=(2018.9, 0.2), color=MUTED, fontsize=9.5, ha='center')
if atl is not None:
    ax = axs[3]
    for era in ('A', 'B', 'C', 'D'):
        q = atl[atl.era == era]
        ax.errorbar(q.yr, q.flux, q.err, fmt='o-', color=BLUE, ms=5, lw=1.4, capsize=0, zorder=3)
    for x in (2018.82, 2020.09):
        ax.axvline(x, color=AXIS, lw=1.0, ls=(0, (3, 3)), zorder=1)
    ax.axhline(0, color=GRID, lw=0.8, zorder=0)
    ax.set_ylim(-36, 22)
    style(ax, 'ATLAS orange light on difference images, yearly (brighter is up)', 'change in flux (microjansky)')
    ax.annotate('new reference images:\nlevels restart at each dashed line', (2018.82, 14), xytext=(2014.3, 12), color=MUTED, fontsize=9, ha='center', arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
    ax.annotate('the 2018 drop', (2018.6, -18), xytext=(2016.6, -29), color=INK, fontsize=9.5, ha='center', arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
axs[-1].set_xlim(2008.6, 2027.1); axs[-1].set_xlabel('year', color=MUTED)
fig.suptitle('The white dwarf candidate WDJ1919−1102 faded in spring 2018\nand has wandered since, while the star beside it held steady', x=0.065, ha='left', fontsize=12, color=INK, fontweight='bold', y=0.995)
fig.text(0.065, 0.948, 'Gaia DR4 4199728320364746240. In the magnitude panels, fainter is down.', color=MUTED, fontsize=9.3, va='top')
fig.tight_layout(rect=(0.02, 0, 1, 0.93))
fig.savefig(f'{D}/wdj1919_fade.png', dpi=150, facecolor='white')
print('figure saved; ATLAS panel:', atl is not None)
