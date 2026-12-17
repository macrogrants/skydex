"""WDJ2044+0713 (Gaia DR4 1748197512201978880): one figure of the slow brightening, 2009 to 2026, and its numbers.

    uv run --with pandas --with pyarrow --with numpy --with matplotlib python -I runs/dr4_Cfaint/wdj2044/make_figure.py

Inputs, all cached earlier: Gaia DR4 transits (data/dr4/epoch_Cfaint), Pan-STARRS DR2 detections
(runs/dr4_Cfaint/vet/<id>/ps1_detections.csv; within 1.5 arcsec, psfQfPerfect > 0.9), ZTF DR24 light curves of every
object within 90 arcsec (ztf_cone90.csv), and, when present, ATLAS difference photometry (data/atlas/wdj2044+0713_diff.txt).
ZTF: per band, the field with most target exposures; comparison stars are objects within 1 mag of the target, farther
than 8 arcsec, with at least 60% as many exposures; each exposure is corrected by the median offset of the comparison
stars (3 or more). ZTF magnitudes are put on the Pan-STARRS system with each exposure's colour coefficient and the
star's Pan-STARRS colour g-r (the correction is under 0.03 mag). Points are 60-day medians of nightly medians (4+ nights).
Each comparison star is treated the same way (corrected by the others) and drawn in grey.
Writes wdj2044_brightening.png and numbers.json next to this file.
"""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
D = f'{R}/runs/dr4_Cfaint/wdj2044'; SID, RA, DEC = 1748197512201978880, 311.13020, 7.22895
VD = f'{R}/runs/dr4_Cfaint/vet/{SID}'
rng = np.random.default_rng(2044); num = {}
yr = lambda mjd: 2000 + (mjd - 51544.5) / 365.25
def med_err(v):
    v = np.asarray(v, float); return float(np.median(v)), float(1.253 * 1.4826 * np.median(np.abs(v - np.median(v))) / np.sqrt(len(v))), int(len(v))

# ---- Gaia
g4 = dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[SID]); g4 = g4[~g4.phot_reject & np.isfinite(g4.g)].copy(); g4['yr'] = 2010 + g4.t / 365.25
a, b = g4[g4.yr < 2015.5].g, g4[g4.yr > 2019.0].g
num['gaia'] = dict(first=[round(x, 3) if isinstance(x, float) else x for x in med_err(a)], last=[round(x, 3) if isinstance(x, float) else x for x in med_err(b)], windows=['before 2015.5', 'after 2019.0'],
                   change=round(float(b.median() - a.median()), 3), change_err=round(float(np.hypot(med_err(a)[1], med_err(b)[1])), 3), n_transits=int(len(g4)), span=[round(float(g4.yr.min()), 2), round(float(g4.yr.max()), 2)])
# ---- Pan-STARRS
p = pd.read_csv(f'{VD}/ps1_detections.csv'); p['sep'] = np.hypot((p.ra - RA) * np.cos(np.radians(DEC)), p.dec - DEC) * 3600
p = p[(p.sep < 1.5) & (p.psfFlux > 0) & (p.psfQfPerfect > 0.9)].copy()
p['mag'] = -2.5 * np.log10(p.psfFlux / 3631.0); p['emag'] = 1.0857 * p.psfFluxErr / p.psfFlux; p['yr'] = yr(p.obsTime); p['band'] = p.filterID.map({1: 'g', 2: 'r', 3: 'i', 4: 'z', 5: 'y'})
ps = {bnd: p[p.band == bnd] for bnd in 'gri'}
gr = float(ps['g'].mag.median() - ps['r'].mag.median())
num['panstarrs'] = {bnd: dict(median=round(float(q.mag.median()), 3), err=round(med_err(q.mag)[1], 3), n=int(len(q)), years=[round(float(q.yr.min()), 2), round(float(q.yr.max()), 2)]) for bnd, q in ps.items()}
num['panstarrs']['g_minus_r'] = round(gr, 3)
num['panstarrs']['i_by_year'] = {int(y): [round(float(w.mag.median()), 3), int(len(w))] for y, w in ps['i'].groupby(np.floor(ps['i'].yr))}
# ---- ZTF
z = pd.read_csv(f'{VD}/ztf_cone90.csv'); z = z[z.catflags == 0].copy(); z['yr'] = yr(z.mjd)
z['magc'] = z.mag + z.clrcoeff * gr                                             # Pan-STARRS system
o = z.groupby(['oid', 'filtercode', 'field']).agg(n=('mag', 'size'), mag=('mag', 'median'), ra=('ra', 'median'), dec=('dec', 'median')).reset_index()
o['sep'] = np.hypot((o.ra - RA) * np.cos(np.radians(DEC)), o.dec - DEC) * 3600
def bins(night_yr, v, width=60 / 365.25):
    d = pd.DataFrame({'yr': night_yr, 'v': v}).dropna(); d['b'] = np.floor(d.yr / width)
    rows = [(x.yr.mean(), *med_err(x.v)) for _, x in d.groupby('b') if len(x) >= 4]
    return pd.DataFrame(rows, columns=['yr', 'v', 'e', 'n'])
ztf, comps_b = {}, {}
for band in ('zg', 'zr'):
    t = o[(o.filtercode == band) & (o.sep < 1.5)].sort_values('n', ascending=False).iloc[0]
    ob = o[(o.filtercode == band) & (o.field == t.field)]
    comps = ob[(ob.sep > 8) & (np.abs(ob.mag - t.mag) < 1.0) & (ob.n >= 0.6 * t.n)]
    piv = z[z.oid.isin([t.oid] + comps.oid.tolist())].pivot_table(index='expid', columns='oid', values='mag')
    meta = z.drop_duplicates('expid').set_index('expid')[['yr', 'mjd', 'clrcoeff']].reindex(piv.index)
    dev = piv[comps.oid.tolist()] - piv[comps.oid.tolist()].median()
    ens = dev.median(axis=1).where(dev.notna().sum(axis=1) >= 3)
    e = pd.DataFrame({'yr': meta.yr, 'night': np.floor(meta.mjd), 'v': piv[t.oid] + meta.clrcoeff * gr - ens}).dropna()
    n = e.groupby('night').agg(yr=('yr', 'mean'), v=('v', 'median')).reset_index()
    ztf[band] = dict(nights=n, bins=bins(n.yr, n.v), n_comp=int(len(comps)), field=int(t.field), n_exp=int(len(e)))
    cb = []
    for k in comps.oid:
        ek = dev.drop(columns=k).median(axis=1).where(dev.drop(columns=k).notna().sum(axis=1) >= 3)
        c = pd.DataFrame({'yr': meta.yr, 'night': np.floor(meta.mjd), 'v': dev[k] - ek}).dropna()
        cn = c.groupby('night').agg(yr=('yr', 'mean'), v=('v', 'median')).reset_index(); bb = bins(cn.yr, cn.v); bb['star'] = k; cb.append(bb)
    comps_b[band] = pd.concat(cb)
    W = [('2018', 2018.0, 2019.0), ('2019-20', 2019.0, 2021.0), ('2021-22', 2021.0, 2023.0), ('2023-25', 2023.0, 2026.5)]
    lv = {nm: med_err(n[(n.yr >= a) & (n.yr < b)].v) for nm, a, b in W}
    # the same window difference for every comparison star (nightly values), as a null
    null = []
    for k in comps.oid:
        ek = dev.drop(columns=k).median(axis=1).where(dev.drop(columns=k).notna().sum(axis=1) >= 3)
        c = pd.DataFrame({'yr': meta.yr, 'night': np.floor(meta.mjd), 'v': dev[k] - ek}).dropna(); cn = c.groupby('night').agg(yr=('yr', 'mean'), v=('v', 'median'))
        x, y = cn[(cn.yr >= 2018.0) & (cn.yr < 2019.0)].v, cn[(cn.yr >= 2023.0) & (cn.yr < 2026.5)].v
        if len(x) >= 5 and len(y) >= 5: null.append(float(y.median() - x.median()))
    bnd = band[1]; psm = num['panstarrs'][bnd]
    num[f'ztf_{bnd}'] = dict(field=int(t.field), exposures=int(len(e)), nights=int(len(n)), comparison_stars=int(len(comps)),
                             levels={nm: [round(v[0], 3), round(v[1], 3), v[2]] for nm, v in lv.items()},
                             change_2018_to_2023_25=round(lv['2023-25'][0] - lv['2018'][0], 3), change_err=round(float(np.hypot(lv['2023-25'][1], lv['2018'][1])), 3),
                             comparison_stars_same_change=dict(n=len(null), median=round(float(np.median(null)), 3), sd=round(float(np.std(null)), 3), largest_abs=round(float(np.max(np.abs(null))), 3)),
                             ztf2018_minus_panstarrs=round(lv['2018'][0] - psm['median'], 3), ztf2023_25_minus_panstarrs=round(lv['2023-25'][0] - psm['median'], 3))
# ---- ATLAS (optional)
atl = None; ap = ''  # ATLAS difference photometry was looked at and left out (too noisy to test the trend)
if os.path.exists(ap):
    A = pd.read_csv(ap, sep=r'\s+').rename(columns={'###MJD': 'MJD'}); A['yr'] = yr(A.MJD); A['unit'] = A.Obs.str[:3]
    A = A[(A.duJy < 60) & (A.duJy > 0) & (A.err == 0) & (A['chi/N'] < 3) & (A.mag5sig > 18.5) & (A.uJy.abs() < 500) & (A.F == 'o')].copy(); A['night'] = np.floor(A.MJD)
    A['era'] = np.select([A.MJD < 58417, A.MJD < 58882], [1, 2], 3)
    AN = A.groupby(['unit', 'night']).agg(yr=('yr', 'mean'), era=('era', 'first'), f=('uJy', 'median')).reset_index(); AN['season'] = np.floor(AN.yr - 0.08).astype(int)
    rows = [dict(unit=u, era=int(e), season=int(s), yr=float(q.yr.mean()), f=med_err(q.f)[0], e=med_err(q.f)[1], n=len(q)) for (u, e, s), q in AN.groupby(['unit', 'era', 'season']) if len(q) >= 8]
    atl = pd.DataFrame(rows); num['atlas_o_by_unit_era_season'] = [dict(unit=r.unit, era=r.era, season=r.season, flux=round(r.f, 1), err=round(r.e, 1), nights=int(r.n)) for r in atl.itertuples()]
json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1); print(json.dumps(num, indent=0)[:5000])

# ---- figure
BLUE, ORANGE, AQUA, VIOLET, GREY = '#257de0', '#f47230', '#00b894', '#7a52c7', '#9a9a9a'
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
spans = [(19.08, 19.60), (19.00, 19.52), (19.22, 19.80), (-0.20, 0.20)]
ratios = [b - a for a, b in spans] + ([0.34] if atl is not None else [])
fig, axes = plt.subplots(len(ratios), 1, figsize=(12, 11.6 if atl is None else 13.6), sharex=True, gridspec_kw=dict(height_ratios=ratios, hspace=0.30))
fig.patch.set_facecolor('white')
for ax in axes:
    ax.set_facecolor('white'); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.tick_params(length=0, labelsize=9.5)
a0, a1, a2, a3 = axes[:4]
a0.errorbar(g4.yr, g4.g, yerr=1.0857 / g4.g_foe, fmt='none', ecolor=AQUA, elinewidth=0.8, alpha=0.6, zorder=2)
a0.scatter(g4.yr, g4.g, s=22, color=AQUA, edgecolor='white', linewidth=0.5, zorder=3)
a0.set_ylim(spans[0][1], spans[0][0]); a0.set_ylabel('G magnitude (brighter ↑)')
a0.set_title(f'Gaia DR4, G band, every accepted transit ({len(g4)})', loc='left', fontsize=10.5, color=INK2, pad=5)
for ax, bnd, sp in ((a1, 'g', spans[1]), (a2, 'r', spans[2])):
    q = ps[bnd]; zb = ztf['z' + bnd]['bins']
    ax.errorbar(q.yr, q.mag, yerr=q.emag, fmt='none', ecolor=ORANGE, elinewidth=1.0, alpha=0.8, zorder=2)
    ax.scatter(q.yr, q.mag, s=44, marker='D', color=ORANGE, edgecolor='white', linewidth=1.0, zorder=3)
    ax.axhline(q.mag.median(), color=AXIS, lw=1.0, zorder=1)
    ax.errorbar(zb.yr, zb.v, yerr=zb.e, fmt='none', ecolor=BLUE, elinewidth=0.9, alpha=0.75, zorder=2)
    ax.scatter(zb.yr, zb.v, s=30, color=BLUE, edgecolor='white', linewidth=0.6, zorder=4)
    ax.set_ylim(sp[1], sp[0]); ax.set_ylabel(f'{bnd} magnitude (brighter ↑)')
    ax.set_title(f'{bnd} band: Pan-STARRS detections (diamonds; line = their median) and ZTF, 60-day medians against {ztf["z" + bnd]["n_comp"]} comparison stars (dots)', loc='left', fontsize=10.5, color=INK2, pad=5)
cb = comps_b['zr']
a3.axhline(0, color=AXIS, lw=1.0, zorder=1)
a3.scatter(cb.yr, cb.v, s=11, color=GREY, alpha=0.55, linewidth=0, zorder=2)
a3.set_ylim(spans[3][1], spans[3][0]); a3.set_yticks([-0.1, 0, 0.1]); a3.set_ylabel('magnitude change')
a3.set_title(f'ZTF r, the {ztf["zr"]["n_comp"]} comparison stars treated the same way (60-day medians of each)', loc='left', fontsize=10.5, color=INK2, pad=5)
last = a3
if atl is not None:
    a4 = axes[4]; last = a4
    a4.axhline(0, color=AXIS, lw=1.0, zorder=1)
    for x in (yr(58417), yr(58882)): a4.axvline(x, color=AXIS, lw=1.0, ls=(0, (4, 3)), zorder=1)
    for u, filled in (('01a', True), ('02a', False)):
        d = atl[atl.unit == u]
        a4.errorbar(d.yr, d.f, yerr=d.e, fmt='none', ecolor=VIOLET, elinewidth=0.9, alpha=0.75, zorder=2)
        a4.scatter(d.yr, d.f, s=36, facecolor=VIOLET if filled else 'white', edgecolor='white' if filled else VIOLET, linewidth=0.6 if filled else 1.3, zorder=3 if filled else 4)
    a4.set_ylabel('difference flux (µJy)')
    a4.set_title('ATLAS, orange light, difference imaging: season medians per telescope (filled: Haleakalā, open: Mauna Loa)\nLevels compare only between the dashed lines, where ATLAS changed its reference images', loc='left', fontsize=10.5, color=INK2, pad=5)
last.set_xlim(2009, 2026.99); last.set_xticks(range(2010, 2027, 2)); last.set_xticks(range(2009, 2027), minor=True); last.spines['bottom'].set_color(AXIS)
zg, zr_ = num['ztf_g'], num['ztf_r']
fig.suptitle('WDJ2044+0713: a white dwarf candidate that brightened from 2014 to about 2022', x=0.065, y=0.985, ha='left', fontsize=15, color=INK, fontweight='bold')
fig.text(0.065, 0.957, f'Pan-STARRS has it near g {num["panstarrs"]["g"]["median"]:.2f} and r {num["panstarrs"]["r"]["median"]:.2f} from 2009 to 2013. Across Gaia (late 2014 to 2019) it brightens by {abs(num["gaia"]["change"]):.2f} mag.\n'
         f'By 2023\u201325 ZTF has it {abs(zg["ztf2023_25_minus_panstarrs"]):.2f} mag (g) and {abs(zr_["ztf2023_25_minus_panstarrs"]):.2f} mag (r) brighter than the Pan-STARRS level. The four magnitude panels share one scale.', ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.35)
fig.subplots_adjust(left=0.065, right=0.975, top=0.893, bottom=0.04)
fig.savefig(f'{D}/wdj2044_brightening.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj2044_brightening.png')
