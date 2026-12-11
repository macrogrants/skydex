# Builds the target's ZTF differential photometry: ztf_target_epochs.csv (columns diff, comp_ensemble ...) and ztf_comp_season_levels.csv.
# Inputs (not shipped): raw/comp_meta.parquet and raw/comp_lc.parquet (made by ztf_fetch_comparison_stars.py), raw/target_irsa_g.csv and raw/target_irsa_r.csv
# (the target's light curve from the public IRSA ZTF light-curve service, position query; rows with catflags == 0 are used). Outputs go to out/ ;
# in the CSVs of this package the columns were renamed (m -> mag_colour_corrected, ens -> comp_ensemble, D -> diff, s -> season) and the list trimmed.
# This script was run as the check of the analysts' numbers; it was not re-run offline for this package. The season levels and everything else in the
# entry are recomputed from the CSVs by quoted_numbers.py.
"""Judge's own ZTF differential photometry of PHL 1494 from the analyst's raw tables (IRSA target, SNAD comps).
Different choices from the analyst: plain MEDIAN ensemble of comps (no weighting, no clipping), comps normalised to
their own 2021-24 median, season errors by bootstrap over nights, colour term from PS1 colour of the target."""
import numpy as np, pandas as pd, json

Z = 'raw/'
OUT = 'out/'
rng = np.random.default_rng(7)
GR_T = 16.871 - 17.294           # PS1 DR2 mean PSF g-r of the target (other analyst's PS1 table), -0.423
TOID = {'301112400003775', '301212400005530', '301312400006941'}
year = lambda mjd: 2000.0 + (np.asarray(mjd) - 51544.5) / 365.25
season = lambda mjd: np.floor(year(mjd) - 0.5).astype(int)
BASE = [2021, 2022, 2023, 2024]

meta = pd.read_parquet(Z + 'comp_meta.parquet'); meta['oid'] = meta.oid.astype(str)
clc = pd.read_parquet(Z + 'comp_lc.parquet'); clc['oid'] = clc.oid.astype(str)
# comp colours: match g and r oids within 1.5"
mg, mr = meta[meta['filter'] == 'zg'], meta[meta['filter'] == 'zr']
col = {}
for _, a in mg.iterrows():
    d = np.hypot((mr.ra - a.ra) * np.cos(np.radians(a.dec)), mr.dec - a.dec) * 3600
    if len(d) and d.min() < 1.5:
        b = mr.loc[d.idxmin()]; col[a.oid] = col[b.oid] = a.med - b.med
meta['gr'] = meta.oid.map(col)


def build(band, colour=True, comp_colour_known_only=False):
    t = pd.read_csv(Z + f'target_irsa_{band}.csv')
    t = t[t.catflags == 0].copy()
    t['h'] = t.hjd - 2400000.5; t['s'] = season(t.mjd); t['night'] = np.floor(t.mjd).astype(int)
    t['m'] = t.mag + (t.clrcoeff * GR_T if colour else 0)
    cm = meta[(meta['filter'] == 'z' + band) & ~meta.oid.isin(TOID) & (abs(meta.med - np.median(t.mag)) < 1.0)]
    if comp_colour_known_only:
        cm = cm[cm.gr.notna()]
    c = clc[clc.oid.isin(cm.oid) & (clc.catflags == 0)].copy()
    hs = np.sort(t.h.values); order = np.argsort(t.h.values)
    i = np.clip(np.searchsorted(hs, c.mjd.values), 1, len(hs) - 1)
    j = np.where(abs(hs[i] - c.mjd.values) < abs(hs[i - 1] - c.mjd.values), i, i - 1)
    ok = abs(hs[j] - c.mjd.values) < 3e-4
    c = c[ok].copy(); c['k'] = t.index.values[order[j[ok]]]
    grc = c.oid.map(dict(zip(meta.oid, meta.gr))).fillna(np.nanmedian(meta.gr))
    c['m'] = c.mag + (c.clrcoeff * grc if colour else 0)
    M = c.pivot_table(index='oid', columns='k', values='m', aggfunc='first').reindex(columns=t.index)
    s = t.s.values
    base = np.isin(s, BASE)
    M = M.sub(M.loc[:, base].median(axis=1), axis=0)          # each comp relative to its own 2021-24 median
    sd = 1.4826 * (M.loc[:, base].sub(M.loc[:, base].median(axis=1), axis=0)).abs().median(axis=1)
    keep = (sd < 0.05) & (M.notna().sum(axis=1) > 0.6 * M.shape[1])
    M = M[keep]
    return t, M, cm.set_index('oid').loc[M.index]


def seasons(mjd, d):
    df = pd.DataFrame({'n': np.floor(mjd).astype(int), 's': season(mjd), 'd': d}).dropna()
    nm = df.groupby('n').agg(s=('s', 'first'), d=('d', 'mean'))
    b = nm[nm.s.isin(BASE)].d.median()
    out = {}
    for sv, x in nm.groupby('s'):
        v = x.d.values
        bs = [np.median(rng.choice(v, len(v))) for _ in range(2000)]
        out[int(sv)] = (np.median(v) - b, np.std(bs), len(v))
    return out


res = {}
for band in 'gr':
    for colour in (True, False):
        t, M, cm = build(band, colour)
        ens = M.median(axis=0).values
        D = t.m.values - np.median(t.m.values[np.isin(t.s, BASE)]) - ens
        lv = seasons(t.mjd.values, D)
        lab = f'{band}_{"colour" if colour else "nocolour"}'
        res[lab] = {k: [round(1000 * v[0], 1), round(1000 * v[1], 1), v[2]] for k, v in lv.items()}
        res[lab + '_ncomp'] = int(len(M))
        # target alone, no comps (absolute ZTF calibration)
        A = t.m.values - np.median(t.m.values[np.isin(t.s, BASE)])
        la = seasons(t.mjd.values, A)
        res[lab + '_absolute'] = {k: [round(1000 * v[0], 1), round(1000 * v[1], 1), v[2]] for k, v in la.items()}
        if not colour:
            continue
        t['D'] = D; t['ens'] = ens
        t.to_csv(OUT + f'r2_ztf_epochs_{band}.csv', index=False)
        # leave-one-out comps
        rows = []
        for oid in M.index:
            e = M.drop(oid).median(axis=0).values
            d = M.loc[oid].values - e
            l = seasons(t.mjd.values, d)
            if 2018 not in l or 2025 not in l or 2024 not in l:
                continue
            rows.append(dict(oid=oid, gr=cm.loc[oid, 'gr'], med=cm.loc[oid, 'med'], L18=l[2018][0], L19=l[2019][0], L20=l[2020][0],
                             L24=l[2024][0], L25=l[2025][0]))
        C = pd.DataFrame(rows); C.to_csv(OUT + f'r2_ztf_comps_{band}.csv', index=False)
        T18, T25, T2524 = lv[2018][0], lv[2025][0], lv[2025][0] - lv[2024][0]
        C['d2524'] = C.L25 - C.L24
        r = dict(n=len(C), target_L18=round(1000 * T18, 1), target_L25=round(1000 * T25, 1), target_L25_minus_L24=round(1000 * T2524, 1),
                 comps_robust_sd_L18=round(1000 * 1.4826 * (C.L18 - C.L18.median()).abs().median(), 1),
                 comps_robust_sd_L25=round(1000 * 1.4826 * (C.L25 - C.L25.median()).abs().median(), 1),
                 comps_median_L18=round(1000 * C.L18.median(), 1), comps_median_L25=round(1000 * C.L25.median(), 1),
                 n_comp_L18_ge_half_target=int((C.L18 >= T18 / 2).sum()), n_comp_L18_ge_target=int((C.L18 >= T18).sum()),
                 n_comp_L25_ge_half_target=int((C.L25 >= T25 / 2).sum()), n_comp_L25_ge_target=int((C.L25 >= T25).sum()),
                 n_comp_d2524_ge_target=int((C.d2524 >= T2524).sum()),
                 n_comp_both_ge_half=int(((C.L18 >= T18 / 2) & (C.L25 >= T25 / 2)).sum()),
                 max_comp_L18=round(1000 * C.L18.max(), 1), max_comp_L25=round(1000 * C.L25.max(), 1))
        # colour dependence of comp offsets, extrapolated to the target colour
        cc = C[C.gr.notna()]
        for k in ('L18', 'L25'):
            if len(cc) > 5:
                p, cov = np.polyfit(cc.gr, cc[k], 1, cov=True)
                x0 = np.median(t.mag) * 0 + (-0.46)     # target ZTF raw g-r, as the comps' colours are ZTF raw
                r[f'{k}_vs_colour_slope_mmag_per_mag'] = round(1000 * p[0], 1)
                r[f'{k}_extrap_to_target_colour_mmag'] = round(1000 * np.polyval(p, x0), 1)
                r[f'{k}_extrap_se'] = round(1000 * np.sqrt(cov[1, 1] + x0 ** 2 * cov[0, 0] + 2 * x0 * cov[0, 1]), 1)
                r['n_comp_with_colour'] = len(cc); r['comp_colour_range'] = [round(cc.gr.min(), 2), round(cc.gr.max(), 2)]
        res[band + '_comps'] = r
        # observing conditions by season
        q = t.groupby('s').agg(n=('m', 'size'), airmass=('airmass', 'median'), clrcoeff=('clrcoeff', 'median'),
                               clr_sd=('clrcoeff', 'std'), limitmag=('limitmag', 'median'), magzp=('magzp', 'median'),
                               prog1=('programid', lambda x: (x == 1).mean()))
        res[band + '_conditions'] = q.round(4).reset_index().to_dict('records')
        # regression on 2021-24 epochs: D vs airmass, clrcoeff, limitmag
        b = t[np.isin(t.s, BASE)]
        X = np.c_[np.ones(len(b)), b.airmass - 1.65, b.clrcoeff - b.clrcoeff.median(), b.limitmag - 20.5]
        beta, *_ = np.linalg.lstsq(X, b.D, rcond=None)
        resid = b.D - X @ beta
        covb = np.linalg.inv(X.T @ X) * np.var(resid, ddof=4)
        res[band + '_regression_2021_24'] = dict(coef_airmass=round(beta[1], 4), se_airmass=round(np.sqrt(covb[1, 1]), 4),
                                                 coef_clrcoeff=round(beta[2], 3), se_clrcoeff=round(np.sqrt(covb[2, 2]), 3),
                                                 coef_limitmag=round(beta[3], 4), se_limitmag=round(np.sqrt(covb[3, 3]), 4))
        Xa = np.c_[np.ones(len(t)), t.airmass - 1.65, t.clrcoeff - b.clrcoeff.median(), t.limitmag - 20.5]
        Dc = t.D - Xa[:, 1:] @ beta[1:]
        lc = seasons(t.mjd.values, Dc.values)
        res[band + '_after_regression'] = {k: [round(1000 * v[0], 1), round(1000 * v[1], 1)] for k, v in lc.items()}
        # predicted offset from conditions alone, by season
        pred = pd.Series(Xa[:, 1:] @ beta[1:]).groupby(t.s.values).median()
        res[band + '_predicted_from_conditions_mmag'] = {int(k): round(1000 * v, 1) for k, v in pred.items()}

# 2025 night by night, g vs r
eg = pd.read_csv(OUT + 'r2_ztf_epochs_g.csv'); er = pd.read_csv(OUT + 'r2_ztf_epochs_r.csv')
ng = eg[eg.s == 2025].groupby('night').agg(g=('D', 'mean'), ge=('magerr', 'mean'))
nr = er[er.s == 2025].groupby('night').agg(r=('D', 'mean'), re=('magerr', 'mean'))
J = ng.join(nr, how='outer')
J['date'] = pd.to_datetime(J.index + 2400000.5, unit='D', origin='julian').strftime('%Y-%m-%d')
J.round(4).to_csv(OUT + 'r2_ztf_2025_nights.csv')
both = J.dropna()
res['2025_nights'] = dict(n_g=int(ng.shape[0]), n_r=int(nr.shape[0]), n_both=int(len(both)),
                          first=J.date.iloc[0], last=J.date.iloc[-1],
                          g_positive=int((ng.g > 0).sum()), r_positive=int((nr.r > 0).sum()),
                          mean_g_minus_r_both=round(1000 * (both.g - both.r).mean(), 1),
                          sd_g_minus_r_both=round(1000 * (both.g - both.r).std(), 1),
                          corr_g_r_both=round(np.corrcoef(both.g, both.r)[0, 1], 2),
                          g_median=round(1000 * ng.g.median(), 1), r_median=round(1000 * nr.r.median(), 1),
                          first_half_gr=round(1000 * np.nanmean(J.iloc[:len(J) // 2][['g', 'r']].values), 1),
                          second_half_gr=round(1000 * np.nanmean(J.iloc[len(J) // 2:][['g', 'r']].values), 1))
# how often does a random run of 17 consecutive nights in 2021-24 average >= the 2025 level? (red-noise check)
for band, e in (('g', eg), ('r', er)):
    nm = e.groupby('night').agg(s=('s', 'first'), D=('D', 'mean'))
    b = nm[nm.s.isin(BASE)]
    ref = b.D.median()
    runs = [b.D.values[i:i + 17].mean() - ref for i in range(len(b) - 16) if len(set(b.s.values[i:i + 17])) == 1]
    lvl = nm[nm.s == 2025].D.mean() - ref
    res[f'{band}_17night_runs_2021_24'] = dict(n_runs=len(runs), max_mmag=round(1000 * max(runs), 1),
                                                min_mmag=round(1000 * min(runs), 1), level_2025=round(1000 * lvl, 1),
                                                n_ge_2025=int(sum(np.array(runs) >= lvl)))
json.dump(res, open(OUT + 'r2_ztf.json', 'w'), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
print(J.round(3).to_string())
