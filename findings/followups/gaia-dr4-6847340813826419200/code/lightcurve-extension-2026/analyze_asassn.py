"""ASAS-SN Sky Patrol V3 g-band light curve of Gaia DR4 6847340813826419200, with controls.
Usage: python analyze_asassn.py dl/ controls.csv <parent resolved_optical.csv> out/
Not blind: a quick per-season median table of the target was looked at before this script was written.
The comparison-star rules (select_controls.py) were fixed before any comparison-star light curve was opened. See NOTES.md."""
import sys, os, json, numpy as np, pandas as pd
dl, ctrl_csv, parent_csv, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
TARGET = 162914032
QMASK = 0x617                      # Sky Patrol V3 "default" quality preset
BASE_END = 2018.90                 # parent: Gaia flat through 2018 Nov 29 (2018.91)
def yr(bjd): return 2000 + (bjd - 2451544.5)/365.25
def load(sid, prod):
    d = pd.read_csv(f'{dl}/asassn_lc_{sid}_{prod}.csv', comment='#')
    if prod == 'red':
        d = d.rename(columns={'image_num': 'image'}); ok = (d.quality & QMASK) == 0
    else:
        d = d.rename(columns={'flux_mjy': 'flux', 'flux_err_mjy': 'flux_err'}); ok = ((d.native_quality & QMASK) == 0) & (d.good_image == 1)
    n0 = int((d.band == 'g').sum()); d = d[ok & (d.band == 'g') & np.isfinite(d.flux) & (d.flux_err > 0)].copy()
    d['yr'] = yr(d.bjd); d['mjd'] = d.bjd - 2400000.5
    return d.sort_values('bjd').reset_index(drop=True), n0
def wmean(f, e):
    """inverse-variance mean after one 4-MAD clip; error = max(formal, scatter/sqrt(n))"""
    f = np.asarray(f, float); e = np.asarray(e, float)
    if len(f) == 0: return np.nan, np.nan, 0
    if len(f) >= 5:
        m = np.median(f); mad = 1.4826*np.median(np.abs(f-m)); k = np.abs(f-m) <= 4*max(mad, 1e-9); f, e = f[k], e[k]
    w = 1/e**2; mu = (w*f).sum()/w.sum(); formal = w.sum()**-0.5
    sc = np.std(f, ddof=1)/np.sqrt(len(f)) if len(f) > 1 else formal
    return mu, max(formal, sc), len(f)
def binned(d, key):
    r = []
    for k, g in d.groupby(key):
        mu, er, n = wmean(g.flux, g.flux_err); r.append((k, g.yr.mean(), g.mjd.min(), g.mjd.max(), n, mu, er))
    return pd.DataFrame(r, columns=[key, 'yr', 'mjd0', 'mjd1', 'n', 'flux', 'err'])
def mag(f): return 16.4 - 2.5*np.log10(f)      # AB mag from mJy
ctrl = pd.read_csv(ctrl_csv); ctrl = ctrl[ctrl.star_id.notna()].copy(); ctrl['star_id'] = ctrl.star_id.astype(int)
res = {}
for prod in ('red', 'sub_ref'):
    print('\n==================== product:', prod)
    T, n0 = load(TARGET, prod); print('target g rows: %d total, %d after quality mask; %.3f - %.3f' % (n0, len(T), T.yr.min(), T.yr.max()))
    for d in (T,):
        d['month'] = (np.floor((d.yr - 2017)*12)).astype(int)          # calendar-month-like bins of 1/12 yr
        d['season'] = np.floor(d.yr - 0.05).astype(int)                 # observing seasons run ~Mar-Nov
    F0, e0, nb = wmean(T.flux[T.yr < BASE_END], T.flux_err[T.yr < BASE_END])
    print('target pre-event baseline (g, < %.2f): %.4f +- %.4f mJy from %d epochs  (g = %.2f)' % (BASE_END, F0, e0, nb, mag(F0)))
    # ---- controls
    C = {}; dev_m = []; dev_s = []; rows = []
    for _, s in ctrl.iterrows():
        c, _ = load(s.star_id, prod); c['month'] = (np.floor((c.yr - 2017)*12)).astype(int); c['season'] = np.floor(c.yr - 0.05).astype(int)
        c0, ce0, _ = wmean(c.flux[c.yr < BASE_END], c.flux_err[c.yr < BASE_END]); C[s.star_id] = (c, c0)
        bs = binned(c, 'season'); bm = binned(c[c.yr > BASE_END], 'month'); bm = bm[bm.n >= 8]
        dev_s += list((bs.flux - c0)[bs.season >= 2019]); dev_m += list(bm.flux - c0)
        post = bs[bs.season >= 2019]
        rows.append(dict(star_id=s.star_id, set=s['set'], G=round(s.phot_g_mean_mag, 2), base_mJy=round(c0, 4),
                         **{f'r{int(k)}': round(v/c0, 3) for k, v in zip(bs.season, bs.flux)},
                         rms_season_mJy=round(float(np.std(post.flux - c0)), 4), rms_month_mJy=round(float(np.std(bm.flux - c0)), 4)))
    ct = pd.DataFrame(rows); print('\ncontrols: seasonal flux / own pre-event baseline'); print(ct.to_string(index=False))
    sys_s = float(np.sqrt(np.mean(np.square(dev_s)))); sys_m = float(np.sqrt(np.mean(np.square(dev_m))))
    worst_s = float(np.max(np.abs(dev_s))); print('control deviations from own baseline (mJy): season rms %.4f, worst %.4f; month rms %.4f (n=%d month bins)' % (sys_s, worst_s, sys_m, len(dev_m)))
    ct.to_csv(f'{out}/controls_{prod}.csv', index=False)
    # ---- target bins
    bs = binned(T, 'season'); bs['err_tot'] = np.hypot(bs.err, sys_s); bs['frac'] = bs.flux/F0; bs['frac_err'] = bs.err_tot/F0
    print('\ntarget seasons (err_tot includes control-derived systematic %.4f mJy):' % sys_s); print(bs.round(4).to_string(index=False))
    bm = binned(T, 'month'); bm = bm[bm.n >= 8].copy(); bm['err_tot'] = np.hypot(bm.err, sys_m); bm['frac'] = bm.flux/F0; bm['frac_err'] = bm.err_tot/F0
    bm['g_mag'] = mag(bm.flux.clip(lower=1e-4)); bm['g_mag_err'] = 1.0857*bm.err_tot/bm.flux.clip(lower=1e-4)
    print('\ntarget month bins since 2025.0:'); print(bm[bm.yr > 2025].round(4).to_string(index=False))
    bs.to_csv(f'{out}/target_seasons_{prod}.csv', index=False); bm.to_csv(f'{out}/target_months_{prod}.csv', index=False)
    # ---- contamination floor: neighbour flux in the aperture cannot exceed the faintest season mean
    cmax = float(bs.flux[bs.season.between(2020, 2022)].min())
    for s in (2025, 2026):
        f = float(bs.flux[bs.season == s].iloc[0]); e = float(bs.err_tot[bs.season == s].iloc[0])
        print('season %d: %.4f +- %.4f mJy -> %.1f%% of baseline (no neighbour correction); %.1f%% if the %.4f mJy floor is all neighbour light' % (s, f, e, 100*f/F0, 100*(f-cmax)/(F0-cmax), cmax))
    d2526 = float(bs.flux[bs.season == 2026].iloc[0] - bs.flux[bs.season == 2025].iloc[0]); e2526 = float(np.hypot(bs.err_tot[bs.season == 2026].iloc[0], bs.err_tot[bs.season == 2025].iloc[0]))
    print('2026 - 2025 season change: %+.4f +- %.4f mJy (%.1f sigma)' % (d2526, e2526, d2526/e2526))
    # ---- latest data
    last = T[T.mjd > T.mjd.max() - 60]; mu, er, n = wmean(last.flux, last.flux_err); er = np.hypot(er, sys_m)
    print('last 60 d (MJD %.1f-%.1f, %d epochs): %.4f +- %.4f mJy = %.1f +- %.1f %% of baseline; g = %.2f +- %.2f' % (last.mjd.min(), last.mjd.max(), n, mu, er, 100*mu/F0, 100*er/F0, mag(mu), 1.0857*er/mu))
    nights = T[T.mjd > T.mjd.max() - 45].copy(); nights['night'] = np.floor(nights.mjd - 0.2).astype(int)   # split nights at ~MJD x.2 (Chile/Hawaii/South Africa/Texas evenings differ; coarse)
    nb_ = binned(nights, 'night'); nb_['g_mag'] = np.where(nb_.flux > 2*nb_.err, mag(nb_.flux.clip(lower=1e-4)), np.nan)
    print('nightly means, last 45 d (statistical errors only):'); print(nb_.round(4).tail(12).to_string(index=False))
    # ---- split-half checks on the 2025 and 2026 seasons
    for s in (2025, 2026):
        g = T[T.season == s]; a = wmean(g.flux[::2], g.flux_err[::2]); b = wmean(g.flux[1::2], g.flux_err[1::2])
        print('split-half season %d: even-index %.4f+-%.4f (n=%d) | odd-index %.4f+-%.4f (n=%d)' % (s, a[0], a[1], a[2], b[0], b[1], b[2]), '| by camera:', {k: '%.3f+-%.3f (n=%d)' % wmean(v.flux, v.flux_err) for k, v in g.groupby('camera')})
    # ---- known-signal recovery: parent's g-band points in 2019
    P = pd.read_csv(parent_csv); pg = P[(P.band == 'g')]; gb = float(np.median(pg.mag[pg.mjd < 58450]))
    print('\nparent g baseline (SkyMapper median, pre-event): %.3f' % gb)
    for _, p in pg[pg.mjd > 58450].iterrows():
        w = T[np.abs(T.mjd - p.mjd) <= 5]; mu, er, n = wmean(w.flux, w.flux_err)
        print('  %s g=%.3f at MJD %.2f -> parent frac %.3f | ASAS-SN +-5 d: %.4f+-%.4f mJy, frac %.3f+-%.3f (n=%d)' % (p.survey, p.mag, p.mjd, 10**(-0.4*(p.mag-gb)), mu, er, mu/F0, np.hypot(er, sys_m)/F0, n))
    res[prod] = dict(F0=F0, sys_season=sys_s, sys_month=sys_m, cmax=cmax, T=T, bs=bs, bm=bm, C=C)
# ---- figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
matplotlib.rcParams.update({'font.family': ['Helvetica Neue', 'Helvetica', 'Arial', 'DejaVu Sans'], 'font.size': 11, 'axes.facecolor': '#FAFAFA', 'figure.facecolor': '#FFFFFF', 'axes.edgecolor': '#E0E0E0',
                            'axes.linewidth': 0.8, 'xtick.color': '#666666', 'ytick.color': '#666666', 'text.color': '#333333', 'axes.labelcolor': '#555555', 'grid.color': '#E8E8E8', 'grid.linewidth': 0.6})
R = res['red']; fig, ax = plt.subplots(figsize=(9.5, 4.6), dpi=110)
allc = []
for sid, (c, c0) in R['C'].items():
    b = binned(c, 'season'); allc.append((b.season.values, 100*b.flux.values/c0))
    ax.plot(b.yr, 100*b.flux/c0, color='#B8B8B8', lw=1.0, marker='o', ms=2.5, zorder=1, label='9 comparison stars (season means)' if len(allc) == 1 else None)
bm = R['bm']; ax.errorbar(bm.yr, 100*bm.frac, yerr=100*bm.frac_err, fmt='o', ms=3.5, color='#6B9BD2', ecolor='#B9D0EA', elinewidth=0.9, zorder=3, label='Target, ASAS-SN g (monthly means)')
P = pd.read_csv(parent_csv); pr = P[(P.band == 'r') & (P.mjd > 58450)]
ax.plot(2000 + (pr.mjd - 51544.0)/365.25, 100*10**(-0.4*(pr.mag - 16.286)), 's', ms=4.5, mfc='none', color='#E8816D', zorder=4, label='Parent finding: SkyMapper / ZTF / DECam r')
ax.axhline(100, color='#BBBBBB', lw=0.8, ls='--'); ax.set_ylim(-8, 125); ax.set_xlim(2017.5, 2027.1)
ax.set_xlabel('Year'); ax.set_ylabel('Brightness (% of pre-event level)'); ax.set_title('Gaia DR4 6847340813826419200: ASAS-SN g through November 2026', fontsize=13, fontweight='600', color='#2A2A2A', pad=12)
ax.grid(True, alpha=0.5, axis='y'); ax.grid(False, axis='x'); ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
ax.legend(loc='upper right', fontsize=8.5, framealpha=0.95, edgecolor='#E0E0E0'); fig.tight_layout(); fig.savefig(f'{out}/asassn_g_2017_2026.png'); print('\nfigure written')
