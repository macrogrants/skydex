"""check_numbers.py : works out every number quoted on the page from the tables in this folder (numpy, pandas, scipy)"""
import numpy as np, pandas as pd
from scipy.optimize import least_squares
mag = lambda f: -2.5*np.log10(f)
gaia, dec, nir, wise = (pd.read_csv(f + '.csv', dtype={'star': str}) for f in ('gaia', 'decam_i', 'near_infrared', 'wise')); half, rband = pd.read_csv('wise_halfyear_star2.csv'), pd.read_csv('decam_r_star2.csv')
years = lambda a, b: (pd.Timestamp(b) - pd.Timestamp(a)).days/365.25

for s in '12':
    print(f'\n=== STAR {s}')
    g = gaia[gaia.star == s]; seen = g[g.recorded == 1]; last = seen.t_days_since_2010.max()
    visits = lambda q: 1 + int((np.diff(np.sort(q.t_days_since_2010)) > 1.5).sum())
    late = g[g.t_days_since_2010 > last + .05]; covered = late[late.field_stars_recorded > 0]
    per = seen.assign(v=(seen.t_days_since_2010.diff() > 1.5).cumsum()).groupby('v').G.median()
    print(f'Gaia: recorded {seen.date.min()} to {seen.date.max()} ({(last - seen.t_days_since_2010.min())/365.25:.2f} years), median G {seen.G.median():.2f}; scatter from visit to visit {per.std():.3f} mag')
    print(f'Gaia: after that 0 of {len(late)} predicted passages, {visits(late)} visits; first passage that recorded at least half of the like stars: {late[late.field_stars_recorded > .5*late.field_stars_total].date.min()}; last {late.date.max()}; visits on which other stars were recorded: {visits(covered)}')
    q = g[g.t_days_since_2010 >= seen.t_days_since_2010.min()]; w = q.assign(v=(q.t_days_since_2010.diff() > 1.5).cumsum()).groupby('v').agg(date=('date', 'first'), t=('t_days_since_2010', 'max'), rec=('recorded', 'max'), best=('field_stars_recorded', 'max'), tot=('field_stars_total', 'max')); w = w[w.best > .75*w.tot]; a, b = w[w.t <= last], w[w.t > last + .05]
    print(f'Gaia: visits that recorded over 75% of the like stars: {len(a)} up to the last record, {(a.rec == 0).sum()} of them missed the star ({", ".join(a.date[a.rec == 0]) or "none"}); after it all {len(b)} missed it, the first on {", ".join(b.date.iloc[:3])}')
    if s == '2': print(f'Gaia: the last five passages were {seen.G_minus_median.tail(5).min():.2f} to {seen.G_minus_median.tail(5).max():.2f} mag fainter than the median')
    d = dec[dec.star == s]
    print('DECam i, mag fainter than in March-April 2016 (three measurements), and 3-sigma limits where the star is lost')
    for r in d.itertuples():
        f = [r.flux_1, r.flux_2 - r.empty_median_2, r.flux_3]
        if np.nanmax(f) > .1: print(f'  {r.date}', '  '.join('  -  ' if not np.isfinite(x) else f'{mag(x):+.3f}' for x in f)); continue
        lim = [mag(max(r.flux_1, 0) + 3*r.err_1), mag(max(r.flux_2 - r.empty_median_2, 0) + 3*r.empty_scatter_2)]
        print(f'  {r.date} flux {r.flux_1:+.4f} +- {r.err_1:.4f} | {r.flux_2 - r.empty_median_2:+.4f} +- {r.empty_scatter_2:.4f} | more than {lim[0]:.2f} | {lim[1]:.2f} mag; seen at {r.flux_1/r.err_1:.1f} | {(r.flux_2 - r.empty_median_2)/r.empty_scatter_2:.1f} sigma')
    k = d[d.flux_2 < .1]
    if s == '2':
        r = rband.assign(f2=rband.flux_2 - rband.empty_median_2); z = r.iloc[0]
        print('DECam r, mag fainter than on 2013-02-14 (one 3-second image, errors %.3f and %.3f):' % (z.empty_scatter_2, z.formal_err_3), '; '.join(f'{x.date} {mag(x.f2/z.f2):.2f} | {mag(x.flux_3/z.flux_3):.2f}' for x in r.iloc[1:-1].itertuples()), f'; {r.date.iloc[-1]} more than {mag(max(r.f2.iloc[-1], 0) + 3*r.empty_scatter_2.iloc[-1]):.1f}')
        for n, f, e in (('1', k.flux_1, k.err_1), ('2', k.flux_2 - k.empty_median_2, k.empty_scatter_2)):
            ok = f.notna(); w = 1/e[ok]**2; m, q = (f[ok]*w).sum()/w.sum(), w.sum()**-.5
            print(f'  all {ok.sum()} nights since 2018 together, measurement {n}: {m:.4f} +- {q:.4f} of the 2016 light; more than {mag(m + 3*q):.2f} mag fainter')
        f, e = k.flux_3, np.maximum(k.formal_err_3*2, k.empty_scatter_2); w = 1/e**2; print(f'  the same for measurement 3, errors taken from empty places: {(f*w).sum()/w.sum():.4f} +- {w.sum()**-.5:.4f}')
        print(f'  dark for at least {years("2017-01-19", "2025-06-18"):.1f} years (DECam r 2017-01-19 to DECam i 2025-06-18)')
    else:
        x = d[d.date == '2018-03-29'].iloc[0]; print('  2018-03-29, the four measurements:', ', '.join(f'{mag(f):.2f}' for f in (x.flux_1, x.flux_2 - x.empty_median_2, x.flux_3, x.flux_4 - x.empty_median_4)), 'mag fainter')
        print(f'  hidden for {years("2017-12-12", "2020-01-30"):.1f} years (Gaia missed it from 2017-12-12 at the latest, DECam 2020-01-30) to {years("2017-09-07", "2021-01-22"):.1f} years (deep part)')
    print('WISE, fraction of the earlier light (measurement 1 | 2)')
    for b in ('W1', 'W2'): print('  ', b, '  '.join(f'{r.year}: {r.fraction_1:.2f} | {r.fraction_2:.2f}' for r in wise[(wise.star == s) & (wise.band == b)].itertuples()))

h = half.assign(before=half.date < '2016-02', dark=half.date.between('2016-08', '2019-12'))
print('half-yearly 3.4 micron magnitudes (unTimely catalogue): star 2 | neighbour 4.2 arcsec east')
for n, q in (('2010 to Jan 2016', h[h.before]), ('January 2016', h[h.date.str[:7] == '2016-01']), ('July 2016', h[h.date.str[:7] == '2016-07']), ('2017 to 2019', h[h.dark])): print(f'  {n}: {q.star2_W1.mean():.2f} (scatter {q.star2_W1.std():.2f}) | {q.neighbour_W1.mean():.2f} (scatter {q.neighbour_W1.std():.2f})')
print(f'  lost by July 2016: {h[h.date.str[:7] == "2016-07"].star2_W1.mean() - h[h.before].star2_W1.mean():.2f} mag; light left in 2017 to 2019: {10**(-.4*(h[h.dark].star2_W1.mean() - h[h.before].star2_W1.mean())):.2f}')

v = lambda s, b, y: nir[(nir.star == s) & (nir.band == b) & nir.date.astype(str).str.startswith(y)].iloc[0]
print('\n=== NEAR INFRARED')
a, b = v('1', 'VISTA Ks', '2017'), v('1', 'VISTA Ks', '2018'); dk, ek = b.value - a.value, np.hypot(a.error, b.error)
print(f'star 1: Ks {v("1", "VISTA Ks", "2016").value:.2f} (2016), {a.value:.2f} (2017), {b.value:.2f} +- {b.error:.2f} (2018-03-31): {dk:.2f} +- {ek:.2f} mag fainter')
di = mag(.0377); print(f'star 1: Ks loss over i loss two days earlier = {dk/di:.2f} +- {ek/di:.2f}')
for x in ('J', 'H', 'Ks'): p, q = v('2', '2MASS ' + x, '2000'), v('2', 'VISTA ' + x, '2018'); print(f'star 2: {x} {p.value:.2f} (2000) to {q.value:.2f} (2018-03-02): {q.value - p.value:.2f} +- {np.hypot(p.error, q.error):.2f} mag fainter')
for x in ('J', 'H', 'Ks'): p, q = v('2 neighbour', '2MASS ' + x, '2000'), v('2 neighbour', 'VISTA ' + x, '2018'); print(f'neighbour of star 2, 4.2 arcsec east: {x} {p.value:.2f} (2000), {q.value:.2f} (2018), change {q.value - p.value:+.2f}')
print(f'star 2 before the fade: Spitzer {v("2", "Spitzer 3.6 micron", "2003").value:.2f} at 3.6 micron, WISE fit {wise[(wise.star == "2") & (wise.band == "W1")].normal_mag.iloc[0]:.2f} at 3.4')

def ccm(um, rv=3.1):   # Cardelli, Clayton & Mathis 1989: A(lambda)/A(V)
    x = 1/um
    if x < 1.1: return .574*x**1.61 - .527*x**1.61/rv
    y = x - 1.82
    return np.polyval([.32999, -.77530, .01979, .72085, -.02427, -.50447, .17699, 1], y) + np.polyval([-2.09002, 5.30260, -.62251, -5.38434, 1.07233, 2.28305, 1.41338, 0], y)/rv
print('ordinary interstellar dust (Cardelli et al. 1989), Ks loss over i loss:', ', '.join(f'{ccm(2.147, r)/ccm(.784, r):.2f} (RV {r})' for r in (3.1, 5.)))

print('\n=== A GREY COVER PLUS ONE GLOWING BODY (Ks of March 2018, WISE mean of 2018; the cover takes the i-band loss at every wavelength; 3 points, 2 free numbers)')
lam = dict(J=1.235, H=1.662, Ks=2.147, W1=3.353, W2=4.603); jy = dict(J=1594., H=1024., Ks=666.7, W1=309.54, W2=171.79)
bb = lambda l, T: l**-3./(np.exp(14387.8/(l*T)) - 1)
for s, own, k0, k1, old in (('1', .0377, v('1', 'VISTA Ks', '2017'), v('1', 'VISTA Ks', '2018'), 'WISE'), ('2', .011, v('2', '2MASS Ks', '2000'), v('2', 'VISTA Ks', '2018'), 'WISE'), ('2', .011, v('2', '2MASS Ks', '2000'), v('2', 'VISTA Ks', '2018'), 'Spitzer')):
    w = wise[(wise.star == s) & (wise.year == '2018')].set_index('band')
    if old == 'Spitzer':   # the same change in light, compared with the old level seen by Spitzer
        sp = pd.Series({'W1': v('2', 'Spitzer 3.6 micron', '2003').value, 'W2': v('2', 'Spitzer 4.5 micron', '2003').value}); k = 10**(-.4*(w.normal_mag - sp)); w = w.assign(normal_mag=sp, fraction_1=1 + (w.fraction_1 - 1)*k, fraction_2=1 + (w.fraction_2 - 1)*k, err_1=w.err_1*k, err_2=w.err_2*k)
    base = np.array([jy['Ks']*10**(-.4*k0.value)] + [jy[b]*10**(-.4*w.normal_mag[b]) for b in ('W1', 'W2')])*1e3
    fr = np.array([10**(-.4*(k1.value - k0.value))] + [(w.fraction_1[b] + w.fraction_2[b])/2 for b in ('W1', 'W2')]); er = np.array([.921*np.hypot(k0.error, k1.error)*fr[0]] + [max(w.err_1[b], w.err_2[b]) for b in ('W1', 'W2')]); L = np.array([lam[b] for b in ('Ks', 'W1', 'W2')])
    r = min((least_squares(lambda p: (own + np.exp(p[0])*bb(L, 1e3*p[1])/bb(4.603, 1e3*p[1])/base - fr)/er, (np.log(.3), t)) for t in (.8, 1.2, 1.6)), key=lambda r: r.cost); T = 1e3*r.x[1]; eT = 1e3*np.linalg.inv(r.jac.T@r.jac)[1, 1]**.5
    print(f'star {s}, old level from {old}: light left in Ks, 3.4, 4.6 micron', ', '.join(f'{a:.2f} +- {b:.2f}' for a, b in zip(fr, er)), f'; glow of {T:.0f} +- {eT:.0f} K, chi2 {2*r.cost:.1f} for 1 degree of freedom')
    if s == '1': print('  distance from a star of 0.1 to 0.3 solar luminosities at which dust has 1,000 K: %.3f to %.3f au; 1,400 K: %.3f to %.3f au' % tuple((278.3/t)**2*l**.5 for t in (1000, 1400) for l in (.1, .3)))
    else:
        for b in ('J', 'H'): p, q = v('2', '2MASS ' + b, '2000'), v('2', 'VISTA ' + b, '2018'); f = 10**(-.4*(q.value - p.value)); print(f'  the same fit predicts {own + np.exp(r.x[0])*bb(lam[b], T)/bb(4.603, T)/(jy[b]*1e3*10**(-.4*p.value)):.3f} of the {b} light; measured {f:.3f} +- {.921*f*np.hypot(p.error, q.error):.3f}')

print('\n=== VISTA Ks FROM THE IMAGES (two measurements; light as a fraction of the 2016-17 level for star 1, of 2MASS 2000 for star 2)')
vis = pd.read_csv('vista_ks.csv', dtype={'star': str})
for s, n, a, b in (('1', '2018-03-31', '2018-03-31', '2018-03-31'), ('1', 'March-April 2018', '2018-03-01', '2018-04-30'), ('1', 'December 2018', '2018-12-01', '2018-12-31'), ('1', 'March-May 2019', '2019-03-01', '2019-05-31')):
    q = vis[(vis.star == s) & vis.date.between(a, b)]; out = []
    for f, e in ((q.fraction_1, q.empty_scatter_1), (q.fraction_2, q.err_2)): w = 1/e**2; m = (f*w).sum()/w.sum(); out.append(f'{mag(m):.2f} +- {1.086*w.sum()**-.5/m:.2f}')
    print(f'star 1, {n}, {len(q)} nights: {" | ".join(out)} mag fainter; single nights {mag(q[["fraction_1", "fraction_2"]].values.max()):.1f} to {mag(q[["fraction_1", "fraction_2"]].values.min()):.1f}')
q = vis[vis.star == '2']; print(f'star 2, {len(q)} nights {q.date.min()} to {q.date.max()}: {mag(q[["fraction_1", "fraction_2"]].values.max()):.1f} to {mag(q[["fraction_1", "fraction_2"]].values.min()):.1f} mag fainter than in 2000')

print('\n=== STAR 2 IN SINGLE NEOWISE EXPOSURES (blended with its neighbour; half-year medians against 137 field stars)')
neo = pd.read_csv('neowise_star2.csv'); hi = neo[neo['first'].isin(['2020-01-24', '2021-01-23', '2021-07-03', '2023-07-04'])]; lo = neo[(neo['first'] > '2016-06') & (neo['first'] < '2019-12')]
for r in hi.itertuples(): print(f'{r.first}: pair at 4.6 micron {r.pair_W2/r.field_W2:.2f} of normal (field scatter {r.field_scatter_W2:.2f}), i.e. {(r.pair_W2/r.field_W2 - 1)/(r.field_scatter_W2/r.field_W2):.1f} sigma; star 2 about {r.star2_fraction_W2:.1f} +- {r.err_W2:.1f} times its old light at 4.6 and {r.star2_fraction_W1:.1f} at 3.4 micron; centre {r.centre_shift_east_arcsec:+.2f} arcsec from normal')
print(f'July 2016 to July 2019: star 2 at 4.6 micron {lo.star2_fraction_W2.min():.2f} to {lo.star2_fraction_W2.max():.2f}, mean {lo.star2_fraction_W2.mean():.2f}; centre {lo.centre_shift_east_arcsec.min():+.2f} to {lo.centre_shift_east_arcsec.max():+.2f} arcsec east; at 4.6 micron in July 2020 {neo[neo["first"] == "2020-07-03"].star2_fraction_W2.iloc[0]:.2f}, in January 2022 {neo[neo["first"] == "2022-01-22"].star2_fraction_W2.iloc[0]:.2f}')
w2 = wise[(wise.star == '2') & (wise.band == 'W2')].set_index('year'); s36, s45 = v('2', 'Spitzer 3.6 micron', '2003').value, v('2', 'Spitzer 4.5 micron', '2003').value; k = 10**(-.4*(w2.normal_mag['2018'] - s45))
print(f'with the Spitzer level ({s45:.2f} mag at 4.5 micron; WISE fit {w2.normal_mag["2018"]:.2f}) as the old light: ' + ', '.join(f'{r.first} {1 + (r.star2_fraction_W2 - 1)*k:.2f} +- {r.err_W2*k:.2f}' for r in hi.itertuples()) + f' times; lost in 2018 {100*(1 - (w2.fraction_1["2018"] + w2.fraction_2["2018"])/2)*k:.0f}% (WISE level {100*(1 - (w2.fraction_1["2018"] + w2.fraction_2["2018"])/2):.0f}%); Spitzer 3.6 minus 4.5 micron {s36 - s45:.2f} mag')

print('\n=== STAR 1 IN ATLAS (orange light, monthly medians of difference images, February 2022 to November 2026)')
atl = pd.read_csv('atlas_star1.csv'); q = atl[atl.good_exposures >= 10]; b = q.median_flux_uJy.median(); full = 10**(-.4*((17.795 + 17.434)/2 - 23.9)); d = mag(1 + (q.median_flux_uJy - b)/full)
print(f'{len(q)} months with 10 or more good exposures, {q.month.min()} to {q.month.max()}; full light of the star about {full:.0f} microjansky (REFCAT2 r 17.80, i 17.43); usual difference {b:.0f}, lowest month {q.median_flux_uJy.min():.0f}: at most {d.max():.2f} mag below the usual level; a repeat of 2018 would read about {b - .96*full:.0f}')
