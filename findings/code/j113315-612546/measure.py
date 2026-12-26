"""measure.py: every number quoted in the entry, from the tables in this folder; writes numbers.json.
Run: uv run --with numpy,pandas,scipy python measure.py"""
import json
import numpy as np, pandas as pd
from scipy.optimize import least_squares
N = {}
mad = lambda v: 1.4826*np.median(np.abs(v-np.median(v)))
wls = lambda A, y, w: np.linalg.lstsq(A*w[:, None], y*w, rcond=None)[0]

# 1. The place on 2013-02-20 (DECam i, 100 s): all listed stars and the target are fitted together with one star shape
d = np.loadtxt('decam_2013-02-20_i.csv', delimiter=','); ny, nx = d.shape; yy, xx = np.mgrid[:ny, :nx]
s = pd.read_csv('decam_2013_stars.csv'); tx, ty = s.x[0], s.y[0]; s = s[1:]; X, Y = s.x.values, s.y.values
sat = np.hypot(xx-31, yy-57) < 16                                   # saturated neighbour, left out
sky = np.median(d[~sat][d[~sat] < np.percentile(d[~sat], 40)]); pos = np.maximum(d-sky, 0)
W = (~sat/np.sqrt(100+pos/4+(.03*pos)**2)).ravel()
shape = lambda x, y, a, b: (b-1)/(np.pi*a*a)*(1+((xx-x)**2+(yy-y)**2)/a**2)**-b
def fit(a, b, dx, dy):
    A = np.array([shape(x+dx, y+dy, a, b).ravel() for x, y in zip(np.r_[X, tx], np.r_[Y, ty])]+[np.ones(d.size), (xx-60).ravel()/60, (yy-60).ravel()/60]).T
    c = np.linalg.lstsq(A*W[:, None], d.ravel()*W, rcond=None)[0]; return c, d.ravel()-A@c
p = least_squares(lambda p: np.clip(fit(*p)[1]*W, -8, 8), [3, 3, 0, 0], diff_step=.02).x; c, r = fit(*p); r = r.reshape(d.shape); n = len(X)
ok = (s.i_2016 > 17) & (s.i_2016 < 20) & (X > 6) & (X < nx-6) & (Y > 6) & (Y < ny-6) & (c[:n] > 0) & (np.hypot(X-31, Y-57) >= 20)
zp = s.i_2016[ok]+2.5*np.log10(c[:n][ok]); Z = np.median(zp); mag = lambda f: Z-2.5*np.log10(f)
rng = np.random.default_rng(5); E = []
while len(E) < 250:                                                 # the same fit at 250 places without a listed star
    a, b = rng.uniform(8, nx-9), rng.uniform(8, ny-9)
    if np.hypot(X-a, Y-b).min() < 5 or np.hypot(a-31, b-57) < 18 or np.hypot(a-tx, b-ty) < 5: continue
    q = shape(a, b, p[0], p[1]); R = np.hypot(xx-a, yy-b); w = R < 8; E.append(((r-np.median(r[(R > 8) & (R < 14)]))*q)[w].sum()/(q[w]**2).sum())
E = np.array(E); F = c[n]
dec = pd.read_csv('decam_catalogue.csv'); i14 = dec[(dec['filter'] == 'i') & (dec.mjd < 57000)].mag_auto.iloc[0]
N.update(i_2013=mag(F), zero_point_scatter=mad(zp), empty_places_as_bright_percent=100*np.mean(E >= F), i_2014=i14, rise_i=mag(F)-i14, rise_i_cautious=mag(F+3*mad(E))-i14, i_2016=dec[(dec['filter'] == 'i') & (dec.mjd > 57000)].mag_auto.median())

# 2. NEOWISE
w = pd.read_csv('neowise_exposures.csv'); v = w.groupby('visit').agg(mjd=('mjd', 'mean'), w1=('w1', 'median'), w2=('w2', 'median'), n=('w1', 'size')); v['year'] = 2000+(v.mjd-51544.5)/365.25; slopes = {}
def slope(q, b):                                                    # magnitudes a day within one visit (positive = fading) and its error
    q = q[q[b].notna()]; t = q.mjd-q.mjd.mean(); A = np.array([t, np.ones(len(q))]).T; y = q[b].values; u = np.ones(len(y))
    for _ in range(10): c = wls(A, y, u); e = y-A@c; u = 1/np.sqrt(1+(e/(2*max(mad(e), .01)))**2)
    return c[0], max(e.std(ddof=2), .01)/np.sqrt((t**2).sum())
for b in ('w1', 'w2'):
    for k, q in w.groupby('visit'): slopes[b, k] = slope(q, b)
N.update(first_visit_start=w.mjd.min(), first_visit_end=w[w.visit == 1].mjd.max(), w1_first=v.w1[1], w2_first=v.w2[1], w1_rise_mag_per_day=-slopes['w1', 1][0], w1_rise_error=slopes['w1', 1][1], w2_rise_mag_per_day=-slopes['w2', 1][0], w2_rise_error=slopes['w2', 1][1],
         other_visits_w1_above_3_sigma=sum(abs(a/b) > 3 for (f, k), (a, b) in slopes.items() if k > 1 and f == 'w1'), other_visits_w2_above_3_sigma=[k for (f, k), (a, b) in slopes.items() if k > 1 and f == 'w2' and abs(a/b) > 3],
         january_2019_w2_fade_per_day=slopes['w2', 11], january_2019_w1_fade_per_day=slopes['w1', 11], january_2019_w2_without_its_last_exposure=slope(w[(w.visit == 11) & (w.mjd < 58508)], 'w2'), w2_peak=v.w2.min(), w2_peak_year=v.year[v.w2.idxmin()], w1_peak=v.w1.min(), w2_2016_17=v.w2[(v.year > 2016) & (v.year < 2018)].median(), w2_last=v.w2.iloc[-1], w1_last=v.w1.iloc[-1], year_last=v.year.iloc[-1])

# 3. Gaia
g = pd.read_csv('gaia_epochs.csv'); lev = lambda a, b: g.G[(g.year > a) & (g.year < b)].median()
N.update(G_first=lev(2014.6, 2014.7), G_2016_17=lev(2016, 2018), G_last=lev(2019.8, 2020.2))

# 4. SPHEREx: brightening per year in slices of wavelength, and depth of the two water bands (straight line in log flux against log wavelength)
D = pd.read_csv('spherex_frames.csv'); D = D[(D.uJy > 0) & (D.err > 0) & (D.err < .3*D.uJy)]; D['l'] = np.log(D.um); D['t'] = (D.mjd-61050)/365.25; D['y'] = np.log(D.uJy)
def trend(q, lo, hi, k):
    q = q[q.um.between(lo, hi)]
    if len(q) < 25: return np.nan, np.nan
    kn = np.linspace(np.log(lo), np.log(hi), k); A = np.array([np.interp(q.l, kn, np.eye(k)[i]) for i in range(k)]+[q.t]).T; A = A[:, np.r_[A[:, :k].sum(0) > 0, True]]; y = q.y.values; u = np.ones(len(y))
    for _ in range(8): c = wls(A, y, u); e = y-A@c; u = 1/np.sqrt(1+(e/(2*mad(e)+1e-6))**2)
    return c[-1], mad(e)*np.sqrt(np.linalg.pinv((A*u[:, None]).T@(A*u[:, None]))[-1, -1])
S = [('0.76-1.1', .76, 1.1), ('1.1-1.62', 1.1, 1.62), ('1.65-2.4', 1.65, 2.4), ('2.45-3.8', 2.45, 3.8), ('3.85-4.4', 3.85, 4.4), ('4.45-4.98', 4.45, 4.98)]; N['brightening_percent_a_year'] = {}
for nm, lo, hi in S:
    a, e = trend(D[(D.src == 0) & (D.chi2 < 25)], lo, hi, 8); f = np.array([trend(q, lo, hi, 8)[0] for k, q in D[D.src > 0].groupby('src')]); f = f[np.isfinite(f)]
    f = 100*(np.exp(f)-1); N['brightening_percent_a_year'][nm] = dict(star=100*(np.exp(a)-1), error=100*e*np.exp(a), field_median=np.median(f), field_scatter=mad(f))
def depth(q, c, s1, s2):
    q = q.assign(yy=q.y-trend(q, 1.1, 2.35, 22)[0]*q.t); P = [q[q.um.between(*z)] for z in (s1, c, s2)]
    if min(map(len, P)) < 3: return np.nan, np.nan
    (x1, y1, e1), (x0, y0, e0), (x2, y2, e2) = [(z.l.mean(), z.yy.median(), 1.2533*max(mad(z.yy), .015)/np.sqrt(len(z))) for z in P]; t = (x0-x1)/(x2-x1)
    return 100*(1-np.exp(y0-y1-(y2-y1)*t)), 100*np.sqrt(e0**2+(e1*(1-t))**2+(e2*t)**2)
B = {'water_1.4': ((1.33, 1.50), (1.22, 1.31), (1.55, 1.70)), 'water_1.9': ((1.78, 2.05), (1.65, 1.76), (2.10, 2.25))}; q2 = pd.read_csv('spherex_second_reduction.csv')
for nm, z in B.items():
    a, e = depth(D[(D.src == 0) & (D.chi2 < 25)], *z); f = np.array([depth(q, *z)[0] for k, q in D[(D.src > 0) & (D.chi2 < 25)].groupby('src') if len(q) >= 100]); f = f[np.isfinite(f)]; k = 'w'+nm[-3]+nm[-1]; o = 100*(1-q2[k])
    N[nm+'_percent'] = dict(star=a, error=e, field_stars=len(f), field_median=np.median(f), field_scatter=mad(f), field_deepest=f.max(), field_highest_bump=-f.min(), second_reduction=dict(star=o[0], error=100*q2['e'+k[1:]][0], field_stars=len(o)-1, field_median=o[1:].median(), field_deepest=o[1:].max(), field_highest_bump=-o[1:].min()))
N['spherex_last_mjd'] = D[D.src == 0].mjd.max()

# 5. Titanium oxide at 706-716 nm in Gaia's mean spectra (continuum 696-702 and 738-748 nm)
x = pd.read_csv('gaia_spectra.csv')
for o in ('star', 'm_dwarf'):
    P = [x[x.nm.between(*z)] for z in ((696, 702), (706, 716), (738, 748))]; m = [z[o].mean() for z in P]; e = [np.sqrt((z[o+'_err']**2).sum())/len(z) for z in P]; t = (711-699)/(743-699); k = m[0]*(1-t)+m[2]*t
    N['TiO_percent_'+o] = [100*(1-m[1]/k), 100*np.hypot(e[1], .5*np.hypot(e[0], e[2]))/k]

# 6. H-alpha in Gaia's mean spectrum: width of the line in angstrom (negative = emission), and the scatter of the same measurement at line-free places
wn, fl, er = x.nm.values.astype(float), x.star.values, x.star_err.values
def width(l, h=12):
    a = abs(wn-l); c = (a > h+2) & (a < h+16); q = np.polyfit(wn[c]-l, np.log(fl[c]), 2); m = a <= h; return 20*(1-fl[m]/np.exp(np.polyval(q, wn[m]-l))).sum(), 20*np.sqrt(((er[m]/fl[m])**2).sum())
N['H_alpha_width_angstrom'], N['H_alpha_formal_error'] = width(656.3); N['H_alpha_scatter_elsewhere'] = mad([width(v)[0] for v in np.arange(520, 950, 9) if min(abs(v-q) for q in (656, 777, 858, 589, 760)) > 14])

rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, (list, tuple)) else (round(float(o), 3) if isinstance(o, (float, np.floating)) else int(o))
N = rd(N); json.dump(N, open('numbers.json', 'w'), indent=1); print(json.dumps(N, indent=1))
